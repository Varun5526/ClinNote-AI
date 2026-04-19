"use client";
import { useState } from "react";
import {
  SOAPNote,
  SOAPApprovalPayload,
  ClinicalNoteResponse,
  saveSOAPNote,
  approveSOAPNote,
} from "@/lib/api";

interface Props {
  soapNote: SOAPNote;
  patientId: string;
}

const TABS = [
  { key: "subjective", label: "S", full: "Subjective" },
  { key: "objective", label: "O", full: "Objective" },
  { key: "assessment", label: "A", full: "Assessment" },
  { key: "plan", label: "P", full: "Plan" },
] as const;

type TabKey = (typeof TABS)[number]["key"];

export default function SOAPNoteView({ soapNote, patientId }: Props) {
  const [activeTab, setActiveTab] = useState<TabKey>("subjective");
  const [isEditing, setIsEditing] = useState(false);
  const [saving, setSaving] = useState(false);
  const [approvalState, setApprovalState] = useState<ClinicalNoteResponse | null>(null);

  // Editable content initialized from AI-generated note
  const [editContent, setEditContent] = useState({
    subjective: soapNote.sections.subjective,
    objective: soapNote.sections.objective,
    assessment: soapNote.sections.assessment,
    plan: soapNote.sections.plan,
  });

  const isApproved = approvalState?.status === "approved";
  const displayContent = isEditing
    ? editContent[activeTab]
    : (approvalState ? approvalState[activeTab] : soapNote.sections[activeTab]) || "";

  const buildPayload = (): SOAPApprovalPayload => ({
    subjective: editContent.subjective,
    objective: editContent.objective,
    assessment: editContent.assessment,
    plan: editContent.plan,
    icd10_codes: soapNote.icd10_codes,
    summary: soapNote.summary,
  });

  const handleSaveDraft = async () => {
    setSaving(true);
    try {
      const result = await saveSOAPNote(patientId, buildPayload());
      setApprovalState(result);
      setIsEditing(false);
    } catch (err) {
      console.error("Save failed:", err);
    } finally {
      setSaving(false);
    }
  };

  const handleApprove = async () => {
    setSaving(true);
    try {
      const result = await approveSOAPNote(patientId, buildPayload());
      setApprovalState(result);
      setIsEditing(false);
    } catch (err) {
      console.error("Approve failed:", err);
    } finally {
      setSaving(false);
    }
  };

  const handleEdit = () => {
    if (isApproved) return; // locked
    // Sync content from latest state
    if (approvalState) {
      setEditContent({
        subjective: approvalState.subjective,
        objective: approvalState.objective,
        assessment: approvalState.assessment,
        plan: approvalState.plan,
      });
    }
    setIsEditing(true);
  };

  return (
    <div className="section-card">
      {/* ── Header ─────────────────────────────────── */}
      <div className="section-card__header">
        <span className="section-card__title">🤖 AI-Generated SOAP Note</span>
        <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
          {approvalState && (
            <span className={`soap-status-badge soap-status-badge--${approvalState.status}`}>
              {approvalState.status === "approved" ? "✅ Approved" :
               approvalState.status === "in_review" ? "📝 In Review" :
               "📋 Draft"}
              {approvalState.version > 1 && ` (v${approvalState.version})`}
            </span>
          )}
          <span style={{ fontSize: "0.7rem", color: "var(--accent-violet)", fontWeight: 600 }}>
            Gemini 2.5 Flash
          </span>
        </div>
      </div>

      {/* ── SOAP Tabs ─────────────────────────────── */}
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

      {/* ── Content Area (read or edit) ───────────── */}
      <div className="soap-content" style={{ minHeight: 150 }}>
        {isEditing ? (
          <textarea
            className="soap-editor"
            value={editContent[activeTab]}
            onChange={(e) =>
              setEditContent((prev) => ({ ...prev, [activeTab]: e.target.value }))
            }
            placeholder={`Enter ${activeTab} notes...`}
          />
        ) : (
          displayContent || "No content generated for this section."
        )}
      </div>

      {/* ── Summary ───────────────────────────────── */}
      {soapNote.summary && (
        <div style={{
          marginTop: 16, padding: "10px 14px", background: "var(--accent-cyan-dim)",
          borderRadius: "var(--radius-sm)", fontSize: "0.8rem", color: "var(--accent-cyan)",
          borderLeft: "3px solid var(--accent-cyan)"
        }}>
          <strong>Summary:</strong> {soapNote.summary}
        </div>
      )}

      {/* ── Action Bar ────────────────────────────── */}
      {isApproved ? (
        <div className="approval-banner">
          <div className="approval-banner__icon">✅</div>
          <div>
            <div className="approval-banner__title">
              Approved &amp; Signed by {approvalState.approved_by}
            </div>
            <div className="approval-banner__time">
              {approvalState.approved_at
                ? new Date(approvalState.approved_at).toLocaleString("en-IN", {
                    dateStyle: "medium", timeStyle: "short",
                  })
                : ""}
              {" · "}Version {approvalState.version}
            </div>
          </div>
        </div>
      ) : (
        <div className="soap-action-bar">
          {isEditing ? (
            <>
              <button
                className="btn btn--secondary"
                onClick={() => setIsEditing(false)}
                disabled={saving}
              >
                Cancel
              </button>
              <button
                className="btn btn--primary"
                onClick={handleSaveDraft}
                disabled={saving}
              >
                {saving ? "Saving…" : "💾 Save Draft"}
              </button>
              <button
                className="btn btn--approve"
                onClick={handleApprove}
                disabled={saving}
              >
                {saving ? "Approving…" : "✅ Approve & Sign"}
              </button>
            </>
          ) : (
            <>
              <div className="soap-watermark">
                ⚕️ AI-Generated Draft — Pending Physician Review &amp; Approval
              </div>
              <div style={{ display: "flex", gap: 8 }}>
                <button className="btn btn--secondary" onClick={handleEdit}>
                  ✏️ Edit Draft
                </button>
                <button className="btn btn--approve" onClick={handleApprove} disabled={saving}>
                  {saving ? "Approving…" : "✅ Approve & Sign"}
                </button>
              </div>
            </>
          )}
        </div>
      )}
    </div>
  );
}
