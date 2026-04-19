"""
Drug-Drug Interaction Checker (Beers Criteria Category 4).
Deterministic rule engine for clinically significant medication interactions.
"""

from app.schemas import Alert


# ══════════════════════════════════════════════════════════════════════
# DDI Database — Clinically significant interaction pairs
# Format: (class_or_drug_A, class_or_drug_B) → interaction info
# ══════════════════════════════════════════════════════════════════════
DDI_RULES = [
    {
        "pair": (["sertraline", "fluoxetine", "paroxetine", "citalopram", "escitalopram", "fluvoxamine"],
                 ["selegiline", "phenelzine", "tranylcypromine", "isocarboxazid", "moclobemide"]),
        "classes": ("SSRI", "MAOI"),
        "severity": "RED",
        "mechanism": "Serotonin Syndrome Risk",
        "description": "Concurrent SSRI + MAOI can cause life-threatening serotonin syndrome: hyperthermia, rigidity, myoclonus, autonomic instability.",
        "recommendation": "NEVER combine. Minimum 14-day washout between MAOI and SSRI (5 weeks for fluoxetine)."
    },
    {
        "pair": (["warfarin", "dabigatran", "rivaroxaban", "apixaban", "edoxaban"],
                 ["ibuprofen", "naproxen", "diclofenac", "indomethacin", "ketorolac", "aspirin"]),
        "classes": ("Anticoagulant", "NSAID"),
        "severity": "RED",
        "mechanism": "Increased Bleeding Risk",
        "description": "NSAIDs inhibit platelet function and damage GI mucosa. Combined with anticoagulants, this dramatically increases bleeding risk.",
        "recommendation": "Avoid combination. If pain relief needed, use acetaminophen."
    },
    {
        "pair": (["lisinopril", "enalapril", "ramipril", "captopril", "benazepril",
                  "losartan", "valsartan", "irbesartan", "candesartan", "telmisartan"],
                 ["spironolactone", "eplerenone", "amiloride", "triamterene"]),
        "classes": ("ACE Inhibitor/ARB", "K+-Sparing Diuretic"),
        "severity": "RED",
        "mechanism": "Hyperkalemia Risk",
        "description": "Both drug classes reduce potassium excretion. Combined use significantly increases risk of life-threatening hyperkalemia.",
        "recommendation": "Monitor potassium closely (within 1 week). Consider alternative diuretic."
    },
    {
        "pair": (["methotrexate"],
                 ["ibuprofen", "naproxen", "diclofenac", "indomethacin"]),
        "classes": ("Methotrexate", "NSAID"),
        "severity": "RED",
        "mechanism": "Methotrexate Toxicity",
        "description": "NSAIDs reduce renal clearance of methotrexate, leading to toxic accumulation: bone marrow suppression, hepatotoxicity.",
        "recommendation": "Avoid combination. Use acetaminophen for pain."
    },
    {
        "pair": (["digoxin"],
                 ["amiodarone", "verapamil", "quinidine", "dronedarone"]),
        "classes": ("Digoxin", "Antiarrhythmic"),
        "severity": "RED",
        "mechanism": "Digoxin Toxicity",
        "description": "These drugs increase digoxin serum levels by inhibiting P-glycoprotein transport, risking fatal arrhythmias.",
        "recommendation": "Reduce digoxin dose by 50% and monitor levels closely."
    },
    {
        "pair": (["clopidogrel"],
                 ["omeprazole", "esomeprazole"]),
        "classes": ("Clopidogrel", "PPI"),
        "severity": "AMBER",
        "mechanism": "Reduced Antiplatelet Efficacy",
        "description": "Omeprazole/esomeprazole inhibit CYP2C19, reducing conversion of clopidogrel to its active metabolite.",
        "recommendation": "Use pantoprazole or H2 blocker instead."
    },
    {
        "pair": (["simvastatin", "lovastatin", "atorvastatin"],
                 ["clarithromycin", "erythromycin", "itraconazole", "ketoconazole"]),
        "classes": ("Statin", "CYP3A4 Inhibitor"),
        "severity": "AMBER",
        "mechanism": "Rhabdomyolysis Risk",
        "description": "CYP3A4 inhibitors increase statin levels, raising the risk of myopathy and rhabdomyolysis.",
        "recommendation": "Hold statin during antibiotic course, or switch to pravastatin/rosuvastatin."
    },
    {
        "pair": (["lithium"],
                 ["ibuprofen", "naproxen", "diclofenac", "lisinopril", "enalapril", "losartan",
                  "hydrochlorothiazide", "furosemide"]),
        "classes": ("Lithium", "NSAID/ACEi/Diuretic"),
        "severity": "RED",
        "mechanism": "Lithium Toxicity",
        "description": "NSAIDs, ACE inhibitors, and diuretics reduce lithium clearance, causing toxic accumulation.",
        "recommendation": "Avoid combination or monitor lithium levels very closely."
    },
    {
        "pair": (["sildenafil", "tadalafil", "vardenafil"],
                 ["isosorbide", "nitroglycerin", "nitroprusside"]),
        "classes": ("PDE5 Inhibitor", "Nitrate"),
        "severity": "RED",
        "mechanism": "Severe Hypotension",
        "description": "Combined vasodilation can cause life-threatening hypotension and cardiovascular collapse.",
        "recommendation": "ABSOLUTE contraindication. Never combine."
    },
    {
        "pair": (["theophylline"],
                 ["ciprofloxacin", "fluvoxamine", "cimetidine"]),
        "classes": ("Theophylline", "CYP1A2 Inhibitor"),
        "severity": "AMBER",
        "mechanism": "Theophylline Toxicity",
        "description": "CYP1A2 inhibitors increase theophylline levels, risking seizures and arrhythmias.",
        "recommendation": "Monitor theophylline levels. Reduce dose by 50% if combination required."
    },
]


def _normalize(name: str) -> str:
    return name.lower().strip().split(" ")[0]


def check_drug_interactions(active_meds: list[dict]) -> list[Alert]:
    """Check all active medication pairs for known DDI alerts."""
    alerts = []

    # Build lookup of normalized drug names
    med_names = []
    for med in active_meds:
        names = {_normalize(med["name"])}
        if med.get("generic_name"):
            names.add(_normalize(med["generic_name"]))
        med_names.append((med, names))

    # Check each DDI rule
    for rule in DDI_RULES:
        group_a_drugs = {d.lower() for d in rule["pair"][0]}
        group_b_drugs = {d.lower() for d in rule["pair"][1]}

        matched_a = None
        matched_b = None

        for med, names in med_names:
            if names & group_a_drugs:
                matched_a = med
            if names & group_b_drugs:
                matched_b = med

        if matched_a and matched_b and matched_a["id"] != matched_b["id"]:
            alerts.append(Alert(
                severity=rule["severity"],
                category="ddi",
                title=f"Drug Interaction: {matched_a['name']} ↔ {matched_b['name']}",
                description=f"[{rule['mechanism']}] {rule['description']}",
                source_table="medications",
                source_row_id=f"{matched_a['id']},{matched_b['id']}",
                recommendation=rule["recommendation"]
            ))

    return alerts
