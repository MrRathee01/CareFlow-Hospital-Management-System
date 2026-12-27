from flask import Blueprint, jsonify, send_file
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models.user import User
from models.appointment import Appointment
from utils.decorators import patient_required
import csv
import io
import os
from datetime import datetime

export_bp = Blueprint('export', __name__)

@export_bp.route('/csv', methods=['GET'])
@patient_required
def export_csv():
    """Export patient treatment history as CSV - synchronous version for simplicity"""
    user_id = get_jwt_identity()
    patient = User.query.get(user_id).patient_profile
    
    appointments = Appointment.query.filter(
        Appointment.patient_id == patient.id,
        Appointment.status == 'Completed'
    ).order_by(Appointment.date.desc()).all()
    
    # Create CSV in memory
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Header
    writer.writerow([
        'Patient ID', 'Patient Name', 'Consulting Doctor', 'Specialization',
        'Appointment Date', 'Appointment Time', 'Diagnosis', 'Prescription',
        'Treatment Notes', 'Next Visit'
    ])
    
    for appt in appointments:
        treatment = appt.treatment
        writer.writerow([
            patient.id,
            patient.name,
            appt.doctor.name if appt.doctor else '',
            appt.doctor.specialization if appt.doctor else '',
            appt.date.isoformat() if appt.date else '',
            appt.time,
            treatment.diagnosis if treatment else '',
            treatment.prescription if treatment else '',
            treatment.notes if treatment else '',
            treatment.next_visit.isoformat() if treatment and treatment.next_visit else ''
        ])
    
    output.seek(0)
    
    # Convert to bytes
    byte_output = io.BytesIO()
    byte_output.write(output.getvalue().encode('utf-8'))
    byte_output.seek(0)
    
    filename = f"treatment_history_{patient.name}_{datetime.now().strftime('%Y%m%d')}.csv"
    
    return send_file(
        byte_output,
        mimetype='text/csv',
        as_attachment=True,
        download_name=filename
    )

@export_bp.route('/csv/async', methods=['POST'])
@patient_required
def export_csv_async():
    """Trigger async CSV export job"""
    user_id = get_jwt_identity()
    
    try:
        from app import celery
        task = celery.send_task('tasks.generate_csv_export', args=[user_id])
        return jsonify({
            'message': 'CSV export started. You will be notified when complete.',
            'task_id': task.id
        }), 202
    except Exception as e:
        # Fallback: if Celery is not running, use sync export
        return jsonify({
            'message': 'Celery not available. Use GET /api/export/csv for synchronous download.',
            'error': str(e)
        }), 503
