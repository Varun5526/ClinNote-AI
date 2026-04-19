"use client";

interface Props {
  type: "header" | "card" | "row";
}

export default function SkeletonLoader({ type }: Props) {
  if (type === "header") {
    return (
      <div className="patient-header" style={{ opacity: 0.6 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 16 }}>
          <div className="skeleton skeleton--circle" style={{ width: 56, height: 56 }} />
          <div>
            <div className="skeleton skeleton--title" style={{ width: 200 }} />
            <div className="skeleton skeleton--text" style={{ width: 300 }} />
          </div>
        </div>
        <div style={{ display: "flex", gap: 8 }}>
          <div className="skeleton" style={{ width: 80, height: 28, borderRadius: 20 }} />
          <div className="skeleton" style={{ width: 100, height: 28, borderRadius: 20 }} />
        </div>
      </div>
    );
  }

  if (type === "card") {
    return (
      <div className="section-card" style={{ opacity: 0.6 }}>
        <div style={{ padding: 20 }}>
          <div className="skeleton skeleton--title" />
          <div className="skeleton skeleton--text" style={{ width: "90%" }} />
          <div className="skeleton skeleton--text" style={{ width: "75%" }} />
          <div className="skeleton skeleton--text" style={{ width: "80%" }} />
          <div className="skeleton" style={{ height: 120, marginTop: 16 }} />
        </div>
      </div>
    );
  }

  return (
    <div style={{ display: "flex", gap: 8, marginBottom: 8 }}>
      <div className="skeleton" style={{ width: 40, height: 16 }} />
      <div className="skeleton" style={{ flex: 1, height: 16 }} />
    </div>
  );
}
