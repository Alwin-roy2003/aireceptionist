"""Create one demo clinic so we can log in. Run once: python seed_clinic.py"""
import bcrypt

from app import models
from app.core.database import SessionLocal

EMAIL = "demo@clinic.com"
PASSWORD = "demo1234"
NAME = "Demo Dental Clinic"


def main():
    db = SessionLocal()
    try:
        existing = db.query(models.Clinic).filter(models.Clinic.email == EMAIL).first()
        if existing:
            print(f"Clinic already exists: {EMAIL} / {PASSWORD}")
            return

        hashed = bcrypt.hashpw(PASSWORD.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
        clinic = models.Clinic(
            name=NAME,
            email=EMAIL,
            hashed_password=hashed,
            owner_phone="+49 30 12345678",
            doctor_alert_phone="+49 30 12345678",
            twilio_number="+49 30 99999999",
            timezone="Europe/Berlin",
            business_hours={
                "mon": {"open": "09:00", "close": "18:00"},
                "tue": {"open": "09:00", "close": "18:00"},
                "wed": {"open": "09:00", "close": "18:00"},
                "thu": {"open": "09:00", "close": "18:00"},
                "fri": {"open": "09:00", "close": "17:00"},
            },
        )
        db.add(clinic)
        db.commit()
        print(f"Created clinic — log in with: {EMAIL} / {PASSWORD}")
    finally:
        db.close()


if __name__ == "__main__":
    main()