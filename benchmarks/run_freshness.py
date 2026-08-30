"""Reproduce the freshness paper's single-hop result with tempora's pipeline.

Forcing operator='current' makes tempora exactly the paper's recipe:
extract candidates, then deterministic newest-wins.
Published context: HippoRAG-v2 54%, Zep/Graphiti 7%; paper 78% (4o-mini) / 94.8% (4o).
"""
from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from common import make_retriever, substring_match
from data import SINGLE_HOP_6K, load_row

from tempora import extract, resolve
from tempora.llm_helpers import openai_compatible


def main(n: int = 100):
    llm = openai_compatible(os.environ["GROQ_API_KEY"],
                            model=os.environ.get("MODEL", "openai/gpt-oss-120b"))
    facts, questions, answers = load_row(SINGLE_HOP_6K)
    retrieve = make_retriever(facts)
    correct = 0
    for i, (q, gold) in enumerate(zip(questions[:n], answers[:n])):
        cands = extract(q, retrieve(q), llm)
        pred = resolve("current", cands)
        correct += substring_match(pred, gold)
        if i % 10 == 9:
            print(f"  {i+1}/{n} acc {correct/(i+1):.1%}", flush=True)
    print(f"FINAL single-hop n={n}: {correct/n:.1%}")
    json.dump({"n": n, "accuracy": correct / n},
              open(os.path.join(os.path.dirname(__file__), "results", "freshness_sh.json"), "w"))


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 100)
