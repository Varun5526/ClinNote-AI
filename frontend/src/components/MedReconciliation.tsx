"use client";
import { MedicationInfo } from "@/lib/api";

interface Props {
  medications: MedicationInfo[];
}

export default function MedReconciliation({ medications }: Props) {
  const sorted = [...medications].sort((a, b) => {
    if (a.status === "active" && b.status !== "active") return -1;
    if (a.status !== "active" && b.status === "active") return 1;
    return new Date(b.start_date).getTime() - new Date(a.start_date).getTime();
  });

  const getStatusClass = (med: MedicationInfo) => {
    if (med.flagged_beers) return "med-status--flagged";
    if (med.status === "active") return "med-status--active";
    return "med-status--discontinued";
  };

  return (
    <div className="section-card">
      <div className="section-card__header">
        <span className="section-card__title">💊 Medications</span>
        <span className="section-card__icon">
          {medications.filter((m) => m.status === "active").length} active
        </span>
      </div>

      <div style={{ maxHeight: 350, overflowY: "auto" }}>
        {sorted.map((med) => (
          <div key={med.id} className="med-item">
            <div className={`med-status ${getStatusClass(med)}`} title={med.status} />
            <div className="med-info">
              <div className="med-name">
                {med.name}
                {med.flagged_beers && (
                  <span style={{
                    marginLeft: 8, padding: "1px 6px", borderRadius: 8,
                    fontSize: "0.6rem", background: "var(--accent-amber-dim)",
                    color: "var(--accent-amber)", fontWeight: 700,
                  }}>BEERS</span>
                )}
                {med.status === "discontinued" && (
                  <span style={{
                    marginLeft: 8, padding: "1px 6px", borderRadius: 8,
                    fontSize: "0.6rem", background: "var(--accent-red-dim)",
                    color: "var(--accent-red)", fontWeight: 700,
                  }}>STOPPED</span>
                )}
              </div>
              <div className="med-dose">
                {med.dose} · {med.frequency || med.route}
                {med.drug_class && <span style={{ color: "var(--text-muted)" }}> · {med.drug_class}</span>}
              </div>
            </div>
            <div className="med-dates">
              <div>{new Date(med.start_date).toLocaleDateString("en-IN", { month: "short", year: "2-digit" })}</div>
              {med.end_date ? (
                <div style={{ color: "var(--accent-red)" }}>
                  → {new Date(med.end_date).toLocaleDateString("en-IN", { month: "short", year: "2-digit" })}
                </div>
              ) : (
                <div style={{ color: "var(--accent-green)", fontSize: "0.65rem" }}>Ongoing</div>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
