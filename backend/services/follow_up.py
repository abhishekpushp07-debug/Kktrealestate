"""One definition of a follow-up's state, used by every surface (sales-leads, v3 Follow-ups, Home, lead page).

Overdue  = its scheduled date-time has passed.
Today    = later today (business day, company time zone).
Upcoming = after today.
A date-only follow-up ("2026-11-22") is due at the end of that business day."""

from datetime import UTC, datetime

from services import clock

CLOSED = ("Converted", "Lost")


def due_at(nf: str) -> datetime:
    if len(nf) <= 10:
        return datetime.fromisoformat(clock.day_end_utc(nf))
    d = datetime.fromisoformat(nf)
    return (d if d.tzinfo else d.replace(tzinfo=UTC)).astimezone(UTC)


def state(nf: str | None, now: datetime | None = None) -> str | None:
    if not nf:
        return None
    due = due_at(nf)
    if due < (now or clock.now()):
        return "Overdue"
    return "Today" if clock.day_of(due) == clock.today_iso() else "Upcoming"


def days_late(nf: str | None, now: datetime | None = None) -> int:
    return max(((now or clock.now()) - due_at(nf)).days, 0) if state(nf, now) == "Overdue" else 0


def due_by_today_query() -> dict:
    """Mongo filter for Overdue + Today (Home's "follow-ups due"): scheduled no later than the end of today."""
    return {"next_follow_up_at": {"$lte": clock.day_end_utc()}, "status": {"$nin": list(CLOSED)}}
