"use client";
import { AuditEntry } from "@/lib/api";

interface Props {
  entries: AuditEntry[];
}

export default function AuditTrail({ entries }: Props) {
  const getDotClass = (agent: string) => {
    if (agent.includes("agent1")) return "audit-dot--agent1";
    if (agent.includes("rule")) return "audit-dot--rule_engine";
    if (agent.includes("agent2")) return "audit-dot--agent2";
    if (agent.includes("valid")) return "audit-dot--validator";
    return "audit-dot--agent1";
  };

  const getAgentLabel = (agent: string) => {
    if (agent.includes("agent1")) return "Context Builder";
    if (agent.includes("rule")) return "Rule Engine";
    if (agent.includes("agent2")) return "Clinical Reasoner";
    if (agent.includes("valid")) return "Validator";
    return agent;
  };

  return (
    <div className="section-card">
      <div className="section-card__header">
        <span className="section-card__title">📜 Pipeline Audit</span>
        <span className="section-card__icon">{entries.length} steps</span>
      </div>

      <div style={{ maxHeight: 250, overflowY: "auto" }}>
        {entries.map((entry, i) => (
          <div key={i} className="audit-item">
            <div className={`audit-dot ${getDotClass(entry.agent)}`} />
            <div style={{ flex: 1 }}>
              <div style={{ fontSize: "0.75rem", fontWeight: 600, color: "var(--text-primary)" }}>
                {getAgentLabel(entry.agent)} · {entry.action}
              </div>
              <div className="audit-details">{entry.details}</div>
            </div>
            <span className="audit-duration">{entry.duration_ms}ms</span>
          </div>
        ))}
      </div>
    </div>
  );
}
