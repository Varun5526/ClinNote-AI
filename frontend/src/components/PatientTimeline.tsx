"use client";
import { TimelineEvent } from "@/lib/api";

interface Props {
  events: TimelineEvent[];
}

export default function PatientTimeline({ events }: Props) {
  const sorted = [...events].sort(
    (a, b) => new Date(b.date).getTime() - new Date(a.date).getTime()
  );

  const typeClass = (type: string) => {
    switch (type.toLowerCase()) {
      case "initial": return "timeline-item__type--initial";
      case "emergency": return "timeline-item__type--emergency";
      default: return "timeline-item__type--follow-up";
    }
  };

  return (
    <div className="section-card">
      <div className="section-card__header">
        <span className="section-card__title">📋 Visit Timeline</span>
        <span className="section-card__icon">{events.length} visits</span>
      </div>

      <div className="timeline" style={{ maxHeight: 350, overflowY: "auto" }}>
        {sorted.map((event) => (
          <div key={event.id} className="timeline-item">
            <div className={`timeline-item__dot ${event.visit_type === "Emergency" ? "timeline-item__dot--emergency" : ""}`} />
            <div className="timeline-item__date">
              {new Date(event.date).toLocaleDateString("en-IN", {
                year: "numeric", month: "short", day: "numeric",
              })}
              <span className={`timeline-item__type ${typeClass(event.visit_type)}`}>
                {event.visit_type}
              </span>
            </div>
            <div className="timeline-item__reason">{event.reason}</div>
            {event.notes && (
              <div className="timeline-item__notes">{event.notes}</div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
