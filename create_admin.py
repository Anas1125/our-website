"""CLI helper to create or reset an Admin CMS account securely.

Usage:
    python create_admin.py --email owner@agency.com --password "YourStrongPassword"
    python create_admin.py   # prompts interactively or reads ADMIN_EMAIL / ADMIN_PASSWORD
"""
import argparse
import getpass
import os
import sys

from dotenv import load_dotenv

from app.database import Base, SessionLocal, engine
from app.models import AdminUser
from app.security import hash_password

load_dotenv()


def main() -> int:
    parser = argparse.ArgumentParser(description="Create or reset an Admin CMS user.")
    parser.add_argument("--email", help="Admin email address")
    parser.add_argument("--password", help="Admin password (min 8 characters)")
    args = parser.parse_args()

    email = (args.email or os.getenv("ADMIN_EMAIL") or "").strip().lower()
    if not email:
        email = input("Admin email: ").strip().lower()
    if "@" not in email:
        print("Error: Please provide a valid email address.", file=sys.stderr)
        return 1

    password = args.password or os.getenv("ADMIN_PASSWORD") or ""
    if not password:
        password = getpass.getpass("Admin password (min 8 chars): ")
    if len(password) < 8:
        print("Error: Password must be at least 8 characters long.", file=sys.stderr)
        return 1

    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        user = db.query(AdminUser).filter(AdminUser.email == email).first()
        hashed = hash_password(password)
        if user:
            user.hashed_password = hashed
            db.commit()
            print(f"Updated password for existing admin user: {email}")
        else:
            user = AdminUser(email=email, hashed_password=hashed)
            db.add(user)
            db.commit()
            print(f"Created admin user: {email}")
        return 0
    finally:
        db.close()


if __name__ == "__main__":
    raise SystemExit(main())
