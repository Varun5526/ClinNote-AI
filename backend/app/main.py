"""ClinNote Guardian — FastAPI Backend with SSE Streaming."""

import json
import asyncio
from datetime import datetime, date
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sse_starlette.sse import EventSourceResponse

from app.schemas import SOAPApprovalRequest, ClinicalNoteResponse
from app.db.models import Base, ClinicalNote
from app.db.session import sync_engine, get_sync_session as _get_session

from app.agents.graph import run_pipeline, build_dashboard_response

# ── Custom JSON encoder for dates ────────────────────────────────────
class DateEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, (date, datetime)):
            return obj.isoformat()
        return super().default(obj)


# ── App Setup ────────────────────────────────────────────────────────
app = FastAPI(
    title="ClinNote Guardian API",
    description="AI-powered clinical intelligence system with deterministic safety checks",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001", "http://127.0.0.1:3000", "http://127.0.0.1:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Auto-create tables on startup ────────────────────────────────────
@app.on_event("startup")
def create_tables():
    Base.metadata.create_all(bind=sync_engine)


# ── Health Check ─────────────────────────────────────────────────────
@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "service": "ClinNote Guardian", "timestamp": datetime.utcnow().isoformat()}


# ── Patient List ─────────────────────────────────────────────────────
@app.get("/api/patients")
async def list_patients():
    """Return list of available demo patients."""
    from app.db.session import get_sync_session
    from app.db.models import Patient

    session = get_sync_session()
    try:
        patients = session.query(Patient).all()
        result = []
        for p in patients:
            age = _calc_age(p.date_of_birth)
            result.append({
                "id": p.id,
                "name": f"{p.first_name} {p.last_name}",
                "age": age,
                "gender": p.gender,
                "conditions": p.conditions or [],
            })
        return result
    finally:
        session.close()


# ── Full Patient Dashboard (Sync) ────────────────────────────────────
@app.get("/api/patient/{patient_id}")
async def get_patient_dashboard(patient_id: str):
    """Run complete pipeline and return full dashboard data."""
    # Run pipeline in thread pool to avoid blocking
    loop = asyncio.get_event_loop()
    state = await loop.run_in_executor(None, run_pipeline, patient_id.upper())

    if state.get("error"):
        raise HTTPException(status_code=404, detail=state["error"])

    dashboard = build_dashboard_response(state)

    # Serialize with date handling
    response_data = json.loads(
        json.dumps(dashboard.model_dump(), cls=DateEncoder)
    )
    return JSONResponse(content=response_data)


# ── SSE Streaming Endpoint ───────────────────────────────────────────
@app.get("/api/patient/{patient_id}/stream")
async def stream_patient_analysis(patient_id: str):
    """Stream pipeline stages and SOAP note generation via SSE."""

    async def event_generator():
        # Stage 1: Context retrieval
        yield {
            "event": "status",
            "data": json.dumps({"stage": "agent1", "message": "Retrieving patient data...", "progress": 10})
        }

        loop = asyncio.get_event_loop()

        # Run Agent 1
        from app.agents.agent1_context import agent1_retrieve
        state = {"patient_id": patient_id.upper(), "audit_log": [], "retry_count": 0, "validation_passed": False, "validation_errors": []}
        state = await loop.run_in_executor(None, agent1_retrieve, state)

        if state.get("error"):
            yield {
                "event": "error",
                "data": json.dumps({"message": state["error"]})
            }
            return

        yield {
            "event": "status",
            "data": json.dumps({
                "stage": "agent1_complete",
                "message": f"Retrieved {len(state.get('visits_data', []))} visits, {len(state.get('labs_data', []))} labs, {len(state.get('meds_data', []))} medications",
                "progress": 30
            })
        }

        # Stage 2: Rule engine
        yield {
            "event": "status",
            "data": json.dumps({"stage": "rule_engine", "message": "Running safety checks...", "progress": 40})
        }

        from app.agents.graph import run_rule_engine
        state = await loop.run_in_executor(None, run_rule_engine, state)

        alerts_data = [a.model_dump() for a in state.get("safety_alerts", [])]
        yield {
            "event": "alerts",
            "data": json.dumps(alerts_data, cls=DateEncoder)
        }

        yield {
            "event": "status",
            "data": json.dumps({
                "stage": "rule_engine_complete",
                "message": f"Found {len(state.get('safety_alerts', []))} safety alerts",
                "progress": 50
            })
        }

        # Stage 3: Agent 2 — SOAP generation
        yield {
            "event": "status",
            "data": json.dumps({"stage": "agent2", "message": "Generating SOAP note with AI...", "progress": 60})
        }

        from app.agents.agent2_reasoner import agent2_reason
        from app.agents.validator import validate_soap

        for attempt in range(3):
            state = await loop.run_in_executor(None, agent2_reason, state)
            state = await loop.run_in_executor(None, validate_soap, state)

            if attempt > 0:
                yield {
                    "event": "status",
                    "data": json.dumps({"stage": "retry", "message": f"Validation retry {attempt}...", "progress": 70 + attempt * 5})
                }

            if state.get("validation_passed", False):
                break

        yield {
            "event": "status",
            "data": json.dumps({
                "stage": "agent2_complete",
                "message": "SOAP note generated" + (" (validated ✓)" if state.get("validation_passed") else " (best effort)"),
                "progress": 85
            })
        }

        # Stream SOAP content
        soap = state.get("soap_note")
        if soap:
            soap_data = soap.model_dump() if hasattr(soap, 'model_dump') else soap
            yield {
                "event": "soap",
                "data": json.dumps(soap_data, cls=DateEncoder)
            }

        # Send confidence
        confidence = state.get("confidence")
        if confidence:
            conf_data = confidence.model_dump() if hasattr(confidence, 'model_dump') else confidence
            yield {
                "event": "confidence",
                "data": json.dumps(conf_data, cls=DateEncoder)
            }

        # Final complete event with full dashboard
        dashboard = build_dashboard_response(state)
        yield {
            "event": "complete",
            "data": json.dumps(dashboard.model_dump(), cls=DateEncoder)
        }

    return EventSourceResponse(event_generator())


