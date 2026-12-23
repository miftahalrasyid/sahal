import os
import resend
from flask import current_app
from itsdangerous import URLSafeTimedSerializer, SignatureExpired, BadSignature

resend.api_key = os.environ.get("RESEND_API_KEY")

def generate_verification_token(email: str) -> str:
    serializer = URLSafeTimedSerializer(current_app.config["SECRET_KEY"])
    return serializer.dumps(email, salt="email-verification")

def confirm_verification_token(token: str, expiration: int = 3600) -> str | None:
    serializer = URLSafeTimedSerializer(current_app.config["SECRET_KEY"])
    try:
        return serializer.loads(token, salt="email-verification", max_age=expiration)
    except (SignatureExpired, BadSignature):
        return None

def send_verification_email(to_email: str) -> None:
    if current_app.config.get("TESTING"):
        return

    token = generate_verification_token(to_email)
    frontend_url = os.environ.get("FRONTEND_URL", "http://localhost:3000")
    verify_link = f"{frontend_url}/verify-email?token={token}"
    sender = os.environ.get("MAIL_FROM", "Sahal <onboarding@resend.dev>")

    resend.Emails.send({
        "from": sender,
        "to": [to_email],
        "subject": "Verify your Sahal account",
        "html": (
            f"<h3>Welcome to Sahal!</h3>"
            f"<p>Click the link below to verify your email address (expires in 1 hour):</p>"
            f"<p><a href='{verify_link}'>Verify Email</a></p>"
        ),
    })

def generate_password_reset_token(email: str) -> str:
    serializer = URLSafeTimedSerializer(current_app.config["SECRET_KEY"])
    return serializer.dumps(email, salt="password-reset")

def confirm_password_reset_token(token: str, expiration: int = 1800) -> str | None:
    serializer = URLSafeTimedSerializer(current_app.config["SECRET_KEY"])
    try:
        return serializer.loads(token, salt="password-reset", max_age=expiration)
    except (SignatureExpired, BadSignature):
        return None

def send_password_reset_email(to_email: str) -> None:
    if current_app.config.get("TESTING"):
        return

    token = generate_password_reset_token(to_email)
    frontend_url = os.environ.get("FRONTEND_URL", "http://localhost:3000")
    reset_link = f"{frontend_url}/reset-password?token={token}"
    sender = os.environ.get("MAIL_FROM", "Sahal <onboarding@resend.dev>")

    resend.Emails.send({
        "from": sender,
        "to": [to_email],
        "subject": "Reset your Sahal password",
        "html": (
            f"<h3>Password Reset Request</h3>"
            f"<p>Click the link below to set a new password (expires in 30 minutes):</p>"
            f"<p><a href='{reset_link}'>Reset Password</a></p>"
            f"<p>If you did not request this, you can safely ignore this email.</p>"
        ),
    })
