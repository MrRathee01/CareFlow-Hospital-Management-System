from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models.user import User
from models.doctor import Doctor
from models.patient import Patient
from models.appointment import Appointment
from models.department import Department
from utils.decorators import admin_required
from utils.cache import cache_get, cache_set, cache_delete_pattern
from utils.pagination import paginate_query
from schemas import AddDoctorSchema, validate_payload

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/trigger/reminders', methods=['POST'])
@admin_required
def trigger_reminders():
    from tasks.daily_reminder import send_daily_reminders
    from flask import current_app
    send_daily_reminders(current_app._get_current_object())
    return jsonify({"message": "Daily reminders triggered successfully!"}), 200

@admin_bp.route('/trigger/reports', methods=['POST'])
@admin_required
def trigger_reports():
    from tasks.monthly_report import generate_monthly_report
    from flask import current_app
    generate_monthly_report(current_app._get_current_object())
    return jsonify({"message": "Monthly reports triggered successfully!"}), 200

@admin_bp.route('/dashboard', methods=['GET'])
@admin_required
def dashboard():
    """Admin dashboard stats"""
    cache_key = 'admin:dashboard:stats'
    cached = cache_get(cache_key)
    if cached:
        return jsonify(cached), 200
    
    stats = {
        'total_doctors': Doctor.query.filter_by(is_blacklisted=False).count(),
        'total_patients': Patient.query.filter_by(is_blacklisted=False).count(),
        'total_appointments': Appointment.query.count(),
        'booked_appointments': Appointment.query.filter_by(status='Booked').count(),
        'completed_appointments': Appointment.query.filter_by(status='Completed').count(),
        'cancelled_appointments': Appointment.query.filter_by(status='Cancelled').count()
    }
    
    cache_set(cache_key, stats, ttl=60)
    return jsonify(stats), 200

# ─── Doctor Management ───────────────────────────────────────

@admin_bp.route('/doctors', methods=['GET'])
@admin_required
def list_doctors():
    """List all doctors"""
    search = request.args.get('search', '')
    
    query = Doctor.query
    if search:
        query = query.filter(
            db.or_(
                Doctor.name.ilike(f'%{search}%'),
                Doctor.specialization.ilike(f'%{search}%')
            )
        )
    
    return jsonify(paginate_query(query.order_by(Doctor.id))), 200

@admin_bp.route('/doctors', methods=['POST'])
@admin_required
def add_doctor():
    """Add a new doctor (creates User + Doctor profile)"""
    data, err = validate_payload(AddDoctorSchema, request.get_json(silent=True))
    if err:
        return jsonify(err), err['status']
    
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': 'Username already exists'}), 409
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email already exists'}), 409
    
    # Create user account for doctor
    user = User(
        username=data['username'],
        email=data['email'],
        role='doctor'
    )
    user.set_password(data['password'])
    db.session.add(user)
    db.session.flush()
    
    # Create doctor profile
    doctor = Doctor(
        user_id=user.id,
        name=data['name'],
        specialization=data['specialization'],
        department_id=data.get('department_id'),
        phone=data.get('phone', ''),
        qualifications=data.get('qualifications', ''),
        experience_years=data.get('experience_years', 0)
    )
    db.session.add(doctor)
    db.session.commit()
    
    cache_delete_pattern('doctors:*')
    cache_delete_pattern('admin:*')
    cache_delete_pattern('departments:*')
    
    return jsonify({'message': 'Doctor added successfully', 'doctor': doctor.to_dict()}), 201

@admin_bp.route('/doctors/<int:doctor_id>', methods=['PUT'])
@admin_required
def update_doctor(doctor_id):
    """Update doctor profile"""
    doctor = Doctor.query.get(doctor_id)
    if not doctor:
        return jsonify({'error': 'Doctor not found'}), 404
    
    data = request.get_json()
    
    if 'name' in data:
        doctor.name = data['name']
    if 'specialization' in data:
        doctor.specialization = data['specialization']
    if 'department_id' in data:
        doctor.department_id = data['department_id']
    if 'phone' in data:
        doctor.phone = data['phone']
    if 'qualifications' in data:
        doctor.qualifications = data['qualifications']
    if 'experience_years' in data:
        doctor.experience_years = data['experience_years']
    if 'email' in data:
        doctor.user.email = data['email']
    
    db.session.commit()
    
    cache_delete_pattern('doctors:*')
    cache_delete_pattern('admin:*')
    
    return jsonify({'message': 'Doctor updated', 'doctor': doctor.to_dict()}), 200

@admin_bp.route('/doctors/<int:doctor_id>', methods=['DELETE'])
@admin_required
def blacklist_doctor(doctor_id):
    """Blacklist/remove a doctor"""
    doctor = Doctor.query.get(doctor_id)
    if not doctor:
        return jsonify({'error': 'Doctor not found'}), 404
    
    doctor.is_blacklisted = True
    doctor.user.is_active = False
    db.session.commit()
    
    cache_delete_pattern('doctors:*')
    cache_delete_pattern('admin:*')
    
    return jsonify({'message': 'Doctor blacklisted'}), 200

@admin_bp.route('/doctors/<int:doctor_id>/restore', methods=['PUT'])
@admin_required
def restore_doctor(doctor_id):
    """Restore a blacklisted doctor"""
    doctor = Doctor.query.get(doctor_id)
    if not doctor:
        return jsonify({'error': 'Doctor not found'}), 404
    
    doctor.is_blacklisted = False
    doctor.user.is_active = True
    db.session.commit()
    
    cache_delete_pattern('doctors:*')
    cache_delete_pattern('admin:*')
    
    return jsonify({'message': 'Doctor restored'}), 200

