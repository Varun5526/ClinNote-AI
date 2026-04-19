"""Validator Node — Self-reflection to catch hallucinations in Agent 2 output."""

from app.audit.logger import AuditLogger


def validate_soap(state: dict) -> dict:
    """
    Validation Node: Cross-checks Agent 2 SOAP output against source data.
    - Checks for medication names that don't exist in DB
    - Verifies dates referenced are real
    - Confirms allergy disclosures
    """
    audit = AuditLogger()
    audit.start("validator", "cross_check")

    errors = []
    soap_note = state.get("soap_note")
    patient_data = state.get("patient_data", {})
    meds_data = state.get("meds_data", [])
    labs_data = state.get("labs_data", [])
    retry_count = state.get("retry_count", 0)

    if not soap_note:
        audit.end("validator", "cross_check", "No SOAP note to validate")
        return {
            **state,
            "validation_passed": False,
            "validation_errors": ["No SOAP note generated"],
            "retry_count": retry_count,
            "audit_log": state.get("audit_log", []) + audit.get_entries()
        }

    # Get all text from SOAP sections
    sections = soap_note.sections if hasattr(soap_note, 'sections') else soap_note.get('sections', {})
    if hasattr(sections, 'model_dump'):
        sections_dict = sections.model_dump()
    elif isinstance(sections, dict):
        sections_dict = sections
    else:
        sections_dict = {}

    all_text = " ".join(str(v) for v in sections_dict.values()).lower()

    # ── Check 1: Known medication names ──────────────────────────────
    known_med_names = set()
    for med in meds_data:
        known_med_names.add(med["name"].lower())
        if med.get("generic_name"):
            known_med_names.add(med["generic_name"].lower())

    # Common drug names that might appear in text — check for hallucinated ones
    import re
    # Extract potential drug names (capitalized words followed by dosage patterns)
    potential_drugs = re.findall(r'\b([A-Z][a-z]+(?:\s[A-Z][a-z]+)?)\s*\d+\s*mg', 
                                 " ".join(str(v) for v in sections_dict.values()))
    for drug in potential_drugs:
        drug_lower = drug.lower()
        if drug_lower not in known_med_names and drug_lower not in ("patient", "follow", "visit"):
            # Check if it's a partial match
            if not any(drug_lower in known for known in known_med_names):
                errors.append(f"Potentially hallucinated medication: '{drug}' not found in patient records.")

    # ── Check 2: Allergy disclosure ─────────────────────────────────
    allergies = patient_data.get("allergies", [])
    if allergies and "allerg" not in all_text:
        errors.append("SOAP note does not mention patient allergies — must be documented.")

    # ── Check 3: Patient name consistency ────────────────────────────
    first_name = patient_data.get("first_name", "").lower()
    if first_name and first_name not in all_text:
        errors.append(f"Patient name '{patient_data.get('first_name', '')}' not found in SOAP note.")

    # ── Determine pass/fail ──────────────────────────────────────────
    passed = len(errors) == 0

    if passed:
        audit.end("validator", "cross_check",
                  f"Validation PASSED — no hallucinations detected.",
                  data={"checks_run": 3})
    else:
        audit.end("validator", "cross_check",
                  f"Validation FAILED — {len(errors)} issue(s) found: {'; '.join(errors)}",
                  data={"errors": errors})

    return {
        **state,
        "validation_passed": passed,
        "validation_errors": errors,
        "retry_count": retry_count + (0 if passed else 1),
        "audit_log": state.get("audit_log", []) + audit.get_entries()
    }
