import os
from werkzeug.security import generate_password_hash
from api import create_app
from api.extensions import db
from api.models.user_model import User, UserRole
from api.utils.sanitizers import canonicalize_email

SEED_USERS = [
    {
        "email": os.environ.get("SEED_ADMIN_EMAIL", "admin@sahal.com"),
        "password": os.environ.get("SEED_ADMIN_PASSWORD", "Admin1234!"),
        "role": UserRole.ADMIN,
    },
    {
        "email": os.environ.get("SEED_USER_EMAIL", "user@sahal.com"),
        "password": os.environ.get("SEED_USER_PASSWORD", "User1234!"),
        "role": UserRole.USER,
    },
]

def seed_database() -> None:
    app = create_app()

    with app.app_context():
        created_count = 0

        for entry in SEED_USERS:
            clean_email = canonicalize_email(entry["email"])
            existing_user = User.query.filter_by(email=clean_email).first()

            if existing_user:
                print(f"[SKIP] User already exists: {clean_email} ({existing_user.role.value})")
                continue

            user = User(
                email=clean_email,
                password_hash=generate_password_hash(entry["password"]),
                role=entry["role"],
                is_verified=True,  # Pre-verified so you can log in immediately
            )
            db.session.add(user)
            created_count += 1
            print(f"[CREATED] {clean_email} ({entry['role'].value})")

        if created_count > 0:
            db.session.commit()
            print(f"Done! Seeded {created_count} user(s).")
        else:
            print("Database already seeded. No changes made.")

if __name__ == "__main__":
    seed_database()
