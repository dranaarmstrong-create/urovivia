"""RFC 5545 (.ics) preventive prostate & urinary screening reminder generator (zero-storage, privacy-first)."""

from datetime import datetime, timedelta, timezone
from typing import List, Tuple
import uuid

from app.models import IntakeProfile, RiskAssessment


def _ics_escape(text: str) -> str:
    return (
        text.replace("\\", "\\\\")
        .replace(";", "\\;")
        .replace(",", "\\,")
        .replace("\n", "\\n")
    )


def _format_ics_date(dt: datetime) -> str:
    return dt.strftime("%Y%m%d")


def _format_ics_timestamp(dt: datetime) -> str:
    return dt.strftime("%Y%m%dT%H%M%SZ")


def build_screening_ics(profile: IntakeProfile, risk: RiskAssessment | None = None) -> str:
    """Generate a personalized RFC 5545 .ics calendar file for prostate & urinary health reminders."""
    now = datetime.now(timezone.utc)
    dtstamp = _format_ics_timestamp(now)
    age = profile.age

    events: List[Tuple[str, int, str]] = []

    if risk and risk.recommend_doctor_visit:
        days = 7 if risk.urgent_evaluation_advised else 14
        events.append((
            "UroVivia Reminder: Schedule GP / Urology Check-In",
            days,
            "Follow up with a healthcare professional or urologist to discuss the urinary or prostate symptoms/risk factors noted in your UroVivia awareness check. Remember: UroVivia provides awareness only, not a diagnosis.",
        ))

    if age is None or age >= 45 or profile.higher_risk_ancestry or profile.family_history:
        events.append((
            "UroVivia Reminder: PSA Screening Discussion with Doctor",
            30,
            "Review your prostate health and whether a PSA blood test is right for you based on your age (typically 50–69, or 40–45 with family history/higher risk).",
        ))

    if profile.symptoms or profile.history_of_bph_or_uti:
        events.append((
            "UroVivia Reminder: Review Urinary Symptom / Bladder Diary",
            21,
            "Check in on your urinary symptoms (nighttime frequency, stream strength, urgency, or discomfort) and note any changes to share at your appointment.",
        ))

    events.append((
        "UroVivia Annual Prostate & Urinary Preventive Health Check-In",
        365,
        "Annual reminder to review prostate, bladder, and urinary tract preventive health awareness with your doctor. Visit https://urovivia.com anytime.",
    ))

    lines: List[str] = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//UroVivia//Prostate and Urinary Health Awareness//EN",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        "X-WR-CALNAME:UroVivia Preventive Screening Reminders",
    ]

    for title, offset_days, description in events:
        start_dt = now + timedelta(days=offset_days)
        end_dt = start_dt + timedelta(days=1)
        uid = f"{uuid.uuid4().hex}@urovivia.com"
        lines.extend([
            "BEGIN:VEVENT",
            f"UID:{uid}",
            f"DTSTAMP:{dtstamp}",
            f"DTSTART;VALUE=DATE:{_format_ics_date(start_dt)}",
            f"DTEND;VALUE=DATE:{_format_ics_date(end_dt)}",
            f"SUMMARY:{_ics_escape(title)}",
            f"DESCRIPTION:{_ics_escape(description)}",
            "URL:https://urovivia.com",
            "END:VEVENT",
        ])

    lines.append("END:VCALENDAR")
    return "\r\n".join(lines) + "\r\n"
