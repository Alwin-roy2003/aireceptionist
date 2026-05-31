"""Auth HTTP routes - register, login, me."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import models
from app.api.deps import get_current_clinic
from app.core.database import get_db
from app.core.security import create_access_token
from app.schemas.clinic import ClinicCreate, ClinicLogin, ClinicOut, Token
from app.services import auth_service

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=ClinicOut, status_code=status.HTTP_201_CREATED)
def register(data: ClinicCreate, db: Session = Depends(get_db)):
    try:
        return auth_service.register_clinic(db, data)
    except auth_service.EmailAlreadyRegistered:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered",
        ) from None


@router.post("/login", response_model=Token)
def login(data: ClinicLogin, db: Session = Depends(get_db)):
    try:
        clinic = auth_service.authenticate_clinic(db, data.email, data.password)
    except auth_service.InvalidCredentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
        ) from None
    return Token(access_token=create_access_token(subject=clinic.id))


@router.get("/me", response_model=ClinicOut)
def read_me(current_clinic: models.Clinic = Depends(get_current_clinic)):
    return current_clinic
