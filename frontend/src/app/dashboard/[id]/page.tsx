"use client";
import { useState, useEffect, useCallback } from "react";
import { useParams, useRouter } from "next/navigation";
import {
  PatientDashboard,
  Alert,
  SOAPNote,
  ConfidenceScore,
  getSSEUrl,
} from "@/lib/api";
import RiskPanel from "@/components/RiskPanel";
import PatientTimeline from "@/components/PatientTimeline";
import HbA1cChart from "@/components/HbA1cChart";
import SOAPNoteView from "@/components/SOAPNote";
import MedReconciliation from "@/components/MedReconciliation";
import AuditTrail from "@/components/AuditTrail";
import ConfidenceBadge from "@/components/ConfidenceBadge";
import ICD10Suggestions from "@/components/ICD10Suggestions";
import SkeletonLoader from "@/components/SkeletonLoader";

interface SSEStatus {
  stage: string;
  message: string;
  progress: number;
}

export default function DashboardPage() {
  const params = useParams();
  const router = useRouter();
  const patientId = (params.id as string)?.toUpperCase();

  const [dashboard, setDashboard] = useState<PatientDashboard | null>(null);
  const [status, setStatus] = useState<SSEStatus | null>(null);
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [soapNote, setSoapNote] = useState<SOAPNote | null>(null);
  const [confidence, setConfidence] = useState<ConfidenceScore | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [theme, setTheme] = useState<"dark" | "light">("dark");

  useEffect(() => {
    const saved = localStorage.getItem("clinnote-theme") as "dark" | "light" | null;
    if (saved) {
      setTheme(saved);
      document.documentElement.setAttribute("data-theme", saved);
    }
  }, []);

  const toggleTheme = () => {
    const next = theme === "dark" ? "light" : "dark";
    setTheme(next);
    localStorage.setItem("clinnote-theme", next);
    document.documentElement.setAttribute("data-theme", next);
  };

  const connectSSE = useCallback(() => {
    const url = getSSEUrl(patientId);
    const eventSource = new EventSource(url);

    eventSource.addEventListener("status", (e) => {
      const data = JSON.parse(e.data);
      setStatus(data);
    });

    eventSource.addEventListener("alerts", (e) => {
      const data = JSON.parse(e.data);
      setAlerts(data);
    });

    eventSource.addEventListener("soap", (e) => {
      const data = JSON.parse(e.data);
      setSoapNote(data);
    });

    eventSource.addEventListener("confidence", (e) => {
      const data = JSON.parse(e.data);
      setConfidence(data);
    });

    eventSource.addEventListener("complete", (e) => {
      const data: PatientDashboard = JSON.parse(e.data);
      setDashboard(data);
      setAlerts(data.alerts);
      setSoapNote(data.soap_note);
      setConfidence(data.confidence);
      setLoading(false);
      eventSource.close();
    });

    eventSource.addEventListener("error", (e) => {
      try {
        const data = JSON.parse((e as MessageEvent).data);
        setError(data.message);
      } catch {
        setError("Connection lost. Please check if the backend is running.");
      }
      setLoading(false);
      eventSource.close();
    });

    eventSource.onerror = () => {
      if (eventSource.readyState === EventSource.CLOSED) return;
      setError("Failed to connect to the analysis server. Make sure the backend is running on port 8000.");
      setLoading(false);
      eventSource.close();
    };

    return () => eventSource.close();
  }, [patientId]);

  useEffect(() => {
    if (patientId) {
      const cleanup = connectSSE();
      return cleanup;
    }
  }, [patientId, connectSSE]);

  const handleExportPDF = async () => {
    const html2canvas = (await import("html2canvas")).default;
    const { jsPDF } = await import("jspdf");
    const el = document.getElementById("dashboard-content");
    if (!el) return;
    const canvas = await html2canvas(el, { scale: 2, useCORS: true, backgroundColor: "#0f1729" });
    const imgData = canvas.toDataURL("image/png");
    const pdf = new jsPDF("p", "mm", "a4");
    const pdfWidth = pdf.internal.pageSize.getWidth();
    const pdfHeight = (canvas.height * pdfWidth) / canvas.width;
    pdf.addImage(imgData, "PNG", 0, 0, pdfWidth, pdfHeight);
    pdf.setFontSize(8);
    pdf.setTextColor(200, 150, 0);
    pdf.text("AI-Generated Draft — Requires Physician Approval", pdfWidth / 2, pdfHeight + 5, { align: "center" });
    pdf.save(`ClinNote_${patientId}_${new Date().toISOString().split("T")[0]}.pdf`);
  };

  if (error) {
    return (
      <div className="landing">
        <div style={{ fontSize: "3rem", marginBottom: 16 }}>⚠️</div>
        <h2 style={{ color: "var(--accent-red)", marginBottom: 8 }}>Error</h2>
        <p style={{ color: "var(--text-secondary)", marginBottom: 24 }}>{error}</p>
        <button className="btn btn--primary" onClick={() => router.push("/")}>← Back to Home</button>
      </div>
    );
  }

  const patient = dashboard?.patient;

  return (
    <div>
      {/* ── Header ─────────────────────────────────────── */}
      <header className="app-header">
        <div className="app-logo">
          <div className="app-logo__icon">🛡️</div>
          <span>ClinNote Guardian</span>
        </div>
        <div className="header-actions">
          <button className="btn btn--secondary" onClick={handleExportPDF} disabled={loading}>
            📄 Export PDF
          </button>
          <button className="theme-toggle" onClick={toggleTheme}>
            {theme === "dark" ? "☀️" : "🌙"}
          </button>
          <button className="btn btn--icon" onClick={() => router.push("/")} title="Home">🏠</button>
        </div>
      </header>

      <main className="container" style={{ padding: "20px 24px 60px" }} id="dashboard-content">
        {/* ── Status Bar ────────────────────────────────── */}
        {loading && status && (
          <div className="status-bar animate-in">
            <div className="status-bar__indicator" />
            <span className="status-bar__text">{status.message}</span>
            <span className="status-bar__progress">{status.progress}%</span>
          </div>
        )}
        {loading && status && (
          <div className="progress-bar" style={{ marginBottom: 20, marginTop: -12 }}>
            <div className="progress-bar__fill" style={{ width: `${status.progress}%` }} />
          </div>
        )}

        {/* ── Patient Header ──────────────────────────── */}
        {patient ? (
          <div className="patient-header animate-in">
            <div className="patient-info">
              <div className="patient-avatar">
                {patient.first_name[0]}{patient.last_name[0]}
              </div>
              <div>
                <div className="patient-name">{patient.first_name} {patient.last_name}</div>
                <div className="patient-meta">
                  <span className="patient-meta__item">🆔 {patient.id}</span>
                  <span className="patient-meta__item">🎂 {patient.age} years</span>
                  <span className="patient-meta__item">⚧ {patient.gender}</span>
                  {patient.blood_group && <span className="patient-meta__item">🩸 {patient.blood_group}</span>}
                </div>
              </div>
            </div>
            <div className="patient-tags">
              {patient.conditions.map((c, i) => (
                <span key={i} className="tag tag--condition">{c}</span>
              ))}
              {patient.allergies.map((a, i) => (
                <span key={i} className="tag tag--allergy">⚠ {a}</span>
              ))}
            </div>
          </div>
        ) : loading ? (
          <SkeletonLoader type="header" />
        ) : null}

        {/* ── Risk Panel (Row 1) ──────────────────────── */}
        <div className="dashboard-grid dashboard-grid--top animate-in animate-in--delay-1">
          {alerts.length > 0 ? (
            <RiskPanel alerts={alerts} />
          ) : loading ? (
            <SkeletonLoader type="card" />
          ) : null}
        </div>

        {/* ── Middle Row: Timeline | Chart | Meds ──── */}
        <div className="dashboard-grid dashboard-grid--middle animate-in animate-in--delay-2" style={{ marginTop: 20 }}>
          {dashboard ? (
            <>
              <PatientTimeline events={dashboard.timeline} />
              <HbA1cChart labs={dashboard.labs} />
              <MedReconciliation medications={dashboard.medications} />
            </>
          ) : loading ? (
            <>
              <SkeletonLoader type="card" />
              <SkeletonLoader type="card" />
              <SkeletonLoader type="card" />
            </>
          ) : null}
        </div>

        {/* ── Bottom Row: SOAP | Audit + ICD-10 ────── */}
        <div className="dashboard-grid dashboard-grid--bottom animate-in animate-in--delay-3" style={{ marginTop: 20 }}>
          {soapNote ? (
            <SOAPNoteView soapNote={soapNote} patientId={patientId} />
          ) : loading ? (
            <SkeletonLoader type="card" />
          ) : null}

          <div style={{ display: "flex", flexDirection: "column", gap: 20 }}>
            {confidence && <ConfidenceBadge confidence={confidence} />}
            {soapNote && soapNote.icd10_codes.length > 0 && (
              <ICD10Suggestions codes={soapNote.icd10_codes} />
            )}
            {dashboard && dashboard.audit_trail.length > 0 && (
              <AuditTrail entries={dashboard.audit_trail} />
            )}
          </div>
        </div>
      </main>
    </div>
  );
}
