"""Deterministic resolvers over a fact's value timeline.

A timeline is the ordered list of values a fact has taken, oldest first,
already deduplicated in first-seen order. Every operator is pure Python:
no LLM judgment happens here, which is the entire point.
"""
from __future__ import annotations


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
    timeline = build_timeline(candidates)
    return OPERATORS.get(operator, current)(timeline)
