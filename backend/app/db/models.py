"""SQLAlchemy ORM models for ClinNote Guardian."""

from sqlalchemy import (
    Column, String, Integer, Float, Date, DateTime, Boolean, Text, ForeignKey, JSON
)
from sqlalchemy.orm import DeclarativeBase, relationship
from datetime import datetime


class Base(DeclarativeBase):
    pass


class Patient(Base):
    __tablename__ = "patients"

    id = Column(String(10), primary_key=True)  # e.g. "P123"
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    date_of_birth = Column(Date, nullable=False)
    gender = Column(String(10), nullable=False)
    blood_group = Column(String(5))
    phone = Column(String(20))
    address = Column(Text)
    allergies = Column(JSON, default=list)  # ["Penicillin", "Sulfa"]
    conditions = Column(JSON, default=list)  # ["Type 2 Diabetes", "Hypertension"]
    emergency_contact = Column(String(200))
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    visits = relationship("Visit", back_populates="patient", order_by="Visit.visit_date.desc()")
    labs = relationship("Lab", back_populates="patient", order_by="Lab.test_date.desc()")
    medications = relationship("Medication", back_populates="patient")
    clinical_notes = relationship("ClinicalNote", back_populates="patient", order_by="ClinicalNote.updated_at.desc()")


class Visit(Base):
    __tablename__ = "visits"

    id = Column(Integer, primary_key=True, autoincrement=True)
    patient_id = Column(String(10), ForeignKey("patients.id"), nullable=False)
    visit_date = Column(Date, nullable=False)
    visit_type = Column(String(50), default="Follow-up")  # "Initial", "Follow-up", "Emergency"
    reason = Column(String(500), nullable=False)
    notes = Column(Text)
    vitals = Column(JSON, default=dict)  # {"bp": "130/85", "pulse": 78, "temp": 98.6, "weight_kg": 72}
    provider = Column(String(100), default="Dr. Anand Sharma")
    created_at = Column(DateTime, default=datetime.utcnow)

    patient = relationship("Patient", back_populates="visits")


class Lab(Base):
    __tablename__ = "labs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    patient_id = Column(String(10), ForeignKey("patients.id"), nullable=False)
    test_name = Column(String(100), nullable=False)  # "HbA1c", "eGFR", "Creatinine"
    value = Column(Float, nullable=False)
    unit = Column(String(20), nullable=False)  # "%", "mL/min", "mg/dL"
    reference_low = Column(Float)
    reference_high = Column(Float)
    status = Column(String(20), default="normal")  # "normal", "high", "low", "critical"
    test_date = Column(Date, nullable=False)
    lab_name = Column(String(100), default="City Central Lab")
    created_at = Column(DateTime, default=datetime.utcnow)

    patient = relationship("Patient", back_populates="labs")


class Medication(Base):
    __tablename__ = "medications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    patient_id = Column(String(10), ForeignKey("patients.id"), nullable=False)
    name = Column(String(200), nullable=False)
    generic_name = Column(String(200))
    dose = Column(String(100), nullable=False)  # "500mg twice daily"
    route = Column(String(50), default="Oral")
    frequency = Column(String(100))  # "Twice daily", "Once daily"
    status = Column(String(20), default="active")  # "active", "discontinued", "hold"
    start_date = Column(Date, nullable=False)
    end_date = Column(Date)  # NULL if still active
    prescribed_by = Column(String(100), default="Dr. Anand Sharma")
    reason = Column(String(300))
    flagged_beers = Column(Boolean, default=False)
    drug_class = Column(String(100))  # "Biguanide", "Benzodiazepine", etc.
    created_at = Column(DateTime, default=datetime.utcnow)

    patient = relationship("Patient", back_populates="medications")


class ClinicalNote(Base):
    """Persisted SOAP notes with physician approval workflow."""
    __tablename__ = "clinical_notes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    patient_id = Column(String(10), ForeignKey("patients.id"), nullable=False)
    subjective = Column(Text, default="")
    objective = Column(Text, default="")
    assessment = Column(Text, default="")
    plan = Column(Text, default="")
    icd10_codes = Column(JSON, default=list)
    summary = Column(Text, default="")
    status = Column(String(20), default="draft")  # draft | in_review | approved | amended
    approved_by = Column(String(100))
    approved_at = Column(DateTime)
    version = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    patient = relationship("Patient", back_populates="clinical_notes")
