"use client";
import {
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer, ReferenceLine, Area, ComposedChart, Dot,
} from "recharts";
import { LabResult } from "@/lib/api";

interface Props {
  labs: LabResult[];
}

export default function HbA1cChart({ labs }: Props) {
  const hba1c = labs
    .filter((l) => l.test_name === "HbA1c")
    .sort((a, b) => new Date(a.test_date).getTime() - new Date(b.test_date).getTime())
    .map((l) => ({
      date: new Date(l.test_date).toLocaleDateString("en-IN", { month: "short", year: "2-digit" }),
      value: l.value,
      status: l.status,
    }));

  if (hba1c.length === 0) {
    // Show other labs summary if no HbA1c
    const egfr = labs
      .filter((l) => l.test_name === "eGFR")
      .sort((a, b) => new Date(a.test_date).getTime() - new Date(b.test_date).getTime())
      .map((l) => ({
        date: new Date(l.test_date).toLocaleDateString("en-IN", { month: "short", year: "2-digit" }),
        value: l.value,
      }));

    if (egfr.length > 0) {
      return (
        <div className="section-card">
          <div className="section-card__header">
            <span className="section-card__title">📊 eGFR Trend</span>
            <span className="section-card__icon">mL/min</span>
          </div>
          <ResponsiveContainer width="100%" height={280}>
            <ComposedChart data={egfr} margin={{ top: 10, right: 10, bottom: 10, left: -10 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
              <XAxis dataKey="date" tick={{ fill: "#8b95a8", fontSize: 11 }} />
              <YAxis tick={{ fill: "#8b95a8", fontSize: 11 }} domain={[0, 120]} />
              <Tooltip contentStyle={{ background: "#1a2540", border: "1px solid rgba(255,255,255,0.1)", borderRadius: 8, color: "#e8edf5" }} />
              <ReferenceLine y={60} stroke="#f59e0b" strokeDasharray="5 3" label={{ value: "CKD threshold", fill: "#f59e0b", fontSize: 10 }} />
              <Line type="monotone" dataKey="value" stroke="#ef4444" strokeWidth={2} dot={{ fill: "#ef4444", stroke: "#1a2540", strokeWidth: 2, r: 5 }} activeDot={{ r: 7 }} animationDuration={1500} />
            </ComposedChart>
          </ResponsiveContainer>
        </div>
      );
    }

    return (
      <div className="section-card">
        <div className="section-card__header">
          <span className="section-card__title">📊 Lab Results</span>
        </div>
        <div style={{ padding: 20, textAlign: "center", color: "var(--text-muted)" }}>
          {labs.length > 0 ? (
            <div>
              {labs.slice(0, 5).map((l, i) => (
                <div key={i} style={{ display: "flex", justifyContent: "space-between", padding: "6px 0", borderBottom: "1px solid var(--border-color)" }}>
                  <span style={{ fontSize: "0.85rem", color: "var(--text-primary)" }}>{l.test_name}</span>
                  <span style={{ fontFamily: "var(--font-mono)", fontSize: "0.85rem", color: l.status === "high" || l.status === "low" ? "var(--accent-red)" : "var(--accent-green)" }}>
                    {l.value} {l.unit}
                  </span>
                </div>
              ))}
            </div>
          ) : (
            "No lab data available"
          )}
        </div>
      </div>
    );
  }

  return (
    <div className="section-card">
      <div className="section-card__header">
        <span className="section-card__title">📊 HbA1c Trend</span>
        <span className="section-card__icon">Target &lt; 7.0%</span>
      </div>

      <ResponsiveContainer width="100%" height={280}>
        <ComposedChart data={hba1c} margin={{ top: 10, right: 10, bottom: 10, left: -10 }}>
          <defs>
            <linearGradient id="hba1cGradient" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#7c3aed" stopOpacity={0.3} />
              <stop offset="95%" stopColor="#7c3aed" stopOpacity={0} />
            </linearGradient>
          </defs>
          <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
          <XAxis dataKey="date" tick={{ fill: "#8b95a8", fontSize: 11 }} />
          <YAxis tick={{ fill: "#8b95a8", fontSize: 11 }} domain={[5, 10]} />
          <Tooltip
            contentStyle={{
              background: "#1a2540",
              border: "1px solid rgba(255,255,255,0.1)",
              borderRadius: 8,
              color: "#e8edf5",
            }}
            formatter={(value: number) => [`${value}%`, "HbA1c"]}
          />
          <ReferenceLine y={7.0} stroke="#10b981" strokeDasharray="5 3"
            label={{ value: "Good (7.0%)", fill: "#10b981", fontSize: 10, position: "insideTopRight" }} />
          <ReferenceLine y={8.0} stroke="#f59e0b" strokeDasharray="5 3"
            label={{ value: "Elevated (8.0%)", fill: "#f59e0b", fontSize: 10, position: "insideTopRight" }} />
          <Area type="monotone" dataKey="value" fill="url(#hba1cGradient)" stroke="none" />
          <Line
            type="monotone" dataKey="value" stroke="#7c3aed" strokeWidth={3}
            dot={{ fill: "#7c3aed", stroke: "#1a2540", strokeWidth: 2, r: 6 }}
            activeDot={{ r: 8, fill: "#00d4ff" }}
            animationDuration={1500}
          />
        </ComposedChart>
      </ResponsiveContainer>
    </div>
  );
}
