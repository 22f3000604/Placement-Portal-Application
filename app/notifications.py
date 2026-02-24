"""WhatsApp notification utility using Twilio API."""
import logging
from twilio.rest import Client
from flask import current_app

logger = logging.getLogger(__name__)


def send_whatsapp_notification(to_phone, message_body):
    """
    Send a WhatsApp message via Twilio.

    Args:
        to_phone: Student's phone number (e.g., '9876543210' or '+919876543210')
        message_body: The message text to send

    Returns:
        True if sent successfully, False otherwise
    """
    account_sid = current_app.config.get('TWILIO_ACCOUNT_SID')
    auth_token = current_app.config.get('TWILIO_AUTH_TOKEN')
    from_number = current_app.config.get('TWILIO_WHATSAPP_FROM')

    if not all([account_sid, auth_token, from_number]):
        logger.warning('Twilio credentials not configured. Skipping WhatsApp notification.')
        return False

    if not to_phone:
        logger.warning('No phone number provided. Skipping notification.')
        return False

    # Normalize phone number — add country code if missing
    to_phone = to_phone.strip()
    if not to_phone.startswith('+'):
        to_phone = '+91' + to_phone  # Default to India country code

    try:
        client = Client(account_sid, auth_token)
        message = client.messages.create(
            body=message_body,
            from_=f'whatsapp:{from_number}',
            to=f'whatsapp:{to_phone}'
        )
        logger.info(f'WhatsApp sent to {to_phone}: SID {message.sid}')
        return True
    except Exception as e:
        logger.error(f'Failed to send WhatsApp to {to_phone}: {e}')
        return False


def notify_student_shortlisted(student_profile, drive):
    """Notify a student that they've been shortlisted for a drive."""
    msg = (
        f"🎉 Congratulations {student_profile.full_name}!\n\n"
        f"You have been *shortlisted* for the position of "
        f"*{drive.job_title}* at *{drive.company.company_name}*.\n\n"
        f"Please check your Placement Portal dashboard for more details.\n\n"
        f"— Placement Portal"
    )
    return send_whatsapp_notification(student_profile.phone, msg)


def notify_student_selected(student_profile, drive):
    """Notify a student that they've been selected for a drive."""
    msg = (
        f"🏆 Congratulations {student_profile.full_name}!\n\n"
        f"You have been *SELECTED* for the position of "
        f"*{drive.job_title}* at *{drive.company.company_name}*! 🎊\n\n"
        f"Please check your Placement Portal dashboard for next steps.\n\n"
        f"— Placement Portal"
    )
    return send_whatsapp_notification(student_profile.phone, msg)
