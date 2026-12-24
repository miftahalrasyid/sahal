import secrets
import uuid
from datetime import datetime, timezone
from api.extensions import db

def generate_assign_id() -> str:
    """Generate a short, URL-safe unique invite code for an unlinked member slot."""
    return secrets.token_urlsafe(8)

class Team(db.Model):
    __tablename__ = "teams"

    id = db.Column(db.Uuid, primary_key=True, default=uuid.uuid4)
    name = db.Column(db.String(255), nullable=False)
    user_id = db.Column(db.Uuid, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    total_members = db.Column(db.Integer, nullable=False, default=0)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    admin = db.relationship("User", back_populates="owned_teams")
    members = db.relationship(
        "UserHasTeam",
        back_populates="team",
        order_by="UserHasTeam.order_number",
        cascade="all, delete-orphan",
    )

class UserHasTeam(db.Model):
    __tablename__ = "user_has_team"

    id = db.Column(db.Uuid, primary_key=True, default=uuid.uuid4)
    team_id = db.Column(db.Uuid, db.ForeignKey("teams.id", ondelete="CASCADE"), nullable=False, index=True)
    # Starts as the admin's user_id when created, then updates to the member's user_id when linked
    user_id = db.Column(db.Uuid, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    is_linked = db.Column(db.Boolean, nullable=False, default=False)
    name = db.Column(db.String(255), nullable=False)
    assign_id = db.Column(db.String(64), unique=True, nullable=True, default=generate_assign_id, index=True)
    order_number = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    team = db.relationship("Team", back_populates="members")
    user = db.relationship("User", back_populates="memberships")

    def claim_by_user(self, member_user_id: uuid.UUID) -> None:
        """Link this placeholder slot to a real registered user and clear assign_id."""
        self.user_id = member_user_id
        self.is_linked = True
        self.assign_id = None
