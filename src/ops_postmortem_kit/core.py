"""Incident logs to timelines, MTTD/MTTR stats, and Markdown postmortems."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import datetime

LINE = re.compile(
    r"^(?P<ts>\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}(?::\d{2})?)\s+(?P<level>[A-Z]+)?\s*(?P<msg>.*)$"
)
END_WORDS = ("resolved", "recovered", "mitigated", "closed", "restored")
STRONG_START_WORDS = ("alert", "firing", "detected")
START_WORDS = ("started", "began", "incident", *STRONG_START_WORDS)


@dataclass(frozen=True, slots=True)
class Event:
    timestamp: datetime
    level: str
    message: str

    def to_dict(self):
        return {
            "timestamp": self.timestamp.isoformat(),
            "level": self.level,
            "message": self.message,
        }


@dataclass
class Incident:
    title: str = "Incident"
    events: list = field(default_factory=list)

    @property
    def start(self):
        return self.events[0].timestamp if self.events else None

    @property
    def end(self):
        for event in reversed(self.events):
            if any(word in event.message.lower() for word in END_WORDS):
                return event.timestamp
        return self.events[-1].timestamp if self.events else None

    @property
    def detected_at(self):
        for words in (STRONG_START_WORDS, START_WORDS):
            for event in self.events:
                if any(word in event.message.lower() for word in words):
                    return event.timestamp
        return self.start

    def stats(self):
        start, detected, end = self.start, self.detected_at, self.end

        def minutes(a, b):
            return round((b - a).total_seconds() / 60, 2) if a and b else None

        return {
            "events": len(self.events),
            "start": start.isoformat() if start else None,
            "detected_at": detected.isoformat() if detected else None,
            "end": end.isoformat() if end else None,
            "mttd_minutes": minutes(start, detected),
            "mttr_minutes": minutes(start, end),
            "duration_minutes": minutes(start, end),
        }

    def to_markdown(self):
        stats = self.stats()
        lines = [f"# Postmortem: {self.title}", ""]
        lines.append("## Summary")
        lines.append("")
        lines.append(f"- Start: {stats['start']}")
        lines.append(f"- Detected: {stats['detected_at']}")
        lines.append(f"- Resolved: {stats['end']}")
        lines.append(f"- MTTD: {stats['mttd_minutes']} min | MTTR: {stats['mttr_minutes']} min")
        lines.append("")
        lines.append("## Timeline")
        lines.append("")
        lines.append("| Time | Level | Event |")
        lines.append("|---|---|---|")
        for event in self.events:
            message = event.message.replace("|", "\\|")
            lines.append(f"| {event.timestamp.isoformat()} | {event.level} | {message} |")
        lines.append("")
        return "\n".join(lines)


def _parse_ts(raw):
    text = raw.strip().replace(" ", "T")
    for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%dT%H:%M"):
        try:
            return datetime.strptime(text, fmt)
        except ValueError:
            continue
    raise ValueError(f"unparsable timestamp: {raw}")


def parse_log(text, title="Incident"):
    incident = Incident(title=str(title))
    for line in str(text).splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        match = LINE.match(stripped)
        if not match:
            continue
        incident.events.append(
            Event(
                _parse_ts(match.group("ts")),
                (match.group("level") or "").upper(),
                match.group("msg").strip(),
            )
        )
    incident.events.sort(key=lambda e: e.timestamp)
    return incident


def build_report(text, title="Incident"):
    incident = parse_log(text, title=title)
    return {
        "stats": incident.stats(),
        "markdown": incident.to_markdown(),
        "events": [e.to_dict() for e in incident.events],
    }
