from flask import Blueprint, jsonify
from flask_jwt_extended import get_jwt_identity, jwt_required

from models.appointment import Appointment
from models.user import User

appointment_bp = Blueprint('appointment', __name__)


@appointment_bp.route('/<int:appointment_id>', methods=['GET'])
@jwt_required()
def get_appointment(appointment_id):
    """Get single appointment details with object-level authorization."""
    user = User.query.get(get_jwt_identity())
    if not user or not user.is_active:
        return jsonify({'error': 'Account not found or deactivated'}), 403

    appointment = Appointment.query.get(appointment_id)
    if not appointment:
        return jsonify({'error': 'Appointment not found'}), 404

    if user.role == 'patient':
        if not user.patient_profile or appointment.patient_id != user.patient_profile.id:
            return jsonify({'error': 'Access denied'}), 403
    elif user.role == 'doctor':
        if not user.doctor_profile or appointment.doctor_id != user.doctor_profile.id:
            return jsonify({'error': 'Access denied'}), 403
    elif user.role != 'admin':
        return jsonify({'error': 'Access denied'}), 403

    return jsonify(appointment.to_dict()), 200
