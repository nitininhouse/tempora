"""Minimal end-to-end example. Needs GROQ_API_KEY (or edit base_url for any
OpenAI-compatible endpoint)."""
import os

from tempora import answer
from tempora.llm_helpers import openai_compatible

llm = openai_compatible(api_key=os.environ["GROQ_API_KEY"])

facts = [
    (0, "User lives in Delhi."),
    (41, "User lives in Bangalore."),
    (306, "User lives in Mumbai."),
]

for q in [
    "Where does the user live?",
    "Where did the user live before Mumbai?",
    "How many cities has the user lived in?",
    "List every city the user has lived in.",
]:
    out = answer(q, facts, llm)
    print(f"{out['operator']:9} | {q}\n          -> {out['answer']}\n")
