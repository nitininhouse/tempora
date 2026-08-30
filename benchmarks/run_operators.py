"""The headline experiment: newest-only baseline vs tempora's operator router.

Identical retrieval and extraction for both arms; the only difference is
whether the deterministic step knows more operations than max().
"""
from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from common import make_retriever, ordered_match, substring_match
from data import SINGLE_HOP_6K, load_row

from tempora import extract, resolve, route
from tempora.llm_helpers import openai_compatible


def score(pred, gold, op):
    return ordered_match(pred, gold) if op == "history" else substring_match(pred, gold)


def main(n: int | None = None):
    llm = openai_compatible(os.environ["GROQ_API_KEY"],
                            model=os.environ.get("MODEL", "openai/gpt-oss-120b"))
    facts, _, _ = load_row(SINGLE_HOP_6K)
    retrieve = make_retriever(facts)
    qs = json.load(open(os.path.join(os.path.dirname(__file__), "operator_set.json")))
    if n:
        qs = qs[:n]
    tallies: dict[str, dict] = {}
    for i, item in enumerate(qs):
        cands = extract(item["q"], retrieve(item["q"]), llm)
        op_pred = route(item["q"], llm)
        baseline = resolve("current", cands)
        ours = resolve(op_pred, cands)
        t = tallies.setdefault(item["op"], {"n": 0, "baseline": 0, "tempora": 0, "routed": 0})
        t["n"] += 1
        t["baseline"] += score(baseline, item["gold"], item["op"])
        t["tempora"] += score(ours, item["gold"], item["op"])
        t["routed"] += op_pred == item["op"]
        if i % 20 == 19:
            print(f"  {i+1}/{len(qs)}", flush=True)
    print(f"\n{'operator':10} {'n':>4} {'baseline':>9} {'tempora':>8} {'router':>7}")
    tb = tt = tn = 0
    for op, t in sorted(tallies.items()):
        print(f"{op:10} {t['n']:>4} {t['baseline']/t['n']:>8.0%} "
              f"{t['tempora']/t['n']:>7.0%} {t['routed']/t['n']:>6.0%}")
        tb += t["baseline"]; tt += t["tempora"]; tn += t["n"]
    print(f"{'TOTAL':10} {tn:>4} {tb/tn:>8.0%} {tt/tn:>7.0%}")
    json.dump(tallies, open(os.path.join(os.path.dirname(__file__), "results",
                                         "operator_results.json"), "w"), indent=1)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else None)
