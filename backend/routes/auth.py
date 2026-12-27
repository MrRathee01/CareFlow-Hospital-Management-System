from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from extensions import db, cache, limiter
import datetime
from models.user import User
from models.patient import Patient
from schemas import LoginSchema, RegisterSchema, validate_payload

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
@limiter.limit("10 per minute")
def register():
    """Patient self-registration"""
    data, err = validate_payload(RegisterSchema, request.get_json(silent=True))
    if err:
        return jsonify(err), err['status']
    
    # Check if username or email already exists
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': 'Username already exists'}), 409
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email already exists'}), 409
    
    # Create user
    user = User(
        username=data['username'],
        email=data['email'],
        role='patient'
    )
    user.set_password(data['password'])
    db.session.add(user)
    db.session.flush()  # Get user.id
    
    # Create patient profile
    patient = Patient(
        user_id=user.id,
        name=data['name'],
        phone=data.get('phone', ''),
        address=data.get('address', ''),
        gender=data.get('gender', ''),
        blood_group=data.get('blood_group', '')
    )
    db.session.add(patient)
    db.session.commit()
    
    # Generate token
    token = create_access_token(identity=str(user.id))
    
    return jsonify({
        'message': 'Registration successful',
        'token': token,
        'user': user.to_dict()
    }), 201

@auth_bp.route('/login', methods=['POST'])
@limiter.limit("10 per minute")
def login():
    """Login for all roles"""
    data, err = validate_payload(LoginSchema, request.get_json(silent=True))
    if err:
        return jsonify(err), err['status']

    username = data['username']
    password = data['password']
    
    user = User.query.filter_by(username=username).first()
    
    if not user or not user.check_password(password):
        return jsonify({'error': 'Invalid username or password'}), 401
    
    if not user.is_active:
        return jsonify({'error': 'Your account has been deactivated. Contact admin.'}), 403
    
    # Check if doctor/patient is blacklisted
    if user.role == 'doctor' and user.doctor_profile and user.doctor_profile.is_blacklisted:
        return jsonify({'error': 'Your account has been blacklisted. Contact admin.'}), 403
    if user.role == 'patient' and user.patient_profile and user.patient_profile.is_blacklisted:
        return jsonify({'error': 'Your account has been blacklisted. Contact admin.'}), 403
    
    token = create_access_token(identity=str(user.id))
    
    response = {
        'message': 'Login successful',
        'token': token,
        'user': user.to_dict()
    }
    
    # Add profile info
    if user.role == 'doctor' and user.doctor_profile:
        response['profile'] = user.doctor_profile.to_dict()
    elif user.role == 'patient' and user.patient_profile:
        response['profile'] = user.patient_profile.to_dict()
    
    return jsonify(response), 200

@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def get_current_user():
    """Get current logged-in user info"""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    response = {'user': user.to_dict()}
    
    if user.role == 'doctor' and user.doctor_profile:
        response['profile'] = user.doctor_profile.to_dict()
    elif user.role == 'patient' and user.patient_profile:
        response['profile'] = user.patient_profile.to_dict()
    
    return jsonify(response), 200

@auth_bp.route('/time', methods=['GET'])
@cache.cached(timeout=30)
def get_time():
    """Demonstrate Redis caching by returning current time cached for 30s"""
    return jsonify({
        'time': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'message': 'This time value is cached for 30 seconds. Hit the API again to verify it does not change immediately!'
    }), 200
