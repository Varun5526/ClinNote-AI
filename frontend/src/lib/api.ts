const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export interface PatientChip {
  id: string;
  name: string;
  age: number;
  gender: string;
  conditions: string[];
}

export interface Alert {
  severity: string;
  category: string;
  title: string;
  description: string;
  source_table: string;
  source_row_id: string | number;
  recommendation: string;
}

export interface SOAPSections {
  subjective: string;
  objective: string;
  assessment: string;
  plan: string;
}

export interface SOAPNote {
  sections: SOAPSections;
  icd10_codes: string[];
  summary: string;
  generated_at: string;
}

export interface ConfidenceScore {
  value: number;
  label: string;
  matched_data_points: number;
  explanation: string;
}

export interface AuditEntry {
  timestamp: string;
  agent: string;
  action: string;
  duration_ms: number;
  details: string;
  data_hash: string;
}

export interface TimelineEvent {
  id: number;
  date: string;
  visit_type: string;
  reason: string;
  notes: string;
  provider: string;
  vitals: Record<string, unknown>;
}

export interface LabResult {
  id: number;
  test_name: string;
  value: number;
  unit: string;
  status: string;
  test_date: string;
  reference_low: number | null;
  reference_high: number | null;
}

export interface MedicationInfo {
  id: number;
  name: string;
  generic_name: string | null;
  dose: string;
  frequency: string | null;
  route: string;
  status: string;
  start_date: string;
  end_date: string | null;
  reason: string | null;
  drug_class: string | null;
  flagged_beers: boolean;
}

export interface PatientSummary {
  id: string;
  first_name: string;
  last_name: string;
  date_of_birth: string;
  age: number;
  gender: string;
  blood_group: string | null;
  allergies: string[];
  conditions: string[];
}

export interface PatientDashboard {
  patient: PatientSummary;
  timeline: TimelineEvent[];
  labs: LabResult[];
  medications: MedicationInfo[];
  alerts: Alert[];
  soap_note: SOAPNote | null;
  confidence: ConfidenceScore | null;
  audit_trail: AuditEntry[];
}

export async function fetchPatients(): Promise<PatientChip[]> {
  const res = await fetch(`${API_BASE}/api/patients`, { cache: "no-store" });
  if (!res.ok) throw new Error("Failed to fetch patients");
  return res.json();
}

export async function fetchPatientDashboard(id: string): Promise<PatientDashboard> {
  const res = await fetch(`${API_BASE}/api/patient/${id}`, { cache: "no-store" });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: "Unknown error" }));
    throw new Error(err.detail || "Failed to fetch patient");
  }
  return res.json();
}

export function getSSEUrl(patientId: string): string {
  return `${API_BASE}/api/patient/${patientId}/stream`;
}
