from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models.user import User
from models.doctor import Doctor
from models.patient import Patient
from models.appointment import Appointment
from models.treatment import Treatment
from models.availability import Availability
from utils.decorators import doctor_required
from utils.cache import cache_delete_pattern
from utils.pagination import paginate_query
from schemas import SetAvailabilitySchema, TreatmentSchema, validate_payload
from datetime import date, timedelta, datetime

doctor_bp = Blueprint('doctor', __name__)

@doctor_bp.route('/dashboard', methods=['GET'])
@doctor_required
def dashboard():
    """Doctor dashboard - upcoming appointments and assigned patients"""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    doctor = user.doctor_profile
    
    if not doctor:
        return jsonify({'error': 'Doctor profile not found'}), 404
    
    today = date.today()
    week_end = today + timedelta(days=7)
    
    # Upcoming appointments (today to next 7 days)
    upcoming = Appointment.query.filter(
        Appointment.doctor_id == doctor.id,
        Appointment.date >= today,
        Appointment.date <= week_end,
        Appointment.status == 'Booked'
    ).order_by(Appointment.date, Appointment.time).all()
    
    # Assigned patients (unique patients with booked appointments)
    assigned_patient_ids = db.session.query(Appointment.patient_id).filter(
        Appointment.doctor_id == doctor.id,
        Appointment.status == 'Booked'
    ).distinct().all()
    assigned_patients = Patient.query.filter(
        Patient.id.in_([p[0] for p in assigned_patient_ids])
    ).all()
    
    return jsonify({
        'doctor': doctor.to_dict(),
        'upcoming_appointments': [a.to_dict() for a in upcoming],
        'assigned_patients': [p.to_dict() for p in assigned_patients]
    }), 200

@doctor_bp.route('/appointments', methods=['GET'])
@doctor_required
def list_appointments():
    """List doctor's appointments with optional filters"""
    user_id = get_jwt_identity()
    doctor = User.query.get(user_id).doctor_profile
    
    status = request.args.get('status', '')
    period = request.args.get('period', '')  # today, week, all
    
    query = Appointment.query.filter_by(doctor_id=doctor.id)
    
    if status:
        query = query.filter_by(status=status)
    
    today = date.today()
    if period == 'today':
        query = query.filter(Appointment.date == today)
    elif period == 'week':
        query = query.filter(Appointment.date >= today, Appointment.date <= today + timedelta(days=7))
    
    return jsonify(paginate_query(query.order_by(Appointment.date.desc(), Appointment.time.desc()))), 200

@doctor_bp.route('/appointments/<int:appointment_id>/status', methods=['PUT'])
@doctor_required
def update_appointment_status(appointment_id):
    """Mark appointment as completed or cancelled"""
    user_id = get_jwt_identity()
    doctor = User.query.get(user_id).doctor_profile
    
    appointment = Appointment.query.get(appointment_id)
    if not appointment or appointment.doctor_id != doctor.id:
        return jsonify({'error': 'Appointment not found'}), 404
    
    data = request.get_json()
    new_status = data.get('status')
    
    if new_status not in ['Completed', 'Cancelled']:
        return jsonify({'error': 'Status must be Completed or Cancelled'}), 400
    
    if appointment.status != 'Booked':
        return jsonify({'error': f'Cannot change status from {appointment.status}'}), 400
    
    appointment.status = new_status
    db.session.commit()
    
    cache_delete_pattern('admin:*')
    
    return jsonify({'message': f'Appointment marked as {new_status}', 'appointment': appointment.to_dict()}), 200

@doctor_bp.route('/patients', methods=['GET'])
@doctor_required
def list_patients():
    """List patients assigned to this doctor"""
    user_id = get_jwt_identity()
    doctor = User.query.get(user_id).doctor_profile
    
    patient_ids = db.session.query(Appointment.patient_id).filter(
        Appointment.doctor_id == doctor.id
    ).distinct().all()
    
    patients_query = Patient.query.filter(Patient.id.in_([p[0] for p in patient_ids])).order_by(Patient.id)
    return jsonify(paginate_query(patients_query)), 200

@doctor_bp.route('/patients/<int:patient_id>/history', methods=['GET'])
@doctor_required
def patient_history(patient_id):
    """View full treatment history of a patient"""
    user_id = get_jwt_identity()
    doctor = User.query.get(user_id).doctor_profile
    
    patient = Patient.query.get(patient_id)
    if not patient:
        return jsonify({'error': 'Patient not found'}), 404
    
    # Get all appointments for this patient (from any doctor) to allow complete diagnosis history
    appointments = Appointment.query.filter(
        Appointment.patient_id == patient_id
    ).order_by(Appointment.date.desc()).all()
    
    return jsonify({
        'patient': patient.to_dict(),
        'appointments': [a.to_dict() for a in appointments]
    }), 200

