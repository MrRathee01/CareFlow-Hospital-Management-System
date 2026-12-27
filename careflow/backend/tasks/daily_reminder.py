from datetime import date
import logging
from utils.cache import acquire_idempotency_key
from utils.mail import send_email

logger = logging.getLogger(__name__)


def send_daily_reminders(app):
    """Send daily reminders to patients with today's appointments (idempotent per appointment/day)."""
    with app.app_context():
        from models.appointment import Appointment
        from models.patient import Patient

        today = date.today()
        appointments = Appointment.query.filter_by(date=today, status='Booked').all()

        if not appointments:
            logger.info('No appointments today. No reminders to send.')
            return 0

        sent_count = 0
        for appt in appointments:
            idem_key = f'idem:reminder:{today.isoformat()}:{appt.id}'
            if not acquire_idempotency_key(idem_key, ttl=86400):
                logger.info('Skipping duplicate reminder for appointment %s', appt.id)
                continue

            patient = Patient.query.get(appt.patient_id)
            if patient and patient.user:
                subject = f"🏥 Appointment Reminder - {today.strftime('%B %d, %Y')}"
                body = (
                    f"Dear {patient.name},\n\n"
                    f"This is a reminder that you have an appointment today.\n\n"
                    f"Doctor: Dr. {appt.doctor.name if appt.doctor else 'Assigned Doctor'}\n"
                    f"Specialization: {appt.doctor.specialization if appt.doctor else ''}\n"
                    f"Time: {appt.time}\n\n"
                    f"Please arrive 15 minutes before your scheduled time.\n\n"
                    f"Best regards,\n"
                    f"CareFlow Hospital Management System"
                )
                send_email(subject, [patient.user.email], body)
                sent_count += 1

        logger.info('Sent %s daily reminders.', sent_count)
        return sent_count
