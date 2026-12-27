from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy.exc import IntegrityError
from extensions import db, limiter
from models.user import User
from models.doctor import Doctor
from models.patient import Patient
from models.department import Department
from models.appointment import Appointment
from models.availability import Availability
from schemas import BookAppointmentSchema, RescheduleAppointmentSchema, validate_payload
from utils.decorators import patient_required
from utils.cache import cache_get, cache_set, cache_delete_pattern
from utils.pagination import paginate_query
from datetime import date, timedelta, datetime

patient_bp = Blueprint('patient', __name__)

@patient_bp.route('/dashboard', methods=['GET'])
@patient_required
def dashboard():
    """Patient dashboard"""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    patient = user.patient_profile
    
    if not patient:
        return jsonify({'error': 'Patient profile not found'}), 404
    
    today = date.today()
    
    # Upcoming appointments
    upcoming = Appointment.query.filter(
        Appointment.patient_id == patient.id,
        Appointment.date >= today,
        Appointment.status == 'Booked'
    ).order_by(Appointment.date, Appointment.time).all()
    
    # Past appointments with treatment
    past = Appointment.query.filter(
        Appointment.patient_id == patient.id,
        db.or_(
            Appointment.date < today,
            Appointment.status.in_(['Completed', 'Cancelled'])
        )
    ).order_by(Appointment.date.desc()).limit(20).all()
    
    # Departments
    departments = Department.query.all()
    
    return jsonify({
        'patient': patient.to_dict(),
        'upcoming_appointments': [a.to_dict() for a in upcoming],
        'past_appointments': [a.to_dict() for a in past],
        'departments': [d.to_dict() for d in departments]
    }), 200

@patient_bp.route('/profile', methods=['GET'])
@patient_required
def get_profile():
    """Get own profile"""
    user_id = get_jwt_identity()
    patient = User.query.get(user_id).patient_profile
    return jsonify(patient.to_dict()), 200

@patient_bp.route('/profile', methods=['PUT'])
@patient_required
def update_profile():
    """Update own profile"""
    user_id = get_jwt_identity()
    patient = User.query.get(user_id).patient_profile
    
    data = request.get_json()
    
    if 'name' in data:
        patient.name = data['name']
    if 'phone' in data:
        patient.phone = data['phone']
    if 'address' in data:
        patient.address = data['address']
    if 'gender' in data:
        patient.gender = data['gender']
    if 'blood_group' in data:
        patient.blood_group = data['blood_group']
    if 'date_of_birth' in data and data['date_of_birth']:
        patient.date_of_birth = datetime.strptime(data['date_of_birth'], '%Y-%m-%d').date()
    if 'email' in data:
        patient.user.email = data['email']
    
    db.session.commit()
    return jsonify({'message': 'Profile updated', 'patient': patient.to_dict()}), 200

@patient_bp.route('/departments', methods=['GET'])
@patient_required
def list_departments():
    """List all departments with doctor counts"""
    cache_key = 'departments:all'
    cached = cache_get(cache_key)
    if cached:
        return jsonify(cached), 200
    
    departments = Department.query.all()
    result = []
    for dept in departments:
        dept_dict = dept.to_dict()
        # Get active doctors in this department
        doctors = Doctor.query.filter_by(
            department_id=dept.id, is_blacklisted=False
        ).all()
        dept_dict['doctors'] = [d.to_dict() for d in doctors]
        result.append(dept_dict)
    
    cache_set(cache_key, result, ttl=600)
    return jsonify(result), 200

@patient_bp.route('/doctors', methods=['GET'])
@patient_required
def search_doctors():
    """Search doctors by specialization or name"""
    search = request.args.get('search', '')
    department_id = request.args.get('department_id', '')
    
    query = Doctor.query.filter_by(is_blacklisted=False)
    
    if search:
        query = query.filter(
            db.or_(
                Doctor.name.ilike(f'%{search}%'),
                Doctor.specialization.ilike(f'%{search}%')
            )
        )
    if department_id:
        query = query.filter_by(department_id=int(department_id))
    
    return jsonify(paginate_query(query.order_by(Doctor.id)))

@patient_bp.route('/doctors/<int:doctor_id>', methods=['GET'])
@patient_required
def doctor_profile(doctor_id):
    """Get doctor profile with availability"""
    cache_key = f'doctor:{doctor_id}:profile'
    cached = cache_get(cache_key)
    if cached:
        return jsonify(cached), 200
    
    doctor = Doctor.query.get(doctor_id)
    if not doctor or doctor.is_blacklisted:
        return jsonify({'error': 'Doctor not found'}), 404
    
    today = date.today()
    week_end = today + timedelta(days=7)
    
    availabilities = Availability.query.filter(
        Availability.doctor_id == doctor.id,
        Availability.date >= today,
        Availability.date <= week_end
    ).order_by(Availability.date).all()
    
    result = {
        'doctor': doctor.to_dict(),
        'availability': [a.to_dict() for a in availabilities]
    }
    
    cache_set(cache_key, result, ttl=300)
    return jsonify(result), 200

@patient_bp.route('/appointments', methods=['GET'])
@patient_required
def list_appointments():
    """List patient's appointments"""
    user_id = get_jwt_identity()
    patient = User.query.get(user_id).patient_profile
    
    status = request.args.get('status', '')
    query = Appointment.query.filter_by(patient_id=patient.id)
    if status:
        query = query.filter_by(status=status)
    
    return jsonify(paginate_query(query.order_by(Appointment.date.desc(), Appointment.time.desc()))), 200

