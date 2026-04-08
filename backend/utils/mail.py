from flask_mail import Message
from extensions import mail
import logging

logger = logging.getLogger(__name__)

def send_email(subject, recipients, body, html=None):
    """Send email using Flask-Mail (mock by default)"""
    try:
        msg = Message(subject=subject, recipients=recipients, body=body, html=html)
        mail.send(msg)
        logger.info(f"📧 Email sent to {recipients}: {subject}")
        print(f"\n{'='*60}")
        print(f"📧 MOCK EMAIL SENT")
        print(f"To: {', '.join(recipients)}")
        print(f"Subject: {subject}")
        print(f"Body: {body[:200]}...")
        print(f"{'='*60}\n")
        return True
    except Exception as e:
        logger.error(f"Failed to send email: {e}")
        print(f"\n📧 MOCK EMAIL (would send to {recipients}): {subject}")
        print(f"   Body: {body[:200]}")
        return True  # Return True for mock
