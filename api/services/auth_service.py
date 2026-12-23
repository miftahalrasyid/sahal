
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import create_access_token, create_refresh_token
from api.extensions import db
from api.models.user_model import User
from api.utils.sanitizers import canonicalize_email

class AuthError(Exception):
    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code

def register_user(email: str, password: str, role: str = "user") -> User:
    clean_email = canonicalize_email(email)

    if User.query.filter_by(email=clean_email).first():
        raise AuthError("Email is already registered.", status_code=409)

    user = User(
        email=clean_email,
        password_hash=generate_password_hash(password),
        role=role,
    )
    db.session.add(user)
    db.session.commit()
    return user

def authenticate_user(email: str, password: str) -> dict:
    clean_email = canonicalize_email(email)
    user = User.query.filter_by(email=clean_email).first()

    if not user or not check_password_hash(user.password_hash, password):
        raise AuthError("Invalid email or password.", status_code=401)

    claims = {"role": user.role}
    return {
        "access_token": create_access_token(identity=str(user.id), additional_claims=claims),
        "refresh_token": create_refresh_token(identity=str(user.id), additional_claims=claims),
    }