# ── SOAP Note: Save Draft ────────────────────────────────────────────
@app.post("/api/patient/{patient_id}/soap/save")
async def save_soap_draft(patient_id: str, payload: SOAPApprovalRequest):
    """Save or update a SOAP note draft for a patient."""
    session = _get_session()
    try:
        # Look for an existing non-approved note
        existing = (
            session.query(ClinicalNote)
            .filter(ClinicalNote.patient_id == patient_id.upper())
            .filter(ClinicalNote.status.in_(["draft", "in_review"]))
            .first()
        )

        if existing:
            existing.subjective = payload.subjective
            existing.objective = payload.objective
            existing.assessment = payload.assessment
            existing.plan = payload.plan
            existing.icd10_codes = payload.icd10_codes
            existing.summary = payload.summary
            existing.status = "in_review"
            existing.version += 1
            existing.updated_at = datetime.utcnow()
            session.commit()
            session.refresh(existing)
            note = existing
        else:
            note = ClinicalNote(
                patient_id=patient_id.upper(),
                subjective=payload.subjective,
                objective=payload.objective,
                assessment=payload.assessment,
                plan=payload.plan,
                icd10_codes=payload.icd10_codes,
                summary=payload.summary,
                status="in_review",
            )
            session.add(note)
            session.commit()
            session.refresh(note)

        return _note_to_response(note)
    finally:
        session.close()


# ── SOAP Note: Approve & Sign ────────────────────────────────────────
@app.post("/api/patient/{patient_id}/soap/approve")
async def approve_soap_note(patient_id: str, payload: SOAPApprovalRequest):
    """Approve and digitally sign a SOAP note."""
    session = _get_session()
    try:
        # Save final content first, then approve
        existing = (
            session.query(ClinicalNote)
            .filter(ClinicalNote.patient_id == patient_id.upper())
            .filter(ClinicalNote.status.in_(["draft", "in_review"]))
            .first()
        )

        now = datetime.utcnow()

        if existing:
            existing.subjective = payload.subjective
            existing.objective = payload.objective
            existing.assessment = payload.assessment
            existing.plan = payload.plan
            existing.icd10_codes = payload.icd10_codes
            existing.summary = payload.summary
            existing.status = "approved"
            existing.approved_by = payload.approved_by
            existing.approved_at = now
            existing.version += 1
            existing.updated_at = now
            session.commit()
            session.refresh(existing)
            note = existing
        else:
            note = ClinicalNote(
                patient_id=patient_id.upper(),
                subjective=payload.subjective,
                objective=payload.objective,
                assessment=payload.assessment,
                plan=payload.plan,
                icd10_codes=payload.icd10_codes,
                summary=payload.summary,
                status="approved",
                approved_by=payload.approved_by,
                approved_at=now,
            )
            session.add(note)
            session.commit()
            session.refresh(note)

        return _note_to_response(note)
    finally:
        session.close()


# ── SOAP Note: Get Saved Notes ───────────────────────────────────────
@app.get("/api/patient/{patient_id}/notes")
async def get_patient_notes(patient_id: str):
    """Retrieve all saved clinical notes for a patient."""
    session = _get_session()
    try:
        notes = (
            session.query(ClinicalNote)
            .filter(ClinicalNote.patient_id == patient_id.upper())
            .order_by(ClinicalNote.updated_at.desc())
            .all()
        )
        return [_note_to_response(n) for n in notes]
    finally:
        session.close()


def _note_to_response(note: ClinicalNote) -> dict:
    """Convert a ClinicalNote ORM object to a response dict."""
    return {
        "id": note.id,
        "patient_id": note.patient_id,
        "subjective": note.subjective or "",
        "objective": note.objective or "",
        "assessment": note.assessment or "",
        "plan": note.plan or "",
        "icd10_codes": note.icd10_codes or [],
        "summary": note.summary or "",
        "status": note.status,
        "approved_by": note.approved_by,
        "approved_at": note.approved_at.isoformat() if note.approved_at else None,
        "version": note.version,
        "created_at": note.created_at.isoformat() if note.created_at else None,
        "updated_at": note.updated_at.isoformat() if note.updated_at else None,
    }


def _calc_age(dob) -> int:
    today = date.today()
    return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
