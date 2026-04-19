"use client";
import { useState } from "react";
import { SOAPNote } from "@/lib/api";

interface Props {
  soapNote: SOAPNote;
}

const TABS = [
  { key: "subjective", label: "S", full: "Subjective" },
  { key: "objective", label: "O", full: "Objective" },
  { key: "assessment", label: "A", full: "Assessment" },
  { key: "plan", label: "P", full: "Plan" },
] as const;

export default function SOAPNoteView({ soapNote }: Props) {
  const [activeTab, setActiveTab] = useState<string>("subjective");

  const content = soapNote.sections[activeTab as keyof typeof soapNote.sections] || "";

  return (
    <div className="section-card">
      <div className="section-card__header">
        <span className="section-card__title">🤖 AI-Generated SOAP Note</span>
        <span style={{ fontSize: "0.7rem", color: "var(--accent-violet)", fontWeight: 600 }}>
          Gemini 2.5 Flash
        </span>
      </div>

      <div className="soap-tabs">
        {TABS.map((tab) => (
          <button
            key={tab.key}
            className={`soap-tab ${activeTab === tab.key ? "soap-tab--active" : ""}`}
            onClick={() => setActiveTab(tab.key)}
            title={tab.full}
          >
            {tab.label} · {tab.full}
          </button>
        ))}
      </div>

      <div className="soap-content" style={{ minHeight: 150 }}>
        {content || "No content generated for this section."}
      </div>

      {soapNote.summary && (
        <div style={{
          marginTop: 16, padding: "10px 14px", background: "var(--accent-cyan-dim)",
          borderRadius: "var(--radius-sm)", fontSize: "0.8rem", color: "var(--accent-cyan)",
          borderLeft: "3px solid var(--accent-cyan)"
        }}>
          <strong>Summary:</strong> {soapNote.summary}
        </div>
      )}

      <div className="soap-watermark">
        ⚕️ AI-Generated Draft — Pending Physician Review & Approval
      </div>
    </div>
  );
}
