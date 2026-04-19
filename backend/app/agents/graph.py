"""LangGraph Workflow — Orchestrates the ClinNote pipeline with self-reflection loop."""

from app.agents.agent1_context import agent1_retrieve
from app.agents.agent2_reasoner import agent2_reason
from app.agents.validator import validate_soap
from app.rules.safety_engine import run_safety_checks
from app.audit.logger import AuditLogger
from app.schemas import PatientDashboard, PatientSummary, TimelineEvent, LabResult, MedicationInfo


MAX_RETRIES = 2


def run_rule_engine(state: dict) -> dict:
    """Run all deterministic safety checks."""
    audit = AuditLogger()
    audit.start("rule_engine", "safety_checks")

    alerts = run_safety_checks(
        patient=state["patient_data"],
        medications=state["meds_data"],
        labs=state["labs_data"],
        conditions=state["patient_data"].get("conditions")
    )

    audit.end("rule_engine", "safety_checks",
              f"Generated {len(alerts)} safety alerts",
              data={"alert_count": len(alerts)})

    return {
        **state,
        "safety_alerts": alerts,
        "audit_log": state.get("audit_log", []) + audit.get_entries()
    }


def should_retry(state: dict) -> str:
    """Conditional edge: retry Agent 2 if validation failed and retries remain."""
    if state.get("validation_passed", False):
        return "end"
    elif state.get("retry_count", 0) >= MAX_RETRIES:
        return "end"  # Accept what we have after max retries
    else:
        return "retry"


def run_pipeline(patient_id: str) -> dict:
    """
    Execute the full ClinNote pipeline synchronously.
    Flow: agent1 → rule_engine → agent2 → validate → (retry or end)
    """
    # Initialize state
    state = {
        "patient_id": patient_id,
        "audit_log": [],
        "retry_count": 0,
        "validation_passed": False,
        "validation_errors": [],
    }

    # Step 1: Agent 1 — Context Builder
    state = agent1_retrieve(state)
    if state.get("error"):
        return state

    # Step 2: Rule Engine — Safety Checks
    state = run_rule_engine(state)

    # Step 3+4: Agent 2 + Validation (with retry loop)
    for attempt in range(MAX_RETRIES + 1):
        state = agent2_reason(state)
        state = validate_soap(state)

        if state.get("validation_passed", False):
            break

    return state


def build_dashboard_response(state: dict) -> PatientDashboard:
    """Convert pipeline state to the API response schema."""
    patient_data = state.get("patient_data", {})

    patient_summary = PatientSummary(
        id=patient_data.get("id", ""),
        first_name=patient_data.get("first_name", ""),
        last_name=patient_data.get("last_name", ""),
        date_of_birth=patient_data.get("date_of_birth"),
        age=patient_data.get("age", 0),
        gender=patient_data.get("gender", ""),
        blood_group=patient_data.get("blood_group"),
        allergies=patient_data.get("allergies", []),
        conditions=patient_data.get("conditions", [])
    )

    timeline = [
        TimelineEvent(
            id=v["id"], date=v["visit_date"], visit_type=v.get("visit_type", "Follow-up"),
            reason=v["reason"], notes=v.get("notes", ""),
            provider=v.get("provider", ""), vitals=v.get("vitals", {})
        ) for v in state.get("visits_data", [])
    ]

    labs = [
        LabResult(
            id=l["id"], test_name=l["test_name"], value=l["value"],
            unit=l["unit"], status=l.get("status", "normal"),
            test_date=l["test_date"],
            reference_low=l.get("reference_low"),
            reference_high=l.get("reference_high")
        ) for l in state.get("labs_data", [])
    ]

    medications = [
        MedicationInfo(
            id=m["id"], name=m["name"], generic_name=m.get("generic_name"),
            dose=m["dose"], frequency=m.get("frequency"), route=m.get("route", "Oral"),
            status=m["status"], start_date=m["start_date"],
            end_date=m.get("end_date"), reason=m.get("reason"),
            drug_class=m.get("drug_class"), flagged_beers=m.get("flagged_beers", False)
        ) for m in state.get("meds_data", [])
    ]

    return PatientDashboard(
        patient=patient_summary,
        timeline=timeline,
        labs=labs,
        medications=medications,
        alerts=state.get("safety_alerts", []),
        soap_note=state.get("soap_note"),
        confidence=state.get("confidence"),
        audit_trail=state.get("audit_log", [])
    )
