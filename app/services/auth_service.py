"""Auth service - business logic for registration and authentication."""

from sqlalchemy.orm import Session

from app import models
from app.core.security import hash_password, verify_password
from app.schemas.clinic import ClinicCreate


class EmailAlreadyRegistered(Exception):
    pass


class InvalidCredentials(Exception):
    pass


def register_clinic(db: Session, data: ClinicCreate) -> models.Clinic:
    existing = db.query(models.Clinic).filter(models.Clinic.email == data.email).first()
    if existing:
        raise EmailAlreadyRegistered()
    clinic = models.Clinic(
        name=data.name,
        email=data.email,
        owner_phone=data.owner_phone,
        hashed_password=hash_password(data.password),
    )
    db.add(clinic)
    db.commit()
    db.refresh(clinic)
    return clinic


def authenticate_clinic(db: Session, email: str, password: str) -> models.Clinic:
    clinic = db.query(models.Clinic).filter(models.Clinic.email == email).first()
    if not clinic or not verify_password(password, clinic.hashed_password):
        raise InvalidCredentials()
    return clinic