@admin_bp.route('/doctors/<int:doctor_id>/hard', methods=['DELETE'])
@admin_required
def hard_delete_doctor(doctor_id):
    """Permanently delete a doctor and preserve appointments"""
    doctor = Doctor.query.get(doctor_id)
    if not doctor:
        return jsonify({'error': 'Doctor not found'}), 404
    
    # Preserve appointment history
    for appt in doctor.appointments:
        appt.archived_doctor_name = doctor.name
        appt.doctor_id = None
        
    for avail in doctor.availabilities:
        db.session.delete(avail)
        
    user = doctor.user
    db.session.delete(user) # Cascades to Doctor, Availability
    db.session.commit()
    
    cache_delete_pattern('doctors:*')
    cache_delete_pattern('admin:*')
    return jsonify({'message': 'Doctor deleted permanently'}), 200

# ─── Patient Management ──────────────────────────────────────

@admin_bp.route('/patients', methods=['GET'])
@admin_required
def list_patients():
    """List all patients with search"""
    search = request.args.get('search', '')
    
    query = Patient.query
    if search:
        query = query.filter(
            db.or_(
                Patient.name.ilike(f'%{search}%'),
                Patient.phone.ilike(f'%{search}%'),
                Patient.id == int(search) if search.isdigit() else False
            )
        )
    
    return jsonify(paginate_query(query.order_by(Patient.id))), 200

@admin_bp.route('/patients/<int:patient_id>', methods=['PUT'])
@admin_required
def update_patient(patient_id):
    """Update patient info"""
    patient = Patient.query.get(patient_id)
    if not patient:
        return jsonify({'error': 'Patient not found'}), 404
    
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
    
    db.session.commit()
    cache_delete_pattern('admin:*')
    
    return jsonify({'message': 'Patient updated', 'patient': patient.to_dict()}), 200

@admin_bp.route('/patients/<int:patient_id>', methods=['DELETE'])
@admin_required
def blacklist_patient(patient_id):
    """Blacklist/remove a patient"""
    patient = Patient.query.get(patient_id)
    if not patient:
        return jsonify({'error': 'Patient not found'}), 404
    
    patient.is_blacklisted = True
    patient.user.is_active = False
    db.session.commit()
    
    cache_delete_pattern('admin:*')
    
    return jsonify({'message': 'Patient blacklisted'}), 200

@admin_bp.route('/patients/<int:patient_id>/restore', methods=['PUT'])
@admin_required
def restore_patient(patient_id):
    """Restore a blacklisted patient"""
    patient = Patient.query.get(patient_id)
    if not patient:
        return jsonify({'error': 'Patient not found'}), 404
    
    patient.is_blacklisted = False
    patient.user.is_active = True
    db.session.commit()
    
    cache_delete_pattern('admin:*')
    
    return jsonify({'message': 'Patient restored'}), 200

@admin_bp.route('/patients/<int:patient_id>/hard', methods=['DELETE'])
@admin_required
def hard_delete_patient(patient_id):
    """Permanently delete a patient and preserve appointments"""
    patient = Patient.query.get(patient_id)
    if not patient:
        return jsonify({'error': 'Patient not found'}), 404
    
    # Preserve appointment history
    for appt in patient.appointments:
        appt.archived_patient_name = patient.name
        appt.patient_id = None
        
    user = patient.user
    db.session.delete(user)
    db.session.commit()
    
    cache_delete_pattern('admin:*')
    return jsonify({'message': 'Patient deleted permanently'}), 200

# ─── Appointment Management ──────────────────────────────────

@admin_bp.route('/appointments', methods=['GET'])
@admin_required
def list_appointments():
    """List all appointments"""
    status = request.args.get('status', '')
    
    query = Appointment.query.order_by(Appointment.date.desc(), Appointment.time.desc())
    if status:
        query = query.filter_by(status=status)
    
    return jsonify(paginate_query(query)), 200

@admin_bp.route('/appointments/<int:appointment_id>/status', methods=['PUT'])
@admin_required
def update_appointment_status(appointment_id):
    """Admin update appointment status"""
    appt = Appointment.query.get(appointment_id)
    if not appt:
        return jsonify({'error': 'Appointment not found'}), 404
        
    data = request.get_json()
    if 'status' in data:
        appt.status = data['status']
    db.session.commit()
    cache_delete_pattern('admin:*')
    return jsonify({'message': 'Appointment status updated'}), 200

@admin_bp.route('/appointments/<int:appointment_id>', methods=['DELETE'])
@admin_required
def delete_appointment(appointment_id):
    """Admin delete appointment"""
    appt = Appointment.query.get(appointment_id)
    if not appt:
        return jsonify({'error': 'Appointment not found'}), 404
        
    db.session.delete(appt)
    db.session.commit()
    cache_delete_pattern('admin:*')
    return jsonify({'message': 'Appointment deleted'}), 200

# ─── Department Management ───────────────────────────────────

@admin_bp.route('/departments', methods=['GET'])
@admin_required
def list_departments():
    """List all departments"""
    departments = Department.query.all()
    return jsonify([d.to_dict() for d in departments]), 200

@admin_bp.route('/departments', methods=['POST'])
@admin_required
def add_department():
    """Add a new department"""
    data = request.get_json()
    
    if not data.get('name'):
        return jsonify({'error': 'Department name is required'}), 400
    
    if Department.query.filter_by(name=data['name']).first():
        return jsonify({'error': 'Department already exists'}), 409
    
    dept = Department(name=data['name'], description=data.get('description', ''))
    db.session.add(dept)
    db.session.commit()
    
    cache_delete_pattern('departments:*')
    
    return jsonify({'message': 'Department added', 'department': dept.to_dict()}), 201
