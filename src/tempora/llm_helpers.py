"""Optional ready-made LLM callable for any OpenAI-compatible endpoint.

Kept out of core on purpose: tempora itself never imports this.
"""
from __future__ import annotations

import json
import re
import time
import urllib.error
import urllib.request


def openai_compatible(
    api_key: str,
    base_url: str = "https://api.groq.com/openai/v1",
    model: str = "openai/gpt-oss-120b",
    max_tokens: int = 600,
    retries: int = 5,
):
    """Return an ``llm(system, user) -> str`` callable with 429 backoff."""

    def llm(system: str, user: str) -> str:
        body = {
            "model": model,
            "max_tokens": max_tokens,
            "temperature": 0,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        }
        if "gpt-oss" in model or "qwen3" in model:
            body["reasoning_effort"] = "low"
        req = urllib.request.Request(
            base_url.rstrip("/") + "/chat/completions",
            data=json.dumps(body).encode(),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}",
                "User-Agent": "tempora/0.1",
            },
        )
        for attempt in range(retries + 1):
            try:
                with urllib.request.urlopen(req, timeout=120) as r:
                    return json.load(r)["choices"][0]["message"]["content"]
            except urllib.error.HTTPError as e:
                detail = e.read().decode(errors="replace")
                if e.code in (429, 500, 502, 503) and attempt < retries:
                    m = re.search(r"try again in ([\d.]+)s", detail)
                    time.sleep(min(float(m.group(1)) + 0.5 if m else 2**attempt, 60))
                    continue
                raise RuntimeError(f"HTTP {e.code}: {detail[:200]}") from None
        raise RuntimeError("unreachable")

    return llm
