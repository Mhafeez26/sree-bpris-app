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
MAX_DESCRIPTION = 2000
PROVIDERS = {  # AI_PROVIDER: (setting that holds the key, default model)
    "claude": ("ANTHROPIC_API_KEY", "claude-sonnet-5-5"),
    "gemini": ("GEMINI_API_KEY", "gemini-3.1-flash-lite"),
}


class AIUnavailable(Exception):
    """The AI service cannot answer now. The normal questionnaire still works."""


def _settings():
    provider = os.getenv("AI_PROVIDER") or "claude"
    key_name, model = PROVIDERS.get(provider, ("", ""))
    return {"provider": provider, "key": os.getenv(key_name, ""), "model": os.getenv("AI_MODEL") or model}


def build_prompt(description: str, questions) -> str:
    """Only the owner's text and the question list go out: no name, email or other account data."""
    lines = []
    for q in questions:
        lines.append(f'- key "{q.key}": {q.question} Options: {" | ".join(q.options)}')
    return ("An owner described their business. For each question below, pick the option the "
            "description clearly supports. Leave out any question the text does not answer. Do not guess.\n\n"
            "Questions:\n" + "\n".join(lines) + "\n\nOwner description:\n" + description +
            # option text, not its number: in our trials the model mixed up numbers but never the text
            '\n\nReply with JSON only, no other text. Copy the option word for word: {"answers": {"<key>": "<option>"}}')


def _post(url: str, headers: dict, body: dict) -> dict:
    last = None
    for attempt in range(3):  # NFR-03: retry up to 3 times
        try:
            r = httpx.post(url, headers=headers, json=body, timeout=10)  # an answer normally takes 1 to 5 seconds
            if r.status_code == 200:
                return r.json()
            last = f"HTTP {r.status_code}"
            if r.status_code not in (429, 500, 502, 503, 529):
                break  # a bad key or bad request will not fix itself by retrying
            wait = float(r.headers.get("retry-after", 2 ** attempt))
        except httpx.HTTPError as e:
            last, wait = type(e).__name__, 2 ** attempt
        time.sleep(min(wait, 5))
    log.error("AI call failed: %s", last)  # NFR-03: record the error
    raise AIUnavailable("The AI service is not available right now.")


def _call_claude(prompt: str, cfg) -> str:
    data = _post("https://api.anthropic.com/v1/messages",
                 {"x-api-key": cfg["key"], "anthropic-version": "2023-06-01"},
                 {"model": cfg["model"], "max_tokens": 4000,  # the model's thinking counts here too
                  "output_config": {"effort": "low"},
                  "messages": [{"role": "user", "content": prompt}]})
    return "".join(b.get("text", "") for b in data.get("content", []) if b.get("type") == "text")


def _call_gemini(prompt: str, cfg) -> str:
    data = _post(f"https://generativelanguage.googleapis.com/v1beta/models/{cfg['model']}:generateContent",
                 {"x-goog-api-key": cfg["key"]},
                 {"contents": [{"parts": [{"text": prompt}]}],
                  "generationConfig": {"responseMimeType": "application/json"}})
    first = (data.get("candidates") or [{}])[0]  # a blocked prompt has no candidates
    return "".join(p.get("text", "") for p in first.get("content", {}).get("parts", []))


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
    return (_call_gemini if cfg["provider"] == "gemini" else _call_claude)(prompt, cfg)


def parse_and_validate(raw: str, questions) -> dict:
    """Keep only known questions with a valid option (its text or number). Bad JSON gives an empty result."""
    cleaned = re.sub(r"^```(?:json)?|```$", "", raw.strip(), flags=re.M).strip()
    try:
        data = json.loads(cleaned).get("answers", {})
    except (ValueError, AttributeError):
        return {}
    valid = {q.key: q.options for q in questions}
    out = {}
    for key, val in (data.items() if isinstance(data, dict) else []):
        options = valid.get(key, [])
        if isinstance(val, str) and val.strip() in options:
            val = options.index(val.strip())
        if isinstance(val, int) and not isinstance(val, bool) and 0 <= val < len(options):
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
