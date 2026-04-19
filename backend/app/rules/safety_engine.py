"""
Beers Criteria Safety Engine (Categories 1-3) + Allergy Conflict Checker.
Deterministic — NO LLM calls. Pure Python rule matching.
"""

from datetime import date
from app.schemas import Alert
from app.rules.ddi_checker import check_drug_interactions
from app.rules.renal_dosing import check_renal_dosing


# ══════════════════════════════════════════════════════════════════════
# BEERS CRITERIA - Category 1: Meds to avoid in MOST older adults (≥65)
# ══════════════════════════════════════════════════════════════════════
BEERS_CAT1_AVOID = {
    "Benzodiazepine": {
        "drugs": ["diazepam", "lorazepam", "alprazolam", "clonazepam", "temazepam", "triazolam", "chlordiazepoxide"],
        "reason": "Increased risk of cognitive impairment, delirium, falls, fractures, and motor vehicle accidents in older adults.",
        "recommendation": "Taper and discontinue. Consider short-acting alternatives or non-pharmacological sleep interventions."
    },
    "Antihistamine (1st gen)": {
        "drugs": ["diphenhydramine", "chlorpheniramine", "hydroxyzine", "promethazine", "doxylamine", "brompheniramine"],
        "reason": "Strong anticholinergic effects: confusion, dry mouth, constipation, urinary retention. Highly sedating.",
        "recommendation": "Use 2nd-generation antihistamines (cetirizine, loratadine) instead."
    },
    "Barbiturate": {
        "drugs": ["phenobarbital", "butalbital", "secobarbital"],
        "reason": "High rate of physical dependence, tolerance, and overdose risk at low dosages.",
        "recommendation": "Discontinue and transition to safer alternatives."
    },
    "Meperidine": {
        "drugs": ["meperidine", "demerol"],
        "reason": "Neurotoxic metabolite (normeperidine) accumulates in older adults, causing seizures.",
        "recommendation": "Use other opioid analgesics if needed (with caution)."
    },
    "Non-COX-selective NSAID": {
        "drugs": ["indomethacin", "ketorolac", "piroxicam"],
        "reason": "Increased risk of GI bleeding, peptic ulcer disease, and acute kidney injury.",
        "recommendation": "Use acetaminophen or topical NSAIDs. If NSAID needed, use lowest dose for shortest duration with PPI."
    },
    "Skeletal Muscle Relaxant": {
        "drugs": ["cyclobenzaprine", "methocarbamol", "carisoprodol", "metaxalone", "orphenadrine"],
        "reason": "Poorly tolerated by older adults due to anticholinergic effects, sedation, and fracture risk.",
        "recommendation": "Non-pharmacological approaches preferred."
    },
    "Antipsychotic (for sleep)": {
        "drugs": ["quetiapine", "olanzapine"],
        "reason": "When used for insomnia (not psychosis): increased risk of stroke, cognitive decline.",
        "recommendation": "Use only for approved psychiatric indications."
    },
    "Sulfonylurea (long-acting)": {
        "drugs": ["glyburide", "glibenclamide", "chlorpropamide"],
        "reason": "Higher risk of severe prolonged hypoglycemia in older adults.",
        "recommendation": "Use shorter-acting agents: glipizide, glimepiride at lower doses."
    },
    "Nitrofurantoin": {
        "drugs": ["nitrofurantoin"],
        "reason": "Potential for pulmonary toxicity. Ineffective if CrCl < 30.",
        "recommendation": "Use alternative antibiotics for UTI if CrCl < 30."
    },
    "Alpha-blocker (for HTN)": {
        "drugs": ["doxazosin", "prazosin", "terazosin"],
        "reason": "High risk of orthostatic hypotension in older adults. NOT recommended as first-line for hypertension.",
        "recommendation": "Use for BPH only with fall risk counseling. Prefer other antihypertensives."
    },
    "Proton Pump Inhibitor (long-term)": {
        "drugs": ["omeprazole", "pantoprazole", "esomeprazole", "lansoprazole", "rabeprazole"],
        "reason": "Long-term use (>8 weeks) without clear indication: risk of C. diff, bone fractures, hypomagnesemia.",
        "recommendation": "Review indication. Taper to lowest effective dose or H2 blocker."
    },
}

