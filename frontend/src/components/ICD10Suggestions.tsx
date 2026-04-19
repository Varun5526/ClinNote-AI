"use client";
import { useState } from "react";

interface Props {
  codes: string[];
}

const ICD10_DESCRIPTIONS: Record<string, string> = {
  "E11.65": "Type 2 diabetes mellitus with hyperglycemia",
  "I10": "Essential (primary) hypertension",
  "E78.5": "Hyperlipidemia, unspecified",
  "N18.3": "Chronic kidney disease, stage 3",
  "M19.90": "Unspecified osteoarthritis, unspecified site",
  "F41.1": "Generalized anxiety disorder",
  "F33.1": "Major depressive disorder, recurrent, moderate",
  "J45.40": "Moderate persistent asthma, uncomplicated",
  "K21.0": "Gastro-esophageal reflux disease with esophagitis",
  "G43.909": "Migraine, unspecified, not intractable",
  "G30.1": "Alzheimer disease with late onset",
  "M81.0": "Age-related osteoporosis without fracture",
  "G47.00": "Insomnia, unspecified",
  "N40.0": "Benign prostatic hyperplasia without LUTS",
};

export default function ICD10Suggestions({ codes }: Props) {
  const [copied, setCopied] = useState<string | null>(null);
  const uniqueCodes = Array.from(new Set(codes));

  const handleCopy = (code: string) => {
    navigator.clipboard.writeText(code);
    setCopied(code);
    setTimeout(() => setCopied(null), 1500);
  };

  return (
    <div className="section-card">
      <div className="section-card__header">
        <span className="section-card__title">🏷️ ICD-10 Codes</span>
        <span className="section-card__icon">{uniqueCodes.length} suggested</span>
      </div>

      <div className="icd10-pills">
        {uniqueCodes.map((code) => (
          <div
            key={code}
            className="icd10-pill"
            onClick={() => handleCopy(code)}
            title={ICD10_DESCRIPTIONS[code] || "Click to copy"}
            style={{ position: "relative" }}
          >
            {code}
            {ICD10_DESCRIPTIONS[code] && (
              <span style={{ fontFamily: "var(--font-family)", marginLeft: 4, opacity: 0.7 }}>
                — {ICD10_DESCRIPTIONS[code].split(",")[0]}
              </span>
            )}
            {copied === code && (
              <span style={{
                position: "absolute", top: -24, left: "50%", transform: "translateX(-50%)",
                background: "var(--accent-green)", color: "#fff", padding: "2px 8px",
                borderRadius: 4, fontSize: "0.65rem", whiteSpace: "nowrap",
              }}>
                Copied!
              </span>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
