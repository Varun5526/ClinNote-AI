"use client";
import { useState } from "react";
import { Alert } from "@/lib/api";

interface Props {
  alerts: Alert[];
}

export default function RiskPanel({ alerts }: Props) {
  const [expanded, setExpanded] = useState<number | null>(null);

  const redAlerts = alerts.filter((a) => a.severity === "RED");
  const amberAlerts = alerts.filter((a) => a.severity === "AMBER");
  const greenAlerts = alerts.filter((a) => a.severity === "GREEN");

  return (
    <div className="section-card">
      <div className="section-card__header">
        <span className="section-card__title">⚠ Safety Alerts</span>
        <div style={{ display: "flex", gap: 8 }}>
          {redAlerts.length > 0 && (
            <span className="alert-badge alert-badge--red">🔴 {redAlerts.length} Critical</span>
          )}
          {amberAlerts.length > 0 && (
            <span className="alert-badge alert-badge--amber">🟡 {amberAlerts.length} Caution</span>
          )}
          {greenAlerts.length > 0 && (
            <span className="alert-badge alert-badge--green">🟢 {greenAlerts.length} Safe</span>
          )}
          {alerts.length === 0 && (
            <span className="alert-badge alert-badge--green">🟢 No Alerts</span>
          )}
        </div>
      </div>

      <div style={{ maxHeight: 400, overflowY: "auto" }}>
        {alerts.map((alert, i) => (
          <div
            key={i}
            className={`alert-card alert-card--${alert.severity.toLowerCase()}`}
            onClick={() => setExpanded(expanded === i ? null : i)}
          >
            <div className="alert-card__title">
              {alert.severity === "RED" ? "🔴" : alert.severity === "AMBER" ? "🟡" : "🟢"}{" "}
              {alert.title}
            </div>
            {expanded === i && (
              <>
                <div className="alert-card__desc">{alert.description}</div>
                {alert.recommendation && (
                  <div className="alert-card__recommendation">💡 {alert.recommendation}</div>
                )}
                <div className="alert-card__source">
                  Source: {alert.source_table}#{alert.source_row_id} | Category: {alert.category}
                </div>
              </>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
