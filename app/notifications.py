import requests
from app.config import SLACK_WEBHOOK_URL, BREVO_API_KEY, BREVO_SENDER_EMAIL

def send_slack_notification(message: str):
    """Send alert to Slack channel using webhook"""
    if not SLACK_WEBHOOK_URL:
        return False
    payload = {"text": message}
    try:
        r = requests.post(SLACK_WEBHOOK_URL, json=payload, timeout=5)
        return r.status_code == 200
    except Exception as e:
        print(f"Slack notification failed: {e}")
        return False


def send_email_notification(to_email: str, subject: str, body: str):
    """Send email via Brevo API"""
    if not BREVO_API_KEY:
        return False

    url = "https://api.brevo.com/v3/smtp/email"
    headers = {
        "accept": "application/json",
        "api-key": BREVO_API_KEY,
        "content-type": "application/json"
    }
    payload = {
        "sender": {"email": BREVO_SENDER_EMAIL},
        "to": [{"email": to_email}],
        "subject": subject,
        "htmlContent": f"<p>{body}</p>"
    }
    try:
        r = requests.post(url, json=payload, headers=headers, timeout=5)
        return r.status_code == 201
    except Exception as e:
        print(f"Email notification failed: {e}")
        return False
