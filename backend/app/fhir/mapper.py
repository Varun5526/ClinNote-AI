"""FHIR R4 Bundle Mapper — converts DB rows to FHIR-compatible JSON."""

from datetime import date, datetime


def _date_str(d) -> str:
    if isinstance(d, (date, datetime)):
        return d.isoformat()
    return str(d) if d else ""


def build_fhir_bundle(patient: dict, visits: list, labs: list, medications: list) -> dict:
    """
    Build a FHIR R4 Bundle from structured patient data.
    This is a simplified mapping for LLM context injection.
    """
    entries = []

    # ── Patient Resource ─────────────────────────────────────────────
    patient_resource = {
        "resourceType": "Patient",
        "id": patient["id"],
        "name": [{"family": patient["last_name"], "given": [patient["first_name"]]}],
        "gender": patient["gender"].lower(),
        "birthDate": _date_str(patient["date_of_birth"]),
        "extension": [
            {"url": "bloodGroup", "valueString": patient.get("blood_group", "")},
            {"url": "conditions", "valueString": ", ".join(patient.get("conditions", []))},
        ]
    }
    entries.append({"resource": patient_resource})

    # ── AllergyIntolerance Resources ─────────────────────────────────
    for i, allergy in enumerate(patient.get("allergies", [])):
        allergy_resource = {
            "resourceType": "AllergyIntolerance",
            "id": f"allergy-{patient['id']}-{i}",
            "patient": {"reference": f"Patient/{patient['id']}"},
            "code": {"text": allergy},
            "clinicalStatus": {"coding": [{"code": "active"}]},
            "type": "allergy",
            "criticality": "high"
        }
        entries.append({"resource": allergy_resource})

    # ── Encounter Resources (Visits) ─────────────────────────────────
    for visit in visits:
        encounter = {
            "resourceType": "Encounter",
            "id": f"visit-{visit['id']}",
            "subject": {"reference": f"Patient/{patient['id']}"},
            "period": {"start": _date_str(visit["visit_date"])},
            "type": [{"text": visit.get("visit_type", "Follow-up")}],
            "reasonCode": [{"text": visit["reason"]}],
            "extension": [
                {"url": "notes", "valueString": visit.get("notes", "")},
                {"url": "vitals", "valueString": str(visit.get("vitals", {}))},
                {"url": "provider", "valueString": visit.get("provider", "")},
            ]
        }
        entries.append({"resource": encounter})

    # ── Observation Resources (Labs) ─────────────────────────────────
    for lab in labs:
        observation = {
            "resourceType": "Observation",
            "id": f"lab-{lab['id']}",
            "subject": {"reference": f"Patient/{patient['id']}"},
            "code": {"text": lab["test_name"]},
            "valueQuantity": {
                "value": lab["value"],
                "unit": lab["unit"]
            },
            "effectiveDateTime": _date_str(lab["test_date"]),
            "interpretation": [{"text": lab.get("status", "normal")}],
            "referenceRange": [{
                "low": {"value": lab.get("reference_low")},
                "high": {"value": lab.get("reference_high")}
            }]
        }
        entries.append({"resource": observation})

    # ── MedicationStatement Resources ────────────────────────────────
    for med in medications:
        med_statement = {
            "resourceType": "MedicationStatement",
            "id": f"med-{med['id']}",
            "subject": {"reference": f"Patient/{patient['id']}"},
            "medicationCodeableConcept": {
                "text": med["name"],
                "coding": [{"display": med.get("generic_name", med["name"])}]
            },
            "dosage": [{
                "text": f"{med['dose']} {med.get('frequency', '')}",
                "route": {"text": med.get("route", "Oral")}
            }],
            "status": "active" if med["status"] == "active" else "stopped",
            "effectivePeriod": {
                "start": _date_str(med["start_date"]),
                "end": _date_str(med.get("end_date"))
            },
            "extension": [
                {"url": "drugClass", "valueString": med.get("drug_class", "")},
                {"url": "reason", "valueString": med.get("reason", "")},
                {"url": "beersFlag", "valueBoolean": med.get("flagged_beers", False)},
            ]
        }
        entries.append({"resource": med_statement})

    # ── Bundle ───────────────────────────────────────────────────────
    bundle = {
        "resourceType": "Bundle",
        "type": "collection",
        "total": len(entries),
        "timestamp": datetime.utcnow().isoformat(),
        "entry": entries
    }

    return bundle
