"""SQLAlchemy models for the 5 database tables."""

import uuid
from datetime import UTC, datetime
from sqlalchemy import JSON, Boolean, Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.core.database import Base


def _uuid():
    return str(uuid.uuid4())


class Clinic(Base):
    __tablename__ = "clinics"

    id = Column(UUID(as_uuid=False), primary_key=True, default=_uuid)
    name = Column(String(255), nullable=False)
    owner_phone = Column(String(32), nullable=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    twilio_number = Column(String(32), nullable=True)
    doctor_alert_phone = Column(String(32), nullable=True)
    timezone = Column(String(64), default="Europe/Berlin", nullable=False)
    business_hours = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(UTC), nullable=False)

    calls = relationship("Call", back_populates="clinic", cascade="all, delete-orphan")


class Call(Base):
    __tablename__ = "calls"

    id = Column(UUID(as_uuid=False), primary_key=True, default=_uuid)
    clinic_id = Column(UUID(as_uuid=False), ForeignKey("clinics.id"), nullable=False, index=True)

    # Patient info
    patient_name = Column(String(255), nullable=True)
    callback_phone = Column(String(32), nullable=True)
    is_existing_patient = Column(Boolean, default=False, nullable=False)

    # Call content
    issue_description = Column(Text, nullable=True)
    pain_level = Column(Integer, nullable=True)
    urgency_tier = Column(String(20), default="routine", nullable=False)  # emergency | urgent | routine

    # Vapi / Twilio data (filled later when webhook is wired)
    transcript = Column(Text, nullable=True)
    recording_url = Column(String(500), nullable=True)

    # Timestamps
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(UTC), nullable=False)
    contacted_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    clinic = relationship("Clinic", back_populates="calls")
    assessment = relationship("UrgencyAssessment", back_populates="call", uselist=False, cascade="all, delete-orphan")
    appointment = relationship("Appointment", back_populates="call", uselist=False, cascade="all, delete-orphan")
    alerts = relationship("Alert", back_populates="call", cascade="all, delete-orphan")


class UrgencyAssessment(Base):
    __tablename__ = "urgency_assessments"

    id = Column(UUID(as_uuid=False), primary_key=True, default=_uuid)
    call_id = Column(UUID(as_uuid=False), ForeignKey("calls.id"), nullable=False, index=True)
    level = Column(String(32), nullable=False)
    reasoning = Column(Text, nullable=True)
    symptoms = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(UTC), nullable=False)

    call = relationship("Call", back_populates="assessment")


class Appointment(Base):
    __tablename__ = "appointments"

    id = Column(UUID(as_uuid=False), primary_key=True, default=_uuid)
    call_id = Column(UUID(as_uuid=False), ForeignKey("calls.id"), nullable=False, index=True)
    patient_name = Column(String(255), nullable=True)
    callback_number = Column(String(32), nullable=True)
    note = Column(Text, nullable=True)
    requested_at = Column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC), nullable=False
    )
    status = Column(String(32), default="requested")

    call = relationship("Call", back_populates="appointment")


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(UUID(as_uuid=False), primary_key=True, default=_uuid)
    call_id = Column(UUID(as_uuid=False), ForeignKey("calls.id"), nullable=False, index=True)
    channel = Column(String(16), nullable=False)
    status = Column(String(32), default="pending")
    sent_at = Column(DateTime(timezone=True), nullable=True)

    call = relationship("Call", back_populates="alerts")