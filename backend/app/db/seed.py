"""Seed script — populates 5 demo patients with realistic clinical data."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from datetime import date, datetime
from app.db.models import Base, Patient, Visit, Lab, Medication
from app.db.session import sync_engine, SyncSessionLocal


def seed():
    """Create all tables and seed demo data."""
    Base.metadata.drop_all(sync_engine)
    Base.metadata.create_all(sync_engine)

    session = SyncSessionLocal()

    try:
        # ═══════════════════════════════════════════════════════════════
        # PATIENT 1: Ramesh Kumar (P123) — T2 Diabetes + HTN, Beers risk
        # ═══════════════════════════════════════════════════════════════
        p1 = Patient(
            id="P123", first_name="Ramesh", last_name="Kumar",
            date_of_birth=date(1957, 3, 15), gender="Male", blood_group="B+",
            phone="+91-9876543210", address="42 MG Road, Bengaluru 560001",
            allergies=["Penicillin", "Sulfonamides"],
            conditions=["Type 2 Diabetes Mellitus", "Essential Hypertension", "Hyperlipidemia"],
            emergency_contact="Sunita Kumar (Wife) — +91-9876543211"
        )
        session.add(p1)

        # Visits for P123
        p1_visits = [
            Visit(patient_id="P123", visit_date=date(2021, 6, 10), visit_type="Initial",
                  reason="New patient registration, diabetes management",
                  notes="Patient presents with uncontrolled blood sugar. Started on Metformin. Lifestyle counseling provided.",
                  vitals={"bp": "145/92", "pulse": 82, "temp": 98.4, "weight_kg": 78, "spo2": 97},
                  provider="Dr. Anand Sharma"),
            Visit(patient_id="P123", visit_date=date(2022, 1, 15), visit_type="Follow-up",
                  reason="Diabetes follow-up, HbA1c review",
                  notes="HbA1c improved from 8.2% to 7.9%. Continue current regimen. Added Amlodipine for BP.",
                  vitals={"bp": "138/88", "pulse": 78, "temp": 98.6, "weight_kg": 76, "spo2": 98},
                  provider="Dr. Anand Sharma"),
            Visit(patient_id="P123", visit_date=date(2022, 8, 20), visit_type="Follow-up",
                  reason="Routine check, anxiety symptoms reported",
                  notes="Patient reports sleep disturbance and anxiety. Prescribed Diazepam 5mg PRN. Cautioned about fall risk.",
                  vitals={"bp": "132/84", "pulse": 75, "temp": 98.5, "weight_kg": 75, "spo2": 98},
                  provider="Dr. Anand Sharma"),
            Visit(patient_id="P123", visit_date=date(2023, 4, 5), visit_type="Follow-up",
                  reason="Annual diabetes review",
                  notes="HbA1c 7.6%. Good improvement. Diazepam use flagged by pharmacist — Beers Criteria concern for age 66. Discussed tapering.",
                  vitals={"bp": "130/82", "pulse": 72, "temp": 98.6, "weight_kg": 74, "spo2": 98},
                  provider="Dr. Anand Sharma"),
            Visit(patient_id="P123", visit_date=date(2024, 2, 12), visit_type="Follow-up",
                  reason="Diabetes control, medication review",
                  notes="HbA1c 7.5%. Target nearly met. Diazepam discontinued. Patient stable on current medications.",
                  vitals={"bp": "128/80", "pulse": 70, "temp": 98.4, "weight_kg": 73, "spo2": 99},
                  provider="Dr. Anand Sharma"),
        ]
        session.add_all(p1_visits)

        # Labs for P123
        p1_labs = [
            Lab(patient_id="P123", test_name="HbA1c", value=8.2, unit="%",
                reference_low=4.0, reference_high=5.6, status="high", test_date=date(2021, 6, 10)),
            Lab(patient_id="P123", test_name="HbA1c", value=7.9, unit="%",
                reference_low=4.0, reference_high=5.6, status="high", test_date=date(2022, 1, 15)),
            Lab(patient_id="P123", test_name="HbA1c", value=7.6, unit="%",
                reference_low=4.0, reference_high=5.6, status="high", test_date=date(2023, 4, 5)),
            Lab(patient_id="P123", test_name="HbA1c", value=7.5, unit="%",
                reference_low=4.0, reference_high=5.6, status="high", test_date=date(2024, 2, 12)),
            Lab(patient_id="P123", test_name="eGFR", value=72.0, unit="mL/min/1.73m²",
                reference_low=60.0, reference_high=120.0, status="normal", test_date=date(2024, 2, 12)),
            Lab(patient_id="P123", test_name="Creatinine", value=1.1, unit="mg/dL",
                reference_low=0.7, reference_high=1.3, status="normal", test_date=date(2024, 2, 12)),
            Lab(patient_id="P123", test_name="Total Cholesterol", value=210.0, unit="mg/dL",
                reference_low=0, reference_high=200.0, status="high", test_date=date(2024, 2, 12)),
            Lab(patient_id="P123", test_name="Fasting Glucose", value=142.0, unit="mg/dL",
                reference_low=70.0, reference_high=100.0, status="high", test_date=date(2024, 2, 12)),
        ]
        session.add_all(p1_labs)

        # Medications for P123
        p1_meds = [
            Medication(patient_id="P123", name="Metformin", generic_name="Metformin HCl",
                       dose="500mg", frequency="Twice daily", route="Oral", status="active",
                       start_date=date(2021, 6, 10), reason="Type 2 Diabetes",
                       drug_class="Biguanide", flagged_beers=False),
            Medication(patient_id="P123", name="Amlodipine", generic_name="Amlodipine Besylate",
                       dose="5mg", frequency="Once daily", route="Oral", status="active",
                       start_date=date(2022, 1, 15), reason="Hypertension",
                       drug_class="Calcium Channel Blocker", flagged_beers=False),
            Medication(patient_id="P123", name="Atorvastatin", generic_name="Atorvastatin Calcium",
                       dose="20mg", frequency="Once daily at bedtime", route="Oral", status="active",
                       start_date=date(2022, 1, 15), reason="Hyperlipidemia",
                       drug_class="Statin", flagged_beers=False),
            Medication(patient_id="P123", name="Diazepam", generic_name="Diazepam",
                       dose="5mg", frequency="As needed (PRN)", route="Oral", status="discontinued",
                       start_date=date(2022, 8, 20), end_date=date(2024, 2, 12),
                       reason="Anxiety / Sleep disturbance",
                       drug_class="Benzodiazepine", flagged_beers=True),
        ]
        session.add_all(p1_meds)

        # ═══════════════════════════════════════════════════════════════
        # PATIENT 2: Lakshmi Devi (P124) — CKD Stage 3, Renal dosing risk
        # ═══════════════════════════════════════════════════════════════
        p2 = Patient(
            id="P124", first_name="Lakshmi", last_name="Devi",
            date_of_birth=date(1951, 11, 8), gender="Female", blood_group="O+",
            phone="+91-9123456789", address="15 Jayanagar, Bengaluru 560041",
            allergies=["Ibuprofen"],
            conditions=["Chronic Kidney Disease Stage 3", "Osteoarthritis", "Hypertension"],
            emergency_contact="Vikram Devi (Son) — +91-9123456790"
        )
        session.add(p2)

        p2_visits = [
            Visit(patient_id="P124", visit_date=date(2022, 3, 10), visit_type="Initial",
                  reason="CKD diagnosis, medication adjustment",
                  notes="eGFR 35. Metformin dose reduced. NSAID use strictly contraindicated. Started Losartan for renoprotection.",
                  vitals={"bp": "148/90", "pulse": 80, "temp": 98.4, "weight_kg": 65, "spo2": 96},
                  provider="Dr. Meena Reddy"),
            Visit(patient_id="P124", visit_date=date(2023, 9, 22), visit_type="Follow-up",
                  reason="CKD monitoring, joint pain management",
                  notes="eGFR stable at 33. Switched to Acetaminophen for arthritis. Renal diet counseling.",
                  vitals={"bp": "140/85", "pulse": 76, "temp": 98.5, "weight_kg": 64, "spo2": 97},
                  provider="Dr. Meena Reddy"),
            Visit(patient_id="P124", visit_date=date(2024, 5, 15), visit_type="Follow-up",
                  reason="Annual renal function check",
                  notes="eGFR 32. Stable. Continue current management. Referred to nephrology for transplant evaluation discussion.",
                  vitals={"bp": "136/82", "pulse": 74, "temp": 98.6, "weight_kg": 63, "spo2": 97},
                  provider="Dr. Meena Reddy"),
        ]
        session.add_all(p2_visits)

        p2_labs = [
            Lab(patient_id="P124", test_name="eGFR", value=35.0, unit="mL/min/1.73m²",
                reference_low=60.0, reference_high=120.0, status="low", test_date=date(2022, 3, 10)),
            Lab(patient_id="P124", test_name="eGFR", value=33.0, unit="mL/min/1.73m²",
                reference_low=60.0, reference_high=120.0, status="low", test_date=date(2023, 9, 22)),
            Lab(patient_id="P124", test_name="eGFR", value=32.0, unit="mL/min/1.73m²",
                reference_low=60.0, reference_high=120.0, status="low", test_date=date(2024, 5, 15)),
            Lab(patient_id="P124", test_name="Creatinine", value=1.8, unit="mg/dL",
                reference_low=0.6, reference_high=1.1, status="high", test_date=date(2024, 5, 15)),
            Lab(patient_id="P124", test_name="HbA1c", value=6.8, unit="%",
                reference_low=4.0, reference_high=5.6, status="high", test_date=date(2024, 5, 15)),
            Lab(patient_id="P124", test_name="Potassium", value=5.3, unit="mEq/L",
                reference_low=3.5, reference_high=5.0, status="high", test_date=date(2024, 5, 15)),
        ]
        session.add_all(p2_labs)

        p2_meds = [
            Medication(patient_id="P124", name="Metformin", generic_name="Metformin HCl",
                       dose="250mg", frequency="Once daily", route="Oral", status="active",
                       start_date=date(2022, 3, 10), reason="Type 2 Diabetes (dose reduced for CKD)",
                       drug_class="Biguanide", flagged_beers=False),
            Medication(patient_id="P124", name="Losartan", generic_name="Losartan Potassium",
                       dose="50mg", frequency="Once daily", route="Oral", status="active",
                       start_date=date(2022, 3, 10), reason="Hypertension + renoprotection",
                       drug_class="ARB", flagged_beers=False),
            Medication(patient_id="P124", name="Acetaminophen", generic_name="Paracetamol",
                       dose="500mg", frequency="As needed, max 2g/day", route="Oral", status="active",
                       start_date=date(2023, 9, 22), reason="Osteoarthritis pain",
                       drug_class="Analgesic", flagged_beers=False),
        ]
        session.add_all(p2_meds)

        # ═══════════════════════════════════════════════════════════════
        # PATIENT 3: Arjun Patel (P125) — Anxiety + Depression, DDI risk
        # ═══════════════════════════════════════════════════════════════
        p3 = Patient(
            id="P125", first_name="Arjun", last_name="Patel",
            date_of_birth=date(1983, 7, 22), gender="Male", blood_group="A+",
            phone="+91-9988776655", address="8 Koramangala, Bengaluru 560034",
            allergies=["Codeine"],
            conditions=["Generalized Anxiety Disorder", "Major Depressive Disorder"],
            emergency_contact="Sneha Patel (Sister) — +91-9988776656"
        )
        session.add(p3)

        p3_visits = [
            Visit(patient_id="P125", visit_date=date(2023, 1, 18), visit_type="Initial",
                  reason="Anxiety and depression evaluation",
                  notes="PHQ-9: 16 (moderately severe). GAD-7: 14. Started Sertraline 50mg.",
                  vitals={"bp": "120/78", "pulse": 88, "temp": 98.6, "weight_kg": 70, "spo2": 99},
                  provider="Dr. Priya Nair"),
            Visit(patient_id="P125", visit_date=date(2023, 7, 10), visit_type="Follow-up",
                  reason="Medication review, persistent symptoms",
                  notes="Partial response to Sertraline. Increased to 100mg. Added Selegiline patch (MAOI) — WARNING: potential SSRI-MAOI interaction.",
                  vitals={"bp": "118/76", "pulse": 82, "temp": 98.5, "weight_kg": 69, "spo2": 99},
                  provider="Dr. Priya Nair"),
            Visit(patient_id="P125", visit_date=date(2024, 3, 5), visit_type="Follow-up",
                  reason="Serotonin syndrome risk assessment",
                  notes="Selegiline discontinued due to serotonin syndrome risk. Augmented with Bupropion instead. Patient improving.",
                  vitals={"bp": "115/74", "pulse": 78, "temp": 98.4, "weight_kg": 70, "spo2": 99},
                  provider="Dr. Priya Nair"),
        ]
        session.add_all(p3_visits)

        p3_labs = [
            Lab(patient_id="P125", test_name="TSH", value=2.5, unit="mIU/L",
                reference_low=0.4, reference_high=4.0, status="normal", test_date=date(2023, 1, 18)),
            Lab(patient_id="P125", test_name="Vitamin B12", value=320.0, unit="pg/mL",
                reference_low=200.0, reference_high=900.0, status="normal", test_date=date(2023, 1, 18)),
            Lab(patient_id="P125", test_name="CBC - WBC", value=6.8, unit="×10³/µL",
                reference_low=4.5, reference_high=11.0, status="normal", test_date=date(2024, 3, 5)),
        ]
        session.add_all(p3_labs)

        p3_meds = [
            Medication(patient_id="P125", name="Sertraline", generic_name="Sertraline HCl",
                       dose="100mg", frequency="Once daily morning", route="Oral", status="active",
                       start_date=date(2023, 1, 18), reason="Depression + Anxiety",
                       drug_class="SSRI", flagged_beers=False),
            Medication(patient_id="P125", name="Selegiline Patch", generic_name="Selegiline",
                       dose="6mg/24hr", frequency="Once daily", route="Transdermal", status="discontinued",
                       start_date=date(2023, 7, 10), end_date=date(2024, 3, 5),
                       reason="Treatment-resistant depression (DISCONTINUED: serotonin syndrome risk)",
                       drug_class="MAOI", flagged_beers=False),
            Medication(patient_id="P125", name="Bupropion", generic_name="Bupropion HCl",
                       dose="150mg", frequency="Once daily", route="Oral", status="active",
                       start_date=date(2024, 3, 5), reason="Augmentation for depression",
                       drug_class="NDRI", flagged_beers=False),
        ]
        session.add_all(p3_meds)

        # ═══════════════════════════════════════════════════════════════
        # PATIENT 4: Priya Sharma (P126) — Asthma + GERD, Contraindication
        # ═══════════════════════════════════════════════════════════════
        p4 = Patient(
            id="P126", first_name="Priya", last_name="Sharma",
            date_of_birth=date(1970, 12, 3), gender="Female", blood_group="AB+",
            phone="+91-9555123456", address="22 Indiranagar, Bengaluru 560038",
            allergies=["Aspirin", "Latex"],
            conditions=["Persistent Asthma", "GERD", "Migraine"],
            emergency_contact="Rohit Sharma (Husband) — +91-9555123457"
        )
        session.add(p4)

        p4_visits = [
            Visit(patient_id="P126", visit_date=date(2022, 11, 5), visit_type="Initial",
                  reason="Asthma management, GERD symptoms",
                  notes="Spirometry: FEV1 72% predicted. Started Fluticasone/Salmeterol inhaler. Pantoprazole for GERD.",
                  vitals={"bp": "125/80", "pulse": 76, "temp": 98.6, "weight_kg": 62, "spo2": 95},
                  provider="Dr. Kavitha Rao"),
            Visit(patient_id="P126", visit_date=date(2023, 6, 14), visit_type="Follow-up",
                  reason="Migraine management, asthma stable",
                  notes="Migraine frequency increased. Propranolol considered but CONTRAINDICATED due to asthma. Started Topiramate instead.",
                  vitals={"bp": "122/78", "pulse": 74, "temp": 98.5, "weight_kg": 61, "spo2": 96},
                  provider="Dr. Kavitha Rao"),
            Visit(patient_id="P126", visit_date=date(2024, 1, 20), visit_type="Follow-up",
                  reason="Annual review",
                  notes="Asthma well-controlled. Migraines reduced. GERD improved. Continue all medications.",
                  vitals={"bp": "120/76", "pulse": 72, "temp": 98.4, "weight_kg": 61, "spo2": 97},
                  provider="Dr. Kavitha Rao"),
        ]
        session.add_all(p4_visits)

        p4_labs = [
            Lab(patient_id="P126", test_name="IgE Total", value=450.0, unit="IU/mL",
                reference_low=0, reference_high=100.0, status="high", test_date=date(2022, 11, 5)),
            Lab(patient_id="P126", test_name="Spirometry FEV1", value=72.0, unit="% predicted",
                reference_low=80.0, reference_high=120.0, status="low", test_date=date(2022, 11, 5)),
            Lab(patient_id="P126", test_name="Spirometry FEV1", value=81.0, unit="% predicted",
                reference_low=80.0, reference_high=120.0, status="normal", test_date=date(2024, 1, 20)),
        ]
        session.add_all(p4_labs)

        p4_meds = [
            Medication(patient_id="P126", name="Fluticasone/Salmeterol", generic_name="Fluticasone Propionate / Salmeterol Xinafoate",
                       dose="250/50mcg", frequency="Twice daily", route="Inhalation", status="active",
                       start_date=date(2022, 11, 5), reason="Persistent Asthma",
                       drug_class="ICS/LABA", flagged_beers=False),
            Medication(patient_id="P126", name="Pantoprazole", generic_name="Pantoprazole Sodium",
                       dose="40mg", frequency="Once daily before breakfast", route="Oral", status="active",
                       start_date=date(2022, 11, 5), reason="GERD",
                       drug_class="PPI", flagged_beers=False),
            Medication(patient_id="P126", name="Topiramate", generic_name="Topiramate",
                       dose="50mg", frequency="Twice daily", route="Oral", status="active",
                       start_date=date(2023, 6, 14), reason="Migraine prophylaxis",
                       drug_class="Anticonvulsant", flagged_beers=False),
            Medication(patient_id="P126", name="Albuterol Inhaler", generic_name="Salbutamol",
                       dose="100mcg", frequency="As needed (PRN rescue)", route="Inhalation", status="active",
                       start_date=date(2022, 11, 5), reason="Acute asthma rescue",
                       drug_class="SABA", flagged_beers=False),
        ]
        session.add_all(p4_meds)

        # ═══════════════════════════════════════════════════════════════
        # PATIENT 5: Rajesh Mehta (P127) — Dementia + Falls, Multi-risk
        # ═══════════════════════════════════════════════════════════════
        p5 = Patient(
            id="P127", first_name="Rajesh", last_name="Mehta",
            date_of_birth=date(1944, 4, 28), gender="Male", blood_group="A-",
            phone="+91-9444333222", address="5 Sadashivanagar, Bengaluru 560080",
            allergies=["Morphine", "Ciprofloxacin"],
            conditions=["Alzheimer Dementia (Moderate)", "Benign Prostatic Hyperplasia",
                         "History of Falls (×3 in past year)", "Insomnia", "Osteoporosis"],
            emergency_contact="Geeta Mehta (Daughter) — +91-9444333223"
        )
        session.add(p5)

        p5_visits = [
            Visit(patient_id="P127", visit_date=date(2022, 5, 12), visit_type="Initial",
                  reason="Dementia care plan, fall risk assessment",
                  notes="MMSE: 18/30. Multiple fall risk factors. Medication review critical. Started Donepezil.",
                  vitals={"bp": "155/90", "pulse": 68, "temp": 98.2, "weight_kg": 68, "spo2": 96},
                  provider="Dr. Suresh Iyer"),
            Visit(patient_id="P127", visit_date=date(2023, 2, 8), visit_type="Emergency",
                  reason="Fall with minor head injury",
                  notes="Fall at home, CT head negative. Taking Diphenhydramine OTC for sleep — HIGH RISK anticholinergic in dementia. Must discontinue.",
                  vitals={"bp": "150/88", "pulse": 72, "temp": 98.4, "weight_kg": 67, "spo2": 95},
                  provider="Dr. Suresh Iyer"),
            Visit(patient_id="P127", visit_date=date(2023, 10, 18), visit_type="Follow-up",
                  reason="Dementia progression, insomnia management",
                  notes="MMSE: 16/30. Diphenhydramine stopped. Tried Trazodone 25mg for sleep. Added Tamsulosin for BPH.",
                  vitals={"bp": "145/85", "pulse": 70, "temp": 98.3, "weight_kg": 66, "spo2": 96},
                  provider="Dr. Suresh Iyer"),
            Visit(patient_id="P127", visit_date=date(2024, 6, 3), visit_type="Follow-up",
                  reason="Annual comprehensive geriatric assessment",
                  notes="MMSE: 15/30. Stable on Donepezil + Memantine. Sleep improved with Trazodone. No falls in 8 months. Bone density scan ordered.",
                  vitals={"bp": "142/82", "pulse": 68, "temp": 98.4, "weight_kg": 65, "spo2": 96},
                  provider="Dr. Suresh Iyer"),
        ]
        session.add_all(p5_visits)

        p5_labs = [
            Lab(patient_id="P127", test_name="eGFR", value=55.0, unit="mL/min/1.73m²",
                reference_low=60.0, reference_high=120.0, status="low", test_date=date(2024, 6, 3)),
            Lab(patient_id="P127", test_name="Vitamin D", value=18.0, unit="ng/mL",
                reference_low=30.0, reference_high=100.0, status="low", test_date=date(2024, 6, 3)),
            Lab(patient_id="P127", test_name="Calcium", value=9.0, unit="mg/dL",
                reference_low=8.5, reference_high=10.5, status="normal", test_date=date(2024, 6, 3)),
            Lab(patient_id="P127", test_name="B12", value=280.0, unit="pg/mL",
                reference_low=200.0, reference_high=900.0, status="normal", test_date=date(2024, 6, 3)),
            Lab(patient_id="P127", test_name="TSH", value=3.2, unit="mIU/L",
                reference_low=0.4, reference_high=4.0, status="normal", test_date=date(2024, 6, 3)),
        ]
        session.add_all(p5_labs)

        p5_meds = [
            Medication(patient_id="P127", name="Donepezil", generic_name="Donepezil HCl",
                       dose="10mg", frequency="Once daily at bedtime", route="Oral", status="active",
                       start_date=date(2022, 5, 12), reason="Alzheimer Dementia",
                       drug_class="Cholinesterase Inhibitor", flagged_beers=False),
            Medication(patient_id="P127", name="Memantine", generic_name="Memantine HCl",
                       dose="10mg", frequency="Twice daily", route="Oral", status="active",
                       start_date=date(2023, 10, 18), reason="Moderate Alzheimer Dementia",
                       drug_class="NMDA Antagonist", flagged_beers=False),
            Medication(patient_id="P127", name="Trazodone", generic_name="Trazodone HCl",
                       dose="25mg", frequency="Once daily at bedtime", route="Oral", status="active",
                       start_date=date(2023, 10, 18), reason="Insomnia (safer alternative)",
                       drug_class="SARI", flagged_beers=False),
            Medication(patient_id="P127", name="Tamsulosin", generic_name="Tamsulosin HCl",
                       dose="0.4mg", frequency="Once daily", route="Oral", status="active",
                       start_date=date(2023, 10, 18), reason="Benign Prostatic Hyperplasia",
                       drug_class="Alpha-blocker", flagged_beers=True),  # Fall risk in elderly
            Medication(patient_id="P127", name="Diphenhydramine", generic_name="Diphenhydramine HCl",
                       dose="25mg", frequency="Once at bedtime", route="Oral", status="discontinued",
                       start_date=date(2023, 1, 1), end_date=date(2023, 10, 18),
                       reason="Self-medicated OTC sleep aid (DISCONTINUED: anticholinergic risk in dementia)",
                       drug_class="Antihistamine (1st gen)", flagged_beers=True),
            Medication(patient_id="P127", name="Calcium + Vitamin D", generic_name="Calcium Carbonate + Cholecalciferol",
                       dose="600mg/400IU", frequency="Once daily", route="Oral", status="active",
                       start_date=date(2024, 6, 3), reason="Osteoporosis prevention",
                       drug_class="Supplement", flagged_beers=False),
        ]
        session.add_all(p5_meds)

        session.commit()
        print("[OK] Database seeded successfully with 5 patients!")
        print("   P123 - Ramesh Kumar (Diabetes + HTN, Beers risk)")
        print("   P124 - Lakshmi Devi (CKD Stage 3, Renal dosing)")
        print("   P125 - Arjun Patel (Anxiety + Depression, DDI risk)")
        print("   P126 - Priya Sharma (Asthma + GERD, Contraindication)")
        print("   P127 - Rajesh Mehta (Dementia + Falls, Multi-risk)")

    except Exception as e:
        session.rollback()
        print(f"[FAIL] Seed failed: {e}")
        raise
    finally:
        session.close()


if __name__ == "__main__":
    seed()
