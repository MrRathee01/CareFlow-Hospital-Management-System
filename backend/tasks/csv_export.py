from utils.mail import send_email
import csv
import os
import logging

logger = logging.getLogger(__name__)

def generate_csv_export_task(app, user_id):
    """Generate CSV export for patient treatment history"""
    with app.app_context():
        from models.user import User
        from models.appointment import Appointment
        from datetime import datetime
        
        user = User.query.get(user_id)
        if not user or not user.patient_profile:
            logger.error(f"User {user_id} not found or not a patient")
            return
        
        patient = user.patient_profile
        
        appointments = Appointment.query.filter(
            Appointment.patient_id == patient.id,
            Appointment.status == 'Completed'
        ).order_by(Appointment.date.desc()).all()
        
        # Ensure export directory exists
        export_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'exports')
        os.makedirs(export_dir, exist_ok=True)
        
        filename = f"treatment_history_{patient.id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        filepath = os.path.join(export_dir, filename)
        
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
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
        
        # Send notification email with CSV attached
        subject = "✅ Your CSV Export is Ready"
        body = (
            f"Dear {patient.name},\n\n"
            f"Your treatment history CSV has been generated and is attached to this email.\n"
            f"File: {filename}\n"
            f"Records: {len(appointments)}\n\n"
            f"Best regards,\nHospital Management System"
        )
        send_email(subject, [user.email], body, attachments=[(filepath, 'text/csv')])
        
        logger.info(f"CSV export completed for patient {patient.id}: {filename}")
        print(f"✅ CSV export completed: {filepath}")
        
        return filepath
