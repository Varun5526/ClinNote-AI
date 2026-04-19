"""Timestamped audit trail logger for ClinNote Guardian pipeline."""

import hashlib
import json
from datetime import datetime
from app.schemas import AuditEntry


class AuditLogger:
    """Collects audit entries during a pipeline execution."""

    def __init__(self):
        self.entries: list[AuditEntry] = []
        self._timers: dict[str, datetime] = {}

    def start(self, agent: str, action: str):
        """Mark the start of a timed action."""
        key = f"{agent}:{action}"
        self._timers[key] = datetime.utcnow()

    def end(self, agent: str, action: str, details: str, data: dict | None = None):
        """Mark the end of a timed action and create an audit entry."""
        key = f"{agent}:{action}"
        start_time = self._timers.pop(key, datetime.utcnow())
        duration_ms = int((datetime.utcnow() - start_time).total_seconds() * 1000)

        data_hash = ""
        if data:
            data_str = json.dumps(data, sort_keys=True, default=str)
            data_hash = hashlib.sha256(data_str.encode()).hexdigest()[:16]

        entry = AuditEntry(
            timestamp=datetime.utcnow(),
            agent=agent,
            action=action,
            duration_ms=duration_ms,
            details=details,
            data_hash=data_hash
        )
        self.entries.append(entry)
        return entry

    def log(self, agent: str, action: str, details: str, duration_ms: int = 0):
        """Add a standalone audit entry without timing."""
        entry = AuditEntry(
            timestamp=datetime.utcnow(),
            agent=agent,
            action=action,
            duration_ms=duration_ms,
            details=details,
            data_hash=""
        )
        self.entries.append(entry)
        return entry

    def get_entries(self) -> list[AuditEntry]:
        return self.entries

    def to_list(self) -> list[dict]:
        return [e.model_dump() for e in self.entries]
