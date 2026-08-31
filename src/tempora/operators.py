"""Deterministic resolvers over a fact's value timeline.

A timeline is the ordered list of values a fact has taken, oldest first,
already deduplicated in first-seen order. Every operator is pure Python:
no LLM judgment happens here, which is the entire point.
"""
from __future__ import annotations

from datetime import date, datetime, timezone


def current(timeline: list[str]) -> str:
    """The latest value. This is the only operator prior work implements."""
    return timeline[-1] if timeline else ""


def previous(timeline: list[str]) -> str:
    """The value immediately before the latest update."""
    if len(timeline) >= 2:
        return timeline[-2]
    return timeline[-1] if timeline else ""


def count(timeline: list[str]) -> str:
    """How many distinct values the fact has taken."""
    return str(len(timeline))


def history(timeline: list[str]) -> str:
    """Every value the fact has taken, oldest first."""
    return ", ".join(timeline)


def _parse_date(value: object) -> datetime:
    """Parse an ISO date or datetime, normalizing dates to midnight."""
    if isinstance(value, datetime):
        return value.astimezone(timezone.utc).replace(tzinfo=None) if value.tzinfo else value
    if isinstance(value, date):
        return datetime.combine(value, datetime.min.time())
    text = str(value).strip()
    try:
        parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
        return parsed.astimezone(timezone.utc).replace(tzinfo=None) if parsed.tzinfo else parsed
    except ValueError:
        return datetime.combine(date.fromisoformat(text), datetime.min.time())


def as_of(target: str | date | datetime, candidates: list[dict]) -> str:
    """Return the value in effect on ``target`` from dated candidates.

    Candidates must contain ``date`` (an ISO date/datetime), ``id`` (used to
    break ties), and ``value``. Entries dated after the target or with invalid
    dates are ignored. An empty result is returned when no fact predates the
    target.
    """
    try:
        target_date = _parse_date(target)
    except (TypeError, ValueError):
        return ""

    eligible = []
    for candidate in candidates:
        try:
            fact_date = _parse_date(candidate["date"])
            if fact_date <= target_date:
                eligible.append((fact_date, int(candidate["id"]), str(candidate["value"])))
        except (KeyError, TypeError, ValueError):
            continue
    if not eligible:
        return ""
    return max(eligible)[2]


OPERATORS = {
    "current": current,
    "previous": previous,
    "count": count,
    "history": history,
}


def build_timeline(candidates: list[dict]) -> list[str]:
    """Order candidate facts by serial and dedupe values, keeping first occurrence.

    ``candidates`` are dicts with ``id`` (int-able ordering key) and ``value``.
    Ill-formed entries are dropped rather than crashing the resolver.
    """
    ordered = []
    for c in candidates:
        try:
            ordered.append((int(c["id"]), str(c["value"])))
        except (KeyError, TypeError, ValueError):
            continue
    ordered.sort(key=lambda t: t[0])
    return list(dict.fromkeys(v for _, v in ordered))


def resolve(operator: str, candidates: list[dict]) -> str:
    """Apply one deterministic operator to extracted candidate facts."""
    if operator.startswith("as-of(") and operator.endswith(")"):
        return as_of(operator[6:-1], candidates)
    timeline = build_timeline(candidates)
    return OPERATORS.get(operator, current)(timeline)
