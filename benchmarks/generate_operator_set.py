"""Build the operator test set from real MAB conflicts.

Facts that were updated (same statement, different tail, higher serial) give us a
known value-timeline, so gold answers for previous/count/history are computed
mechanically. No LLM writes any answer key.
"""
from __future__ import annotations

import json

from data import SINGLE_HOP_6K, load_row


def common_prefix_words(a: str, b: str) -> int:
    aw, bw = a.split(), b.split()
    n = 0
    while n < min(len(aw), len(bw)) and aw[n] == bw[n]:
        n += 1
    return n


def find_groups(facts):
    groups: dict[str, list] = {}
    for serial, text in facts:
        for key, members in groups.items():
            rep = members[0][1]
            cp = common_prefix_words(rep, text)
            if cp >= max(3, int(0.6 * min(len(rep.split()), len(text.split())))) and rep != text:
                members.append((serial, text))
                break
        else:
            groups[text] = [(serial, text)]
    return [sorted(v) for v in groups.values() if len(v) >= 2]


def main(limit: int = 40, out: str = "operator_set.json"):
    facts, _, _ = load_row(SINGLE_HOP_6K)
    items = []
    for group in find_groups(facts)[:limit]:
        texts = [t for _, t in group]
        n = min(common_prefix_words(texts[0], t) for t in texts[1:])
        subject = " ".join(texts[0].split()[:n]).rstrip(" .")
        hist = list(dict.fromkeys(" ".join(t.split()[n:]).rstrip(".") for _, t in group))
        if not subject or len(hist) < 2:
            continue
        items += [
            {"op": "current", "q": f'Complete with the current value: "{subject} ___"',
             "gold": [hist[-1]]},
            {"op": "previous", "q": f'Before the most recent update, what completed: "{subject} ___"?',
             "gold": [hist[-2]]},
            {"op": "count", "q": f'How many different values has this taken: "{subject} ___"?',
             "gold": [str(len(hist))]},
            {"op": "history", "q": f'List, in order, every value recorded for: "{subject} ___"',
             "gold": hist},
        ]
    json.dump(items, open(out, "w"), indent=1)
    print(f"wrote {len(items)} questions to {out}")


if __name__ == "__main__":
    main()
