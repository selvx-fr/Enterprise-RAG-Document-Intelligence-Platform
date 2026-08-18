import sys
import os

# Add backend to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from app.db.database import init_db, SessionLocal
from app.db.repositories import UserRepository, AuditRepository
from app.core.security import get_password_hash

def setup():
    print("Initializing Database schema...")
    init_db()
    db = SessionLocal()

    # Seed Admin
    admin_email = "admin@enterprise.ai"
    admin = UserRepository.get_by_email(db, admin_email)
    if not admin:
        admin = UserRepository.create(
            db,
            email=admin_email,
            hashed_password=get_password_hash("Admin@123"),
            full_name="Enterprise System Administrator",
            role="ADMIN",
            department="Executive"
        )
        print(f"Created default ADMIN account: {admin_email} / Admin@123")
    else:
        print(f"Admin account {admin_email} already exists.")

    # Seed Regular User
    user_email = "user@enterprise.ai"
    user = UserRepository.get_by_email(db, user_email)
    if not user:
        user = UserRepository.create(
            db,
            email=user_email,
            hashed_password=get_password_hash("User@123"),
            full_name="Enterprise Associate",
            role="USER",
            department="Engineering"
        )
        print(f"Created default USER account: {user_email} / User@123")
    else:
        print(f"User account {user_email} already exists.")

    db.close()
    print("Database initialization complete.")

if __name__ == "__main__":
    setup()
