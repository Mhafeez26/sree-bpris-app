"""Rule engine v1.0 (SREE-6): fixed rules, no AI, same answers always give the same score."""
from .risk_library import LIKELIHOOD


def rule_score(s: int, l: int, h: int) -> int:
    """Rule = 100 x ((S x L x H)^(1/3) - 1) / 4, ratings 1 to 5 (SRS FR-21)."""
    for v in (s, l, h):
        if not isinstance(v, int) or not 1 <= v <= 5:
            raise ValueError("Ratings must be whole numbers from 1 to 5.")
    return round(100 * (((s * l * h) ** (1 / 3)) - 1) / 4)


def level_for(score: int) -> str:
    if score <= 25:
        return "Low"
    if score <= 50:
        return "Medium"
    if score <= 75:
        return "High"
    return "Critical"


def score_risk(cfg, answer):
    """cfg: a RiskConfig row. answer: 0, 1, 2 or 'dk'."""
    s = cfg.severity
    if answer == "dk":
        l, h = 3, 5  # unknown: assume a middle likelihood and mark the weak point as hidden
        said = 'You answered "I don\'t know", so we assumed a middle likelihood and marked it as hidden.'
    else:
        l, h = LIKELIHOOD[answer], 2
        said = f'You answered: "{cfg.options[answer]}".'
    score = rule_score(s, l, h)
    reasons = [
        said,
        f"Likelihood {l}/5 comes from your answer, severity {s}/5 is fixed for this kind of risk, "
        f"hiddenness {h}/5 shows how sure you were.",
        f"Rule score = 100 x ((S x L x H)^(1/3) - 1) / 4 = {score}.",
    ]
    level = level_for(score)
    trace = {  # SREE-13: standard rule trace, see docs/rule_trace_schema.json
        "schema_version": "1.0",
        "risk_key": cfg.key,
        "inputs": {"question_key": cfg.key, "answer_value": answer,
                   "answer_label": "I don't know" if answer == "dk" else cfg.options[answer]},
        "ratings": {"severity": s, "likelihood": l, "hiddenness": h},
        "formula": "100 x ((S x L x H)^(1/3) - 1) / 4",
        "rule_score": score,
        "level": level,
        "reasons": reasons,
    }
    return {"score": score, "level": level, "severity": s, "likelihood": l,
            "hiddenness": h, "reasons": reasons, "trace": trace}
