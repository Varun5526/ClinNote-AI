"""Agent 2 — Clinical Reasoner. Uses Gemini 2.5 Flash to generate SOAP notes."""

import os
import json
from datetime import datetime
from dotenv import load_dotenv
from app.schemas import SOAPNote, SOAPSection, ConfidenceScore
from app.audit.logger import AuditLogger

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# System prompt for clinical SOAP note generation
SYSTEM_PROMPT = """You are ClinNote Guardian AI, a clinical documentation assistant. 
You generate structured SOAP notes from FHIR R4 patient data. 

CRITICAL RULES:
1. ONLY reference medications, conditions, dates, and lab values that appear in the provided data.
2. NEVER invent or hallucinate medications, lab results, or clinical findings.
3. Apply temporal reasoning (e.g., "Visit gap: 35 days", "HbA1c trend: improving").
4. Reference specific source data (e.g., "Per visit on 2024-02-12", "Lab: HbA1c 7.5%").
5. Include ICD-10 codes relevant to the documented conditions.
6. Assess confidence based on data completeness.

OUTPUT FORMAT: Respond ONLY with valid JSON matching this exact schema:
{
  "sections": {
    "subjective": "Patient's reported symptoms and history...",
    "objective": "Vitals, lab results, physical findings...",
    "assessment": "Clinical assessment with ICD-10 references...",
    "plan": "Treatment plan, follow-ups, medication changes..."
  },
  "icd10_codes": ["E11.65", "I10"],
  "summary": "Brief one-line clinical summary",
  "confidence_value": 85,
  "confidence_explanation": "Based on N matched data points from M visits",
  "matched_data_points": 12
}
"""


def _build_context_prompt(state: dict) -> str:
    """Build the context injection prompt from FHIR bundle and safety alerts."""
    patient = state.get("patient_data", {})
    fhir = state.get("fhir_bundle", {})
    alerts = state.get("safety_alerts", [])
    validation_errors = state.get("validation_errors", [])

    context = f"""
=== PATIENT CONTEXT (FHIR R4 Bundle) ===
Patient: {patient.get('first_name', '')} {patient.get('last_name', '')}
Age: {patient.get('age', 'Unknown')} | Gender: {patient.get('gender', '')} | DOB: {patient.get('date_of_birth', '')}
Blood Group: {patient.get('blood_group', '')}
Allergies: {', '.join(patient.get('allergies', []))}
Conditions: {', '.join(patient.get('conditions', []))}

=== FHIR BUNDLE DATA ===
{json.dumps(fhir, indent=2, default=str)}

=== SAFETY ALERTS (from deterministic rule engine) ===
"""
    for i, alert in enumerate(alerts, 1):
        alert_dict = alert.model_dump() if hasattr(alert, 'model_dump') else alert
        context += f"\n{i}. [{alert_dict['severity']}] {alert_dict['title']}: {alert_dict['description']}"

    if validation_errors:
        context += "\n\n=== PREVIOUS VALIDATION ERRORS (fix these) ===\n"
        for err in validation_errors:
            context += f"- {err}\n"
        context += "\nPlease regenerate the SOAP note addressing these specific issues."

    context += "\n\n=== GENERATE SOAP NOTE NOW ==="
    return context


def agent2_reason(state: dict) -> dict:
    """
    Agent 2: Clinical Reasoner
    - Receives FHIR context + safety alerts
    - Generates structured SOAP note via Gemini 2.5 Flash
    - Returns SOAPNote + confidence score
    """
    audit = AuditLogger()
    audit.start("agent2", "soap_generation")

    try:
        if not GEMINI_API_KEY or GEMINI_API_KEY == "your_gemini_api_key_here":
            # Use deterministic mock if no API key
            result = _generate_mock_soap(state)
            audit.end("agent2", "soap_generation", "Mock SOAP generated (no API key)", data={"mock": True})
        else:
            result = _generate_gemini_soap(state)
            audit.end("agent2", "soap_generation", "Gemini SOAP generated", data={"model": "gemini-2.5-flash"})

    except Exception as e:
        audit.end("agent2", "soap_generation", f"Error: {str(e)}")
        # Fall back to mock
        result = _generate_mock_soap(state)
        audit.log("agent2", "fallback", f"Fell back to mock SOAP due to error: {str(e)}")

    return {
        **state,
        "soap_note": result["soap_note"],
        "icd10_suggestions": result["icd10_codes"],
        "confidence": result["confidence"],
        "audit_log": state.get("audit_log", []) + audit.get_entries()
    }


