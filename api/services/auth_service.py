from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import create_access_token, create_refresh_token
from api.extensions import db
from api.models.user_model import User, UserRole
from api.models.token_blocklist_model import TokenBlocklist
from api.utils.sanitizers import canonicalize_email
from api.services.email_service import (
    send_verification_email,
    confirm_verification_token,
    send_password_reset_email,
    confirm_password_reset_token,
)

class AuthError(Exception):
    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


def register_user(email: str, password: str, role: str = UserRole.USER.value) -> User:
    clean_email = canonicalize_email(email)

    if User.query.filter_by(email=clean_email).first():
        raise AuthError("Email is already registered.", status_code=409)

    user = User(
        email=clean_email,
        password_hash=generate_password_hash(password),
        role=UserRole(role),
        is_verified=False,
    )
    db.session.add(user)
    db.session.commit()

    send_verification_email(clean_email)
    return user


def verify_user_email(token: str) -> User:
    email = confirm_verification_token(token)
    if not email:
        raise AuthError("Verification link is invalid or has expired.", status_code=400)

    user = User.query.filter_by(email=email).first()
    if not user:
        raise AuthError("User not found.", status_code=404)

    if not user.is_verified:
        user.is_verified = True
        db.session.commit()

    return user


def authenticate_user(email: str, password: str) -> dict:
    clean_email = canonicalize_email(email)
    user = User.query.filter_by(email=clean_email).first()

    if not user or not check_password_hash(user.password_hash, password):
        raise AuthError("Invalid email or password.", status_code=401)

    if not user.is_verified:
        raise AuthError("Please verify your email before logging in.", status_code=403)

    claims = {"role": user.role.value}
    return {
        "access_token": create_access_token(identity=str(user.id), additional_claims=claims),
        "refresh_token": create_refresh_token(identity=str(user.id), additional_claims=claims),
    }


def revoke_token(jti: str) -> None:
    if not TokenBlocklist.query.filter_by(jti=jti).first():
        db.session.add(TokenBlocklist(jti=jti))
        db.session.commit()



def request_password_reset(email: str) -> None:
    clean_email = canonicalize_email(email)
    user = User.query.filter_by(email=clean_email).first()

    # Only send if user exists, but silently return either way to prevent email enumeration
    if user:
        send_password_reset_email(clean_email)

def reset_user_password(token: str, new_password: str) -> None:
    email = confirm_password_reset_token(token)
    if not email:
        raise AuthError("Password reset link is invalid or has expired.", status_code=400)

    user = User.query.filter_by(email=email).first()
    if not user:
        raise AuthError("User not found.", status_code=404)

    user.password_hash = generate_password_hash(new_password)
    db.session.commit()
