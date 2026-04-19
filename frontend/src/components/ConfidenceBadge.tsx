"use client";
import { ConfidenceScore } from "@/lib/api";

interface Props {
  confidence: ConfidenceScore;
}

export default function ConfidenceBadge({ confidence }: Props) {
  const radius = 32;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (confidence.value / 100) * circumference;

  const getColor = () => {
    if (confidence.value >= 80) return "var(--accent-green)";
    if (confidence.value >= 60) return "var(--accent-amber)";
    return "var(--accent-red)";
  };

  return (
    <div className="section-card">
      <div className="section-card__header">
        <span className="section-card__title">🎯 Confidence</span>
        <span style={{ fontSize: "0.75rem", fontWeight: 600, color: getColor() }}>
          {confidence.label}
        </span>
      </div>

      <div style={{ display: "flex", alignItems: "center", gap: 20 }}>
        <div className="confidence-ring">
          <svg className="confidence-ring__svg" width="80" height="80" viewBox="0 0 80 80">
            <circle className="confidence-ring__bg" cx="40" cy="40" r={radius} />
            <circle
              className="confidence-ring__fill"
              cx="40" cy="40" r={radius}
              stroke={getColor()}
              strokeDasharray={circumference}
              strokeDashoffset={offset}
            />
          </svg>
          <div className="confidence-ring__text" style={{ color: getColor() }}>
            {Math.round(confidence.value)}%
          </div>
        </div>

        <div style={{ flex: 1 }}>
          <div style={{ fontSize: "0.85rem", color: "var(--text-primary)", marginBottom: 4 }}>
            {confidence.matched_data_points} data points matched
          </div>
          <div style={{ fontSize: "0.75rem", color: "var(--text-secondary)", lineHeight: 1.5 }}>
            {confidence.explanation}
          </div>
        </div>
      </div>
    </div>
  );
}
