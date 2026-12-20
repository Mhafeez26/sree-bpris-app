"""AI Service module (SREE-14). The ONLY place that calls an LLM (SREE-14, later SREE-17 and SREE-18).

Rules from the SRS: only the data needed is sent, never the owner's name or contact (NFR-16);
keys come from server settings (NFR-14); retry up to 3 times and record errors (NFR-03).
The AI only suggests answers. It never saves them and never calculates a score.
"""
import json
import logging
import os
import re
import time
import httpx

log = logging.getLogger("bpris.ai")
API_URL = "https://api.anthropic.com/v1/messages"
MAX_DESCRIPTION = 2000


class AIUnavailable(Exception):
    """The AI service cannot answer now. The normal questionnaire still works."""


def _settings():
    return {
        "provider": os.getenv("AI_PROVIDER", "claude"),
        "key": os.getenv("ANTHROPIC_API_KEY", ""),
        "model": os.getenv("AI_MODEL", "claude-sonnet-5-5"),
    }


def build_prompt(description: str, questions) -> str:
    """Only the owner's text and the question list go out: no name, email or other account data."""
    lines = []
    for q in questions:
        opts = "; ".join(f"{i} = {o}" for i, o in enumerate(q.options))
        lines.append(f'- key "{q.key}": {q.question} Options: {opts}')
    return ("An owner described their business. For each question below, pick the option number the "
            "description clearly supports. Leave out any question the text does not answer. Do not guess.\n\n"
            "Questions:\n" + "\n".join(lines) + "\n\nOwner description:\n" + description +
            '\n\nReply with JSON only, no other text: {"answers": {"<key>": <option number>}}')


def _call_claude(prompt: str, cfg) -> str:
    headers = {"x-api-key": cfg["key"], "anthropic-version": "2023-06-01", "content-type": "application/json"}
    body = {"model": cfg["model"], "max_tokens": 1000,
            "messages": [{"role": "user", "content": prompt}]}
    last = None
    for attempt in range(3):  # NFR-03: retry up to 3 times
        try:
            r = httpx.post(API_URL, headers=headers, json=body, timeout=20)
            if r.status_code == 200:
                return "".join(b.get("text", "") for b in r.json().get("content", []) if b.get("type") == "text")
            last = f"HTTP {r.status_code}"
            if r.status_code not in (429, 500, 502, 503, 529):
                break  # a bad key or bad request will not fix itself by retrying
            wait = float(r.headers.get("retry-after", 2 ** attempt))
        except httpx.HTTPError as e:
            last, wait = type(e).__name__, 2 ** attempt
        time.sleep(min(wait, 5))
    log.error("AI call failed: %s", last)  # NFR-03: record the error
    raise AIUnavailable("The AI service is not available right now.")


def _call_mock(prompt: str, cfg) -> str:
    """Offline stand-in for demos and tests (AI_PROVIDER=mock). Keyword rules, no network."""
    text = prompt.split("Owner description:")[1].lower()
    answers = {}
    for m in re.finditer(r'- key "([a-z_]+)"', prompt):
        key = m.group(1)
        if key == "revenue_concentration" and "one client" in text:
            answers[key] = 2
        elif key == "supplier_dependency" and "one supplier" in text:
            answers[key] = 2
        elif key == "cash_flow_timing" and ("few weeks of cash" in text or "little cash" in text):
            answers[key] = 2
        elif key == "process_documentation" and "nothing is written" in text:
            answers[key] = 2
    return json.dumps({"answers": answers})


def call_llm(prompt: str) -> str:
    cfg = _settings()
    if cfg["provider"] == "mock":
        return _call_mock(prompt, cfg)
    if not cfg["key"]:
        raise AIUnavailable("The AI service is not set up.")
    return _call_claude(prompt, cfg)


def parse_and_validate(raw: str, questions) -> dict:
    """Keep only known questions with a valid option number. Bad JSON gives an empty result."""
    cleaned = re.sub(r"^```(?:json)?|```$", "", raw.strip(), flags=re.M).strip()
    try:
        data = json.loads(cleaned).get("answers", {})
    except (ValueError, AttributeError):
        return {}
    valid = {q.key: len(q.options) for q in questions}
    out = {}
    for key, val in (data.items() if isinstance(data, dict) else []):
        if key in valid and isinstance(val, int) and not isinstance(val, bool) and 0 <= val < valid[key]:
            out[key] = val
    return out


def suggest_answers(description: str, questions) -> dict:
    description = description.strip()
    if not description:
        raise ValueError("Please describe your business first.")
    if len(description) > MAX_DESCRIPTION:
        raise ValueError(f"Please keep it under {MAX_DESCRIPTION} characters.")
    raw = call_llm(build_prompt(description, questions))
    suggestions = parse_and_validate(raw, questions)
    if not suggestions:
        raise AIUnavailable("The AI could not read answers from that text. Please fill the form by hand.")
    return suggestions