def _generate_gemini_soap(state: dict) -> dict:
    """Generate SOAP note using Gemini 2.5 Flash API."""
    import google.generativeai as genai

    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel("gemini-2.5-flash-preview-05-20")

    context_prompt = _build_context_prompt(state)

    response = model.generate_content(
        [SYSTEM_PROMPT, context_prompt],
        generation_config=genai.GenerationConfig(
            response_mime_type="application/json",
            temperature=0.3,
        )
    )

    # Parse response
    try:
        data = json.loads(response.text)
    except json.JSONDecodeError:
        # Try to extract JSON from response
        text = response.text
        start = text.find("{")
        end = text.rfind("}") + 1
        if start != -1 and end > start:
            data = json.loads(text[start:end])
        else:
            raise ValueError("Could not parse Gemini response as JSON")

    soap = SOAPNote(
        sections=SOAPSection(
            subjective=data.get("sections", {}).get("subjective", ""),
            objective=data.get("sections", {}).get("objective", ""),
            assessment=data.get("sections", {}).get("assessment", ""),
            plan=data.get("sections", {}).get("plan", "")
        ),
        icd10_codes=data.get("icd10_codes", []),
        summary=data.get("summary", ""),
        generated_at=datetime.utcnow()
    )

    confidence = ConfidenceScore(
        value=min(data.get("confidence_value", 75), 100),
        label="High" if data.get("confidence_value", 75) >= 80 else "Medium" if data.get("confidence_value", 75) >= 60 else "Low",
        matched_data_points=data.get("matched_data_points", 0),
        explanation=data.get("confidence_explanation", "")
    )

    return {"soap_note": soap, "icd10_codes": soap.icd10_codes, "confidence": confidence}


def _generate_mock_soap(state: dict) -> dict:
    """Generate a deterministic mock SOAP note from the data (no API key needed)."""
    patient = state.get("patient_data", {})
    visits = state.get("visits_data", [])
    labs = state.get("labs_data", [])
    meds = state.get("meds_data", [])
    alerts = state.get("safety_alerts", [])

    name = f"{patient.get('first_name', 'Unknown')} {patient.get('last_name', '')}"
    age = patient.get("age", "Unknown")
    conditions = ", ".join(patient.get("conditions", []))
    allergies = ", ".join(patient.get("allergies", []))

    active_meds = [m for m in meds if m.get("status") == "active"]
    active_med_list = "; ".join([f"{m['name']} {m['dose']}" for m in active_meds])

    latest_visit = visits[0] if visits else {}
    visit_notes = latest_visit.get("notes", "No recent visit notes.")
    vitals = latest_visit.get("vitals", {})

    # Lab summary
    lab_summary = []
    for lab in labs[:5]:
        lab_summary.append(f"{lab['test_name']}: {lab['value']} {lab['unit']} ({lab['status']})")

    # Alert summary
    red_alerts = [a for a in alerts if (a.severity if hasattr(a, 'severity') else a.get('severity')) == "RED"]
    amber_alerts = [a for a in alerts if (a.severity if hasattr(a, 'severity') else a.get('severity')) == "AMBER"]

    # ICD-10 mapping
    icd10_map = {
        "type 2 diabetes": "E11.65",
        "hypertension": "I10",
        "hyperlipidemia": "E78.5",
        "chronic kidney disease": "N18.3",
        "osteoarthritis": "M19.90",
        "anxiety": "F41.1",
        "depression": "F33.1",
        "asthma": "J45.40",
        "gerd": "K21.0",
        "migraine": "G43.909",
        "dementia": "G30.1",
        "alzheimer": "G30.1",
        "osteoporosis": "M81.0",
        "insomnia": "G47.00",
        "prostatic hyperplasia": "N40.0",
    }
    icd10_codes = []
    for condition in patient.get("conditions", []):
        for key, code in icd10_map.items():
            if key in condition.lower():
                icd10_codes.append(code)

    soap = SOAPNote(
        sections=SOAPSection(
            subjective=f"""{name}, {age}-year-old {patient.get('gender', '')}, presents for {latest_visit.get('reason', 'follow-up')}. Known history of {conditions}. Documented allergies: {allergies}. {visit_notes}""",

            objective=f"""Vitals: BP {vitals.get('bp', 'N/A')}, HR {vitals.get('pulse', 'N/A')}, Temp {vitals.get('temp', 'N/A')}°F, Weight {vitals.get('weight_kg', 'N/A')}kg, SpO2 {vitals.get('spo2', 'N/A')}%.
Recent Labs: {'; '.join(lab_summary) if lab_summary else 'No recent labs'}.
Active Medications: {active_med_list or 'None documented'}.""",

            assessment=f"""1. {conditions} — {'Improving' if len(visits) > 2 else 'Under evaluation'} on current regimen.
2. {len(red_alerts)} critical safety alert(s) identified by deterministic rule engine.
3. {len(amber_alerts)} cautionary alert(s) requiring clinical review.
ICD-10 References: {', '.join(icd10_codes)}""",

            plan=f"""1. Continue current medications: {active_med_list}.
2. Address {len(red_alerts)} RED alert(s) — review flagged medications.
3. Order follow-up labs as indicated.
4. Schedule next follow-up in 3 months.
5. Patient education on medication adherence and lifestyle modifications."""
        ),
        icd10_codes=icd10_codes,
        summary=f"Follow-up for {name} ({age}yo) with {conditions}. {len(red_alerts)} critical alerts flagged.",
        generated_at=datetime.utcnow()
    )

    matched_points = len(visits) + len(labs) + len(meds)
    confidence = ConfidenceScore(
        value=min(70 + matched_points * 2, 95),
        label="High" if matched_points >= 10 else "Medium",
        matched_data_points=matched_points,
        explanation=f"Based on {matched_points} data points from {len(visits)} visits, {len(labs)} lab results, and {len(meds)} medications."
    )

    return {"soap_note": soap, "icd10_codes": icd10_codes, "confidence": confidence}