# ══════════════════════════════════════════════════════════════════════
# BEERS CRITERIA - Category 2: Meds to avoid with specific conditions
# ══════════════════════════════════════════════════════════════════════
BEERS_CAT2_CONDITION = {
    "dementia": {
        "avoid_classes": ["Antihistamine (1st gen)", "Benzodiazepine", "Antipsychotic (for sleep)"],
        "avoid_drugs": ["diphenhydramine", "hydroxyzine", "diazepam", "lorazepam", "quetiapine"],
        "reason": "Anticholinergic and sedative effects worsen cognitive function in dementia patients.",
    },
    "falls": {
        "avoid_classes": ["Benzodiazepine", "Alpha-blocker (for HTN)", "Skeletal Muscle Relaxant"],
        "avoid_drugs": ["diazepam", "lorazepam", "doxazosin", "tamsulosin", "cyclobenzaprine"],
        "reason": "Sedation and orthostatic hypotension increase fall risk.",
    },
    "asthma": {
        "avoid_classes": [],
        "avoid_drugs": ["propranolol", "atenolol", "metoprolol", "nadolol", "timolol", "carvedilol"],
        "reason": "Non-selective beta-blockers can trigger bronchospasm in asthma patients.",
    },
    "heart failure": {
        "avoid_classes": ["Non-COX-selective NSAID"],
        "avoid_drugs": ["ibuprofen", "naproxen", "diclofenac", "celecoxib", "verapamil", "diltiazem"],
        "reason": "NSAIDs promote fluid retention. Non-dihydropyridine CCBs have negative inotropic effects.",
    },
    "chronic kidney disease": {
        "avoid_classes": ["Non-COX-selective NSAID"],
        "avoid_drugs": ["ibuprofen", "naproxen", "indomethacin"],
        "reason": "NSAIDs impair renal blood flow and accelerate kidney disease progression.",
    },
}

# ══════════════════════════════════════════════════════════════════════
# BEERS CRITERIA - Category 3: Meds to use with CAUTION
# ══════════════════════════════════════════════════════════════════════
BEERS_CAT3_CAUTION = {
    "SSRI": {
        "drugs": ["sertraline", "fluoxetine", "paroxetine", "citalopram", "escitalopram"],
        "reason": "May exacerbate or cause SIADH/hyponatremia, especially in older adults.",
        "recommendation": "Monitor sodium levels within 1 month of starting."
    },
    "Diuretic": {
        "drugs": ["furosemide", "hydrochlorothiazide", "spironolactone", "bumetanide"],
        "reason": "May exacerbate or cause hyponatremia. Monitor sodium levels.",
        "recommendation": "Check electrolytes regularly."
    },
    "Anticoagulant": {
        "drugs": ["warfarin", "dabigatran", "rivaroxaban", "apixaban"],
        "reason": "Increased bleeding risk in older adults, especially with fall risk.",
        "recommendation": "Careful risk-benefit assessment. Prefer DOACs over warfarin when possible."
    },
}


def _normalize(name: str) -> str:
    """Normalize a drug name for matching."""
    return name.lower().strip().split(" ")[0]  # Take first word


def _calculate_age(dob: date) -> int:
    today = date.today()
    return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))