@patient_bp.route('/appointments', methods=['POST'])
@patient_required
@limiter.limit("20 per minute")
def book_appointment():
    """Book a new appointment"""
    user_id = get_jwt_identity()
    patient = User.query.get(user_id).patient_profile

    data, err = validate_payload(BookAppointmentSchema, request.get_json(silent=True))
    if err:
        return jsonify(err), err['status']

    doctor_id = data['doctor_id']
    appt_date_obj = data['date']
    appt_time = data['time']

    doctor = Doctor.query.get(doctor_id)
    if not doctor or doctor.is_blacklisted:
        return jsonify({'error': 'Doctor not found or unavailable'}), 404
    
    if appt_date_obj < date.today():
        return jsonify({'error': 'Cannot book appointment in the past'}), 400
    
    # Check doctor availability
    availability = Availability.query.filter_by(
        doctor_id=doctor_id, date=appt_date_obj
    ).first()
    
    if not availability:
        return jsonify({'error': 'Doctor is not available on this date'}), 400
    
    # Check time is within availability window
    if appt_time < availability.start_time or appt_time >= availability.end_time:
        return jsonify({'error': f'Doctor is available from {availability.start_time} to {availability.end_time}'}), 400
    
    # Conflict prevention: check double booking
    existing = Appointment.query.filter_by(
        doctor_id=doctor_id, date=appt_date_obj, time=appt_time, status='Booked'
    ).first()
    if existing:
        return jsonify({'error': 'Doctor already has an appointment at this time'}), 409
    
    # Check if patient already has appointment at same time
    patient_conflict = Appointment.query.filter_by(
        patient_id=patient.id, date=appt_date_obj, time=appt_time, status='Booked'
    ).first()
    if patient_conflict:
        return jsonify({'error': 'You already have an appointment at this time'}), 409
    
    appointment = Appointment(
        patient_id=patient.id,
        doctor_id=doctor_id,
        date=appt_date_obj,
        time=appt_time,
        status='Booked',
        notes=data.get('notes', '')
    )
    db.session.add(appointment)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({'error': 'Doctor already has an appointment at this time'}), 409

    cache_delete_pattern('admin:*')
    
    return jsonify({'message': 'Appointment booked', 'appointment': appointment.to_dict()}), 201

@patient_bp.route('/appointments/<int:appointment_id>', methods=['PUT'])
@patient_required
def reschedule_appointment(appointment_id):
    """Reschedule an appointment"""
    user_id = get_jwt_identity()
    patient = User.query.get(user_id).patient_profile
    
    appointment = Appointment.query.get(appointment_id)
    if not appointment or appointment.patient_id != patient.id:
        return jsonify({'error': 'Appointment not found'}), 404
    
    if appointment.status != 'Booked':
        return jsonify({'error': 'Can only reschedule booked appointments'}), 400
    
    data, err = validate_payload(RescheduleAppointmentSchema, request.get_json(silent=True))
    if err:
        return jsonify(err), err['status']

    new_date_obj = data['date']
    new_time = data['time']
    
    if new_date_obj < date.today():
        return jsonify({'error': 'Cannot reschedule to a past date'}), 400
    
    # Check availability
    availability = Availability.query.filter_by(
        doctor_id=appointment.doctor_id, date=new_date_obj
    ).first()
    if not availability:
        return jsonify({'error': 'Doctor is not available on this date'}), 400
    
    if new_time < availability.start_time or new_time >= availability.end_time:
        return jsonify({'error': f'Doctor available {availability.start_time} to {availability.end_time}'}), 400
    
    # Check conflict
    existing = Appointment.query.filter(
        Appointment.doctor_id == appointment.doctor_id,
        Appointment.date == new_date_obj,
        Appointment.time == new_time,
        Appointment.status == 'Booked',
        Appointment.id != appointment_id
    ).first()
    if existing:
        return jsonify({'error': 'Doctor already has an appointment at this time'}), 409
    
    appointment.date = new_date_obj
    appointment.time = new_time
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({'error': 'Doctor already has an appointment at this time'}), 409

    cache_delete_pattern('admin:*')
    
    return jsonify({'message': 'Appointment rescheduled', 'appointment': appointment.to_dict()}), 200

@patient_bp.route('/appointments/<int:appointment_id>', methods=['DELETE'])
@patient_required
def cancel_appointment(appointment_id):
    """Cancel an appointment"""
    user_id = get_jwt_identity()
    patient = User.query.get(user_id).patient_profile
    
    appointment = Appointment.query.get(appointment_id)
    if not appointment or appointment.patient_id != patient.id:
        return jsonify({'error': 'Appointment not found'}), 404
    
    if appointment.status != 'Booked':
        return jsonify({'error': 'Can only cancel booked appointments'}), 400
    
    appointment.status = 'Cancelled'
    db.session.commit()
    
    cache_delete_pattern('admin:*')
    
    return jsonify({'message': 'Appointment cancelled'}), 200

@patient_bp.route('/history', methods=['GET'])
@patient_required
def treatment_history():
    """View own treatment history"""
    user_id = get_jwt_identity()
    patient = User.query.get(user_id).patient_profile
    
    appointments = Appointment.query.filter(
        Appointment.patient_id == patient.id,
        Appointment.status == 'Completed'
    ).order_by(Appointment.date.desc()).all()
    
    return jsonify([a.to_dict() for a in appointments]), 200
