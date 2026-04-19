"""TypedDict state schema for the ClinNote LangGraph pipeline."""

from typing import TypedDict, Optional
from app.schemas import Alert, SOAPNote, ConfidenceScore, AuditEntry


class ClinNoteState(TypedDict, total=False):
    """Shared state for the LangGraph clinical pipeline."""

    # Input
    patient_id: str

    # Agent 1 output
    patient_data: dict          # Raw patient record
    visits_data: list[dict]     # Visit history rows
    labs_data: list[dict]       # Lab result rows
    meds_data: list[dict]       # Medication rows
    fhir_bundle: dict           # FHIR R4 JSON bundle

    # Rule engine output
    safety_alerts: list[Alert]

    # Agent 2 output
    soap_note: Optional[SOAPNote]
    icd10_suggestions: list[str]
    confidence: Optional[ConfidenceScore]

    # Validator output
    validation_passed: bool
    validation_errors: list[str]
    retry_count: int

    # Audit trail
    audit_log: list[AuditEntry]

    # Error handling
    error: Optional[str]
