"""tempora: route a temporal question to the right deterministic operator.

The caller supplies ``llm``: any callable ``(system: str, user: str) -> str``
returning a JSON string. tempora has no SDK dependency and no provider opinion.
"""
from __future__ import annotations

import json
from typing import Callable, Sequence

from .operators import OPERATORS, resolve as _resolve
from .prompts import EXTRACT_SYSTEM, ROUTE_SYSTEM

LLM = Callable[[str, str], str]


def _json(text: str) -> dict:
    text = text.strip()
    if text.startswith("```"):
        text = text.split("```")[1].removeprefix("json").strip()
    start, end = text.find("{"), text.rfind("}")
    return json.loads(text[start : end + 1])


def route(question: str, llm: LLM) -> str:
    """Classify the question into an operator name. Falls back to 'current'."""
    try:
        op = _json(llm(ROUTE_SYSTEM, question)).get("op", "current")
    except Exception:
        op = "current"
    return op if op in OPERATORS or (op.startswith("as-of(") and op.endswith(")")) else "current"


def extract(question: str, facts: Sequence[tuple[int, str]], llm: LLM) -> list[dict]:
    """Ask the LLM which facts are relevant. Returns [{'id': int, 'value': str}]."""
    listing = "\n".join(f"{n}. {t}" for n, t in facts)
    try:
        return _json(llm(EXTRACT_SYSTEM, f"Question: {question}\n\nFacts:\n{listing}")).get(
            "candidates", []
        )
    except Exception:
        return []


def answer(question: str, facts: Sequence[tuple[int, str]], llm: LLM) -> dict:
    """End to end: classify, extract, resolve deterministically.

    ``facts`` are (serial, text) pairs, serial ascending = newer.
    Returns {'answer', 'operator', 'candidates'} so callers can audit the path.
    """
    op = route(question, llm)
    cands = extract(question, facts, llm)
    return {"answer": _resolve(op, cands), "operator": op, "candidates": cands}
