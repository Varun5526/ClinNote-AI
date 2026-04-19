"use client";
import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { PatientChip, fetchPatients } from "@/lib/api";

export default function HomePage() {
  const router = useRouter();
  const [patientId, setPatientId] = useState("");
  const [patients, setPatients] = useState<PatientChip[]>([]);
  const [loading, setLoading] = useState(true);
  const [listening, setListening] = useState(false);
  const [theme, setTheme] = useState<"dark" | "light">("dark");

  useEffect(() => {
    const saved = localStorage.getItem("clinnote-theme") as "dark" | "light" | null;
    if (saved) {
      setTheme(saved);
      document.documentElement.setAttribute("data-theme", saved);
    }
    fetchPatients()
      .then(setPatients)
      .catch(() => setPatients([]))
      .finally(() => setLoading(false));
  }, []);

  const toggleTheme = () => {
    const next = theme === "dark" ? "light" : "dark";
    setTheme(next);
    localStorage.setItem("clinnote-theme", next);
    document.documentElement.setAttribute("data-theme", next);
  };

  const handleAnalyze = () => {
    const id = patientId.trim().toUpperCase();
    if (id) router.push(`/dashboard/${id}`);
  };

  const handleVoice = () => {
    const SpeechRecognition = (window as unknown as Record<string, unknown>).SpeechRecognition || (window as unknown as Record<string, unknown>).webkitSpeechRecognition;
    if (!SpeechRecognition) {
      alert("Voice input not supported in this browser. Please use Chrome.");
      return;
    }
    const recognition = new (SpeechRecognition as new () => {
      lang: string; interimResults: boolean; maxAlternatives: number;
      onresult: (e: { results: { transcript: string }[][] }) => void;
      onerror: () => void;
      onend: () => void;
      start: () => void;
    })();
    recognition.lang = "en-US";
    recognition.interimResults = false;
    recognition.maxAlternatives = 1;

    setListening(true);
    recognition.onresult = (event: { results: { transcript: string }[][] }) => {
      const transcript = event.results[0][0].transcript.replace(/\s+/g, "").toUpperCase();
      setPatientId(transcript);
      setListening(false);
    };
    recognition.onerror = () => setListening(false);
    recognition.onend = () => setListening(false);
    recognition.start();
  };

  return (
    <div className="landing">
      <button className="theme-toggle" onClick={toggleTheme} style={{ position: "fixed", top: 20, right: 20 }}>
        {theme === "dark" ? "☀️" : "🌙"}
      </button>

      <div className="landing__logo">🛡️</div>

      <h1 className="landing__title">ClinNote Guardian</h1>
      <p className="landing__subtitle">
        AI-powered clinical intelligence with deterministic safety checks.
        Enter a Patient ID to generate structured SOAP notes with real-time risk assessment.
      </p>

      <div className="landing__search">
        <div className="input-group">
          <input
            className="input-group__input"
            type="text"
            placeholder="Enter Patient ID (e.g., P123)"
            value={patientId}
            onChange={(e) => setPatientId(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && handleAnalyze()}
            id="patient-id-input"
          />
          <button
            className={`input-group__icon-btn ${listening ? "input-group__icon-btn--active" : ""}`}
            onClick={handleVoice}
            title="Voice input"
          >
            🎤
          </button>
          <button
            className="input-group__btn"
            onClick={handleAnalyze}
            disabled={!patientId.trim()}
          >
            Analyze →
          </button>
        </div>
      </div>

      <div style={{ marginBottom: 16, color: "var(--text-muted)", fontSize: "0.8rem" }}>
        Demo Patients
      </div>

      <div className="landing__patients">
        {loading ? (
          Array.from({ length: 5 }).map((_, i) => (
            <div key={i} className="skeleton" style={{ width: 200, height: 52, borderRadius: 12 }} />
          ))
        ) : patients.length > 0 ? (
          patients.map((p) => (
            <a
              key={p.id}
              href={`/dashboard/${p.id}`}
              className="patient-chip"
            >
              <span className="patient-chip__id">{p.id}</span>
              <span className="patient-chip__name">{p.name}</span>
              <span className="patient-chip__age">{p.age}y, {p.gender}</span>
            </a>
          ))
        ) : (
          <p style={{ color: "var(--text-muted)", fontSize: "0.85rem" }}>
            Backend not connected. Start the FastAPI server first.
          </p>
        )}
      </div>
    </div>
  );
}
