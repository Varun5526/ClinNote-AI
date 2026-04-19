"""Pydantic v2 schemas for ClinNote Guardian API responses."""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import date, datetime


# ── Alert / Risk Flag ────────────────────────────────────────────────
class Alert(BaseModel):
    severity: str = Field(..., description="RED | AMBER | GREEN")
    category: str = Field(..., description="beers | allergy | ddi | renal | lab")
    title: str
    description: str
    source_table: str = Field(..., description="medications | labs | visits")
    source_row_id: int | str
    recommendation: str = ""


# ── SOAP Note ────────────────────────────────────────────────────────
class SOAPSection(BaseModel):
    subjective: str = ""
    objective: str = ""
    assessment: str = ""
    plan: str = ""


class SOAPNote(BaseModel):
    sections: SOAPSection
    icd10_codes: list[str] = Field(default_factory=list, description="Suggested ICD-10 codes")
    summary: str = ""
    generated_at: datetime = Field(default_factory=datetime.utcnow)


# ── Confidence ───────────────────────────────────────────────────────
class ConfidenceScore(BaseModel):
    value: float = Field(..., ge=0, le=100, description="0-100 percentage")
    label: str = Field(..., description="High | Medium | Low")
    matched_data_points: int = 0
    explanation: str = ""


# ── Audit Trail ──────────────────────────────────────────────────────
class AuditEntry(BaseModel):
    timestamp: datetime
    agent: str
    action: str
    duration_ms: int
    details: str
    data_hash: str = ""


# ── Timeline Event ───────────────────────────────────────────────────
class TimelineEvent(BaseModel):
    id: int
    date: date
    visit_type: str
    reason: str
    notes: str = ""
    provider: str = ""
    vitals: dict = Field(default_factory=dict)


# ── Lab Result ───────────────────────────────────────────────────────
class LabResult(BaseModel):
    id: int
    test_name: str
    value: float
    unit: str
    status: str
    test_date: date
    reference_low: Optional[float] = None
    reference_high: Optional[float] = None


# ── Medication ───────────────────────────────────────────────────────
class MedicationInfo(BaseModel):
    id: int
    name: str
    generic_name: Optional[str] = None
    dose: str
    frequency: Optional[str] = None
    route: str = "Oral"
    status: str
    start_date: date
    end_date: Optional[date] = None
    reason: Optional[str] = None
    drug_class: Optional[str] = None
    flagged_beers: bool = False


# ── Patient Summary ─────────────────────────────────────────────────
class PatientSummary(BaseModel):
    id: str
    first_name: str
    last_name: str
    date_of_birth: date
    age: int
    gender: str
    blood_group: Optional[str] = None
    allergies: list[str] = Field(default_factory=list)
    conditions: list[str] = Field(default_factory=list)


# ── Full Dashboard Response ──────────────────────────────────────────
class PatientDashboard(BaseModel):
    patient: PatientSummary
    timeline: list[TimelineEvent]
    labs: list[LabResult]
    medications: list[MedicationInfo]
    alerts: list[Alert]
    soap_note: Optional[SOAPNote] = None
    confidence: Optional[ConfidenceScore] = None
    audit_trail: list[AuditEntry] = Field(default_factory=list)


# ── SOAP Approval Workflow ──────────────────────────────────────────
class SOAPApprovalRequest(BaseModel):
    """Payload for saving or approving a SOAP note."""
    subjective: str = ""
    objective: str = ""
    assessment: str = ""
    plan: str = ""
    icd10_codes: list[str] = Field(default_factory=list)
    summary: str = ""
    approved_by: str = "Dr. Anand Sharma"


class ClinicalNoteResponse(BaseModel):
    """Response schema for persisted clinical notes."""
    id: int
    patient_id: str
    subjective: str
    objective: str
    assessment: str
    plan: str
    icd10_codes: list[str] = Field(default_factory=list)
    summary: str = ""
    status: str  # draft | in_review | approved | amended
    approved_by: Optional[str] = None
    approved_at: Optional[datetime] = None
    version: int = 1
    created_at: datetime
    updated_at: datetime
