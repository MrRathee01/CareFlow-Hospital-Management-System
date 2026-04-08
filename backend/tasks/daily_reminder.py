from datetime import date
from utils.mail import send_email
import logging

logger = logging.getLogger(__name__)

def send_daily_reminders(app):
    """Send daily reminders to patients with today's appointments"""
    with app.app_context():
        from models.appointment import Appointment
        from models.patient import Patient
        
        today = date.today()
        
        appointments = Appointment.query.filter_by(
            date=today, status='Booked'
        ).all()
        
        if not appointments:
            logger.info("No appointments today. No reminders to send.")
            print("📧 No appointments today - no reminders needed.")
            return
        
        for appt in appointments:
            patient = Patient.query.get(appt.patient_id)
            if patient and patient.user:
                subject = f"🏥 Appointment Reminder - {today.strftime('%B %d, %Y')}"
                body = (
                    f"Dear {patient.name},\n\n"
                    f"This is a reminder that you have an appointment today.\n\n"
                    f"Doctor: Dr. {appt.doctor.name}\n"
                    f"Specialization: {appt.doctor.specialization}\n"
                    f"Time: {appt.time}\n\n"
                    f"Please arrive 15 minutes before your scheduled time.\n\n"
                    f"Best regards,\n"
                    f"Hospital Management System"
                )
                send_email(subject, [patient.user.email], body)
        
        logger.info(f"Sent {len(appointments)} daily reminders.")
        print(f"✅ Sent {len(appointments)} daily reminders.")