def run_safety_checks(
    patient: dict,
    medications: list[dict],
    labs: list[dict],
    conditions: list[str] | None = None,
) -> list[Alert]:
    """
    Run ALL deterministic safety checks:
    1. Beers Criteria (Cat 1-3)
    2. Allergy conflicts
    3. Drug-Drug Interactions (Cat 4)
    4. Renal dosing (Cat 5)
    5. Lab threshold alerts
    """
    alerts: list[Alert] = []
    patient_age = _calculate_age(patient["date_of_birth"])
    patient_allergies = [a.lower() for a in patient.get("allergies", [])]
    patient_conditions = [c.lower() for c in (conditions or patient.get("conditions", []))]
    active_meds = [m for m in medications if m.get("status") == "active"]

    # ── 1. BEERS CRITERIA — Category 1 (age ≥ 65) ───────────────────
    if patient_age >= 65:
        for med in active_meds:
            drug_name = _normalize(med["name"])
            drug_generic = _normalize(med.get("generic_name", ""))
            drug_class = med.get("drug_class", "")

            for cls_name, criteria in BEERS_CAT1_AVOID.items():
                if drug_name in criteria["drugs"] or drug_generic in criteria["drugs"]:
                    alerts.append(Alert(
                        severity="RED",
                        category="beers",
                        title=f"Beers Criteria: {med['name']} ({cls_name})",
                        description=f"Patient is {patient_age}yo. {criteria['reason']}",
                        source_table="medications",
                        source_row_id=med["id"],
                        recommendation=criteria["recommendation"]
                    ))
                elif drug_class == cls_name:
                    alerts.append(Alert(
                        severity="RED",
                        category="beers",
                        title=f"Beers Criteria: {med['name']} ({cls_name})",
                        description=f"Patient is {patient_age}yo. Drug class {cls_name} flagged. {criteria['reason']}",
                        source_table="medications",
                        source_row_id=med["id"],
                        recommendation=criteria["recommendation"]
                    ))

    # ── 2. BEERS CRITERIA — Category 2 (condition-specific) ─────────
    for condition_key, rule in BEERS_CAT2_CONDITION.items():
        condition_match = any(condition_key in c for c in patient_conditions)
        if not condition_match:
            continue

        for med in active_meds:
            drug_name = _normalize(med["name"])
            drug_generic = _normalize(med.get("generic_name", ""))
            drug_class = med.get("drug_class", "")

            if (drug_name in rule["avoid_drugs"] or drug_generic in rule["avoid_drugs"]
                    or drug_class in rule["avoid_classes"]):
                alerts.append(Alert(
                    severity="RED",
                    category="beers",
                    title=f"Contraindicated: {med['name']} with {condition_key.title()}",
                    description=f"{rule['reason']}",
                    source_table="medications",
                    source_row_id=med["id"],
                    recommendation=f"Review and consider safer alternatives for {condition_key}."
                ))

    # ── 3. BEERS CRITERIA — Category 3 (use with caution) ───────────
    if patient_age >= 65:
        for med in active_meds:
            drug_name = _normalize(med["name"])
            drug_generic = _normalize(med.get("generic_name", ""))

            for cls_name, criteria in BEERS_CAT3_CAUTION.items():
                if drug_name in criteria["drugs"] or drug_generic in criteria["drugs"]:
                    alerts.append(Alert(
                        severity="AMBER",
                        category="beers",
                        title=f"Use with Caution: {med['name']} ({cls_name})",
                        description=f"Patient is {patient_age}yo. {criteria['reason']}",
                        source_table="medications",
                        source_row_id=med["id"],
                        recommendation=criteria["recommendation"]
                    ))

    # ── 4. ALLERGY CONFLICTS ─────────────────────────────────────────
    for med in active_meds:
        drug_name = _normalize(med["name"])
        drug_generic = _normalize(med.get("generic_name", ""))
        drug_class = (med.get("drug_class") or "").lower()

        for allergy in patient_allergies:
            allergy_norm = allergy.lower().strip()
            if allergy_norm in drug_name or allergy_norm in drug_generic or allergy_norm in drug_class:
                alerts.append(Alert(
                    severity="RED",
                    category="allergy",
                    title=f"⚠ ALLERGY CONFLICT: {med['name']} ↔ {allergy.title()}",
                    description=f"Patient has documented allergy to {allergy}. Active medication {med['name']} may trigger allergic reaction.",
                    source_table="medications",
                    source_row_id=med["id"],
                    recommendation=f"Immediately review. Consider discontinuation or allergy testing."
                ))

    # ── 5. DRUG-DRUG INTERACTIONS (Category 4) ──────────────────────
    ddi_alerts = check_drug_interactions(active_meds)
    alerts.extend(ddi_alerts)

    # ── 6. RENAL DOSING (Category 5) ─────────────────────────────────
    renal_alerts = check_renal_dosing(active_meds, labs)
    alerts.extend(renal_alerts)

    # ── 7. LAB THRESHOLD ALERTS ──────────────────────────────────────
    if labs:
        # Check HbA1c
        hba1c_labs = sorted(
            [l for l in labs if l["test_name"] == "HbA1c"],
            key=lambda x: x["test_date"], reverse=True
        )
        if hba1c_labs:
            latest = hba1c_labs[0]
            if latest["value"] >= 9.0:
                alerts.append(Alert(
                    severity="RED", category="lab",
                    title=f"Critical HbA1c: {latest['value']}%",
                    description=f"HbA1c of {latest['value']}% indicates very poor glycemic control.",
                    source_table="labs", source_row_id=latest["id"],
                    recommendation="Intensify diabetes management. Consider endocrinology referral."
                ))
            elif latest["value"] >= 7.5:
                alerts.append(Alert(
                    severity="AMBER", category="lab",
                    title=f"Elevated HbA1c: {latest['value']}%",
                    description=f"HbA1c of {latest['value']}% is above target (< 7.0%).",
                    source_table="labs", source_row_id=latest["id"],
                    recommendation="Review diabetes treatment plan. Consider medication adjustment."
                ))

            # Check recency
            days_since = (date.today() - latest["test_date"]).days
            if days_since > 180:
                alerts.append(Alert(
                    severity="AMBER", category="lab",
                    title=f"Overdue HbA1c: Last tested {days_since} days ago",
                    description=f"Last HbA1c was {days_since} days ago ({latest['test_date']}). Recommended every 3-6 months.",
                    source_table="labs", source_row_id=latest["id"],
                    recommendation="Order HbA1c test at next visit."
                ))

        # Check eGFR alerts
        egfr_labs = sorted(
            [l for l in labs if l["test_name"] == "eGFR"],
            key=lambda x: x["test_date"], reverse=True
        )
        if egfr_labs:
            latest_egfr = egfr_labs[0]
            if latest_egfr["value"] < 30:
                alerts.append(Alert(
                    severity="RED", category="lab",
                    title=f"Severe CKD: eGFR {latest_egfr['value']}",
                    description=f"eGFR of {latest_egfr['value']} indicates Stage 4 CKD. Multiple medications need dose adjustment.",
                    source_table="labs", source_row_id=latest_egfr["id"],
                    recommendation="Nephrology referral. Review all renally-cleared medications."
                ))
            elif latest_egfr["value"] < 60:
                alerts.append(Alert(
                    severity="AMBER", category="lab",
                    title=f"Reduced Kidney Function: eGFR {latest_egfr['value']}",
                    description=f"eGFR of {latest_egfr['value']} indicates Stage 3 CKD.",
                    source_table="labs", source_row_id=latest_egfr["id"],
                    recommendation="Monitor renal function. Adjust renally-cleared medications."
                ))

    # ── Deduplicate ──────────────────────────────────────────────────
    seen = set()
    unique_alerts = []
    for alert in alerts:
        key = (alert.title, alert.source_row_id)
        if key not in seen:
            seen.add(key)
            unique_alerts.append(alert)

    # Sort: RED first, then AMBER, then GREEN
    severity_order = {"RED": 0, "AMBER": 1, "GREEN": 2}
    unique_alerts.sort(key=lambda a: severity_order.get(a.severity, 3))

    return unique_alerts
