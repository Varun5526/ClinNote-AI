"""
Renal Dosing Alert Engine (Beers Criteria Category 5).
Flags medications that need dose adjustment or avoidance based on eGFR.
"""

from app.schemas import Alert


# ══════════════════════════════════════════════════════════════════════
# Renal Dosing Rules
# Format: drug_name → list of thresholds
# ══════════════════════════════════════════════════════════════════════
RENAL_RULES = {
    "metformin": [
        {"egfr_below": 30, "severity": "RED",
         "action": "CONTRAINDICATED — Discontinue immediately",
         "reason": "Risk of lactic acidosis when eGFR < 30 mL/min."},
        {"egfr_below": 45, "severity": "AMBER",
         "action": "REDUCE DOSE — Max 1000mg/day",
         "reason": "Reduced renal clearance at eGFR 30-45. Dose should not exceed 1000mg/day."},
    ],
    "gabapentin": [
        {"egfr_below": 30, "severity": "RED",
         "action": "REDUCE DOSE — Max 300mg/day",
         "reason": "Significant accumulation risk. Max single dose 300mg/day."},
        {"egfr_below": 60, "severity": "AMBER",
         "action": "REDUCE DOSE — Max 600mg/day",
         "reason": "Moderate accumulation. Reduce to max 600mg/day."},
    ],
    "dabigatran": [
        {"egfr_below": 30, "severity": "RED",
         "action": "CONTRAINDICATED — Avoid use",
         "reason": "80% renally cleared. Extreme bleeding risk at eGFR < 30."},
        {"egfr_below": 50, "severity": "AMBER",
         "action": "REDUCE DOSE — 110mg twice daily",
         "reason": "Reduce dose to 110mg twice daily. Monitor renal function every 3 months."},
    ],
    "rivaroxaban": [
        {"egfr_below": 15, "severity": "RED",
         "action": "AVOID — Insufficient data for safety",
         "reason": "No safety data available below eGFR 15."},
        {"egfr_below": 50, "severity": "AMBER",
         "action": "REDUCE DOSE — 15mg daily (instead of 20mg)",
         "reason": "Reduced clearance. Use 15mg daily dose."},
    ],
    "allopurinol": [
        {"egfr_below": 30, "severity": "AMBER",
         "action": "REDUCE DOSE — Max 100mg/day",
         "reason": "Reduced clearance. Start at 50mg/day, max 100mg/day."},
    ],
    "nitrofurantoin": [
        {"egfr_below": 30, "severity": "RED",
         "action": "CONTRAINDICATED — Ineffective and toxic",
         "reason": "Inadequate urinary concentration for efficacy. Risk of peripheral neuropathy."},
    ],
    "digoxin": [
        {"egfr_below": 30, "severity": "RED",
         "action": "REDUCE DOSE significantly — Target 0.5-0.8 ng/mL",
         "reason": "Renally cleared. Major toxicity risk: arrhythmias, visual disturbances."},
        {"egfr_below": 60, "severity": "AMBER",
         "action": "REDUCE DOSE — Use lower range, monitor levels",
         "reason": "Reduced clearance. Monitor serum levels closely."},
    ],
    "enoxaparin": [
        {"egfr_below": 30, "severity": "RED",
         "action": "REDUCE DOSE — 1mg/kg once daily (instead of twice)",
         "reason": "Significant accumulation. Use once daily dosing."},
    ],
    "spironolactone": [
        {"egfr_below": 30, "severity": "RED",
         "action": "AVOID — High hyperkalemia risk",
         "reason": "Severe hyperkalemia risk when combined with reduced renal function."},
    ],
    "ranitidine": [
        {"egfr_below": 50, "severity": "AMBER",
         "action": "REDUCE DOSE — 50% reduction",
         "reason": "Accumulates in renal impairment. Reduce frequency."},
    ],
    "atenolol": [
        {"egfr_below": 35, "severity": "AMBER",
         "action": "REDUCE DOSE — Max 50mg/day",
         "reason": "Renally cleared beta-blocker. Reduce to max 50mg/day."},
    ],
    "lithium": [
        {"egfr_below": 60, "severity": "RED",
         "action": "CLOSE MONITORING — Narrow therapeutic index",
         "reason": "Exclusively renally cleared. Toxic accumulation at reduced eGFR. Monitor levels weekly."},
    ],
}


def _normalize(name: str) -> str:
    return name.lower().strip().split(" ")[0]


def _get_latest_egfr(labs: list[dict]) -> float | None:
    """Get the most recent eGFR lab value."""
    egfr_labs = [l for l in labs if l["test_name"].lower() in ("egfr", "gfr")]
    if not egfr_labs:
        return None
    egfr_labs.sort(key=lambda x: x["test_date"], reverse=True)
    return egfr_labs[0]["value"]


def check_renal_dosing(active_meds: list[dict], labs: list[dict]) -> list[Alert]:
    """Check active medications against renal function for dosing alerts."""
    alerts = []

    egfr = _get_latest_egfr(labs)
    if egfr is None:
        return alerts  # No eGFR data available — can't assess

    for med in active_meds:
        drug_name = _normalize(med["name"])
        drug_generic = _normalize(med.get("generic_name", ""))

        for rule_drug, thresholds in RENAL_RULES.items():
            if rule_drug in (drug_name, drug_generic):
                # Check thresholds from most severe to least
                for threshold in thresholds:
                    if egfr < threshold["egfr_below"]:
                        alerts.append(Alert(
                            severity=threshold["severity"],
                            category="renal",
                            title=f"Renal Dosing: {med['name']} at eGFR {egfr:.0f}",
                            description=f"{threshold['action']}. {threshold['reason']}",
                            source_table="medications",
                            source_row_id=med["id"],
                            recommendation=threshold["action"]
                        ))
                        break  # Only report worst applicable threshold

    return alerts
