"""The two LLM jobs. Both are understanding tasks, never bookkeeping."""

ROUTE_SYSTEM = """Classify what a memory question is asking for. Reply with one label:
- current: the present or latest value
- previous: the value before the latest update
- count: how many distinct values there have been
- history: the full list of values over time
- as-of(date): the value in effect on a supplied ISO date
Return JSON: {"op": "<label>"}"""

EXTRACT_SYSTEM = """You are given a question and a numbered list of facts retrieved from memory.
Some facts contradict each other because they were updated over time.
Your ONLY job: identify every fact relevant to the question's subject.
Do NOT judge which fact is newer. Return ALL relevant facts, even contradictory ones.
Return JSON: {"candidates": [{"id": <fact number>, "date": "<ISO date>", "value": "<the value this fact states>"}]}
If nothing is relevant, return {"candidates": []}."""
