"""Agent 1 — Context Builder. Executes SQL queries and maps to FHIR R4."""

from datetime import date
from app.db.session import get_sync_session
from app.db.models import Patient, Visit, Lab, Medication
from app.fhir.mapper import build_fhir_bundle
from app.audit.logger import AuditLogger


def _row_to_dict(row) -> dict:
    """Convert SQLAlchemy row to dict."""
    d = {}
    for col in row.__table__.columns:
        val = getattr(row, col.name)
        if isinstance(val, date):
            d[col.name] = val
        else:
            d[col.name] = val
    return d


def _calculate_age(dob: date) -> int:
    today = date.today()
    return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))


def agent1_retrieve(state: dict) -> dict:
    """
    Agent 1: Context Builder
    - Executes SQL queries for the patient
    - Assembles structured data
    - Maps to FHIR R4 bundle
    """
    audit = AuditLogger()
    patient_id = state["patient_id"]

    audit.start("agent1", "sql_query")

    session = get_sync_session()
    try:
        # Query patient
        patient = session.query(Patient).filter(Patient.id == patient_id).first()
        if not patient:
            audit.end("agent1", "sql_query", f"Patient {patient_id} not found")
            return {
                **state,
                "error": f"Patient {patient_id} not found",
                "audit_log": state.get("audit_log", []) + audit.get_entries()
            }

        patient_dict = _row_to_dict(patient)
        patient_dict["age"] = _calculate_age(patient.date_of_birth)

        # Query visits
        visits = session.query(Visit).filter(Visit.patient_id == patient_id)\
            .order_by(Visit.visit_date.desc()).all()
        visits_data = [_row_to_dict(v) for v in visits]

        # Query labs
        labs = session.query(Lab).filter(Lab.patient_id == patient_id)\
            .order_by(Lab.test_date.desc()).all()
        labs_data = [_row_to_dict(l) for l in labs]

        # Query medications
        meds = session.query(Medication).filter(Medication.patient_id == patient_id).all()
        meds_data = [_row_to_dict(m) for m in meds]

        audit.end("agent1", "sql_query",
                  f"Retrieved: {len(visits_data)} visits, {len(labs_data)} labs, {len(meds_data)} medications",
                  data={"patient_id": patient_id})

        # Build FHIR bundle
        audit.start("agent1", "fhir_mapping")
        fhir_bundle = build_fhir_bundle(patient_dict, visits_data, labs_data, meds_data)
        audit.end("agent1", "fhir_mapping",
                  f"FHIR R4 Bundle: {fhir_bundle['total']} resources",
                  data=fhir_bundle)

    finally:
        session.close()

    return {
        **state,
        "patient_data": patient_dict,
        "visits_data": visits_data,
        "labs_data": labs_data,
        "meds_data": meds_data,
        "fhir_bundle": fhir_bundle,
        "audit_log": state.get("audit_log", []) + audit.get_entries()
    }
