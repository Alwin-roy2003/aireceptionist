"""Pydantic schemas for clinic registration, login, and responses."""

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class ClinicCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)
    owner_phone: str | None = Field(default=None, max_length=32)


class ClinicLogin(BaseModel):
    email: EmailStr
    password: str


class ClinicOut(BaseModel):
    id: str
    name: str
    email: EmailStr
    owner_phone: str | None = None

    model_config = ConfigDict(from_attributes=True)


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