@doctor_bp.route('/treatments', methods=['POST'])
@doctor_required
def add_treatment():
    """Add treatment record for an appointment"""
    user_id = get_jwt_identity()
    doctor = User.query.get(user_id).doctor_profile
    
    data, err = validate_payload(TreatmentSchema, request.get_json(silent=True))
    if err:
        return jsonify(err), err['status']

    appointment_id = data['appointment_id']
    
    appointment = Appointment.query.get(appointment_id)
    if not appointment or appointment.doctor_id != doctor.id:
        return jsonify({'error': 'Appointment not found'}), 404
    
    # Check if treatment already exists
    if appointment.treatment:
        return jsonify({'error': 'Treatment already exists for this appointment. Use PUT to update.'}), 409
    
    next_visit = data.get('next_visit')
    
    treatment = Treatment(
        appointment_id=appointment_id,
        diagnosis=data.get('diagnosis', ''),
        prescription=data.get('prescription', ''),
        notes=data.get('notes', ''),
        next_visit=next_visit
    )
    
    # Auto-mark appointment as completed
    appointment.status = 'Completed'
    
    db.session.add(treatment)
    db.session.commit()
    
    cache_delete_pattern('admin:*')
    
    return jsonify({'message': 'Treatment added', 'treatment': treatment.to_dict()}), 201

@doctor_bp.route('/treatments/<int:treatment_id>', methods=['PUT'])
@doctor_required
def update_treatment(treatment_id):
    """Update an existing treatment record"""
    user_id = get_jwt_identity()
    doctor = User.query.get(user_id).doctor_profile
    
    treatment = Treatment.query.get(treatment_id)
    if not treatment:
        return jsonify({'error': 'Treatment not found'}), 404
    
    if treatment.appointment.doctor_id != doctor.id:
        return jsonify({'error': 'Access denied'}), 403
    
    data = request.get_json()
    
    if 'diagnosis' in data:
        treatment.diagnosis = data['diagnosis']
    if 'prescription' in data:
        treatment.prescription = data['prescription']
    if 'notes' in data:
        treatment.notes = data['notes']
    if 'next_visit' in data:
        if data['next_visit']:
            treatment.next_visit = datetime.strptime(data['next_visit'], '%Y-%m-%d').date()
        else:
            treatment.next_visit = None
    
    db.session.commit()
    return jsonify({'message': 'Treatment updated', 'treatment': treatment.to_dict()}), 200

# ─── Availability ────────────────────────────────────────────

@doctor_bp.route('/availability', methods=['GET'])
@doctor_required
def get_availability():
    """Get doctor's availability for next 7 days"""
    user_id = get_jwt_identity()
    doctor = User.query.get(user_id).doctor_profile
    
    today = date.today()
    week_end = today + timedelta(days=7)
    
    availabilities = Availability.query.filter(
        Availability.doctor_id == doctor.id,
        Availability.date >= today,
        Availability.date <= week_end
    ).order_by(Availability.date).all()
    
    return jsonify([a.to_dict() for a in availabilities]), 200

@doctor_bp.route('/availability', methods=['POST'])
@doctor_required
def set_availability():
    """Set availability for next 7 days"""
    user_id = get_jwt_identity()
    doctor = User.query.get(user_id).doctor_profile
    
    data, err = validate_payload(SetAvailabilitySchema, request.get_json(silent=True))
    if err:
        return jsonify(err), err['status']

    slots = data['slots']

    today = date.today()

    for slot in slots:
        slot_date = slot['date']
        
        if slot_date < today:
            continue
        if slot_date > today + timedelta(days=7):
            continue
        
        # Update or create
        existing = Availability.query.filter_by(
            doctor_id=doctor.id, date=slot_date
        ).first()
        
        if existing:
            existing.start_time = slot['start_time']
            existing.end_time = slot['end_time']
        else:
            avail = Availability(
                doctor_id=doctor.id,
                date=slot_date,
                start_time=slot['start_time'],
                end_time=slot['end_time']
            )
            db.session.add(avail)
    
    db.session.commit()
    
    cache_delete_pattern(f'availability:{doctor.id}*')
    cache_delete_pattern('doctors:*')
    
    return jsonify({'message': 'Availability updated'}), 200
