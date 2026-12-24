import enum
import uuid
from datetime import datetime, timezone
from api.extensions import db

class UserRole(str, enum.Enum):
    USER = "user"
    ADMIN = "admin"

class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Uuid, primary_key=True, default=uuid.uuid4)
    name = db.Column(db.String(255), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(
        db.Enum(UserRole, values_callable=lambda x: [e.value for e in x], native_enum=False),
        nullable=False,
        default=UserRole.USER,
    )
    is_verified = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    owned_teams = db.relationship("Team", back_populates="admin", cascade="all, delete-orphan")
    memberships = db.relationship("UserHasTeam", back_populates="user")

    def __init__(self, **kwargs):
        if not kwargs.get("name") and kwargs.get("email"):
            kwargs["name"] = kwargs["email"].split("@", 1)[0]
        super().__init__(**kwargs)
