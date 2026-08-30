"""Shared pieces for benchmark runs: retrieval and scoring."""
from __future__ import annotations

from rank_bm25 import BM25Okapi


def make_retriever(facts, k: int = 20):
    corpus = [t for _, t in facts]
    bm25 = BM25Okapi([c.lower().split() for c in corpus])

    def retrieve(question: str):
        scores = bm25.get_scores(question.lower().split())
        top = sorted(range(len(corpus)), key=lambda i: -scores[i])[:k]
        return [facts[i] for i in sorted(top)]

    return retrieve


def substring_match(pred: str, gold: list[str]) -> bool:
    p = pred.lower()
    return any(g.lower() in p for g in gold)


def ordered_match(pred: str, gold: list[str]) -> bool:
    """Every gold value present, in order (used for history questions)."""
    p, pos = pred.lower(), -1
    for g in gold:
        i = p.find(g.lower())
        if i < 0 or i < pos:
            return False
        pos = i
    return True
