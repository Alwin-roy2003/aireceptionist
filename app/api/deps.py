"""API dependencies - get_current_clinic from a JWT token."""

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app import models
from app.core.database import get_db
from app.core.security import decode_access_token

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")


def get_current_clinic(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> models.Clinic:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    clinic_id = decode_access_token(token)
    if clinic_id is None:
        raise credentials_exception
    clinic = db.query(models.Clinic).filter(models.Clinic.id == clinic_id).first()
    if clinic is None:
        raise credentials_exception
    return clinic
