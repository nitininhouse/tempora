"""Load the MemoryAgentBench FactConsolidation dataset (HuggingFace: ai-hyz/MemoryAgentBench).

Rows 0-3: multi-hop at 6k/32k/64k/262k context. Rows 4-7: single-hop, same sizes.
Facts are serial-numbered lines; a conflicting update repeats a fact with a higher serial.
"""
from __future__ import annotations

import re

import pandas as pd
from huggingface_hub import hf_hub_download

REPO = "ai-hyz/MemoryAgentBench"
FILE = "data/Conflict_Resolution-00000-of-00001.parquet"

SINGLE_HOP_6K = 4
MULTI_HOP_6K = 0


def load_row(row_idx: int):
    path = hf_hub_download(REPO, FILE, repo_type="dataset")
    row = pd.read_parquet(path).iloc[row_idx]
    facts = [(int(n), t) for n, t in re.findall(r"^(\d+)\. (.+)$", row["context"], re.M)]
    return facts, list(row["questions"]), [list(a) for a in row["answers"]]
