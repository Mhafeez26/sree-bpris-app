from . import models
from .risk_library import RISKS


def seed_library(db):
    """Load the risk library into risk_config and action_steps (safe to run again)."""
    for i, r in enumerate(RISKS):
        row = db.get(models.RiskConfig, r["key"]) or models.RiskConfig(key=r["key"])
        row.name, row.scope, row.category = r["name"], r["scope"], r["category"]
        row.question, row.help_text = r["question"], r["help_text"]
        row.options, row.severity, row.sort = r["options"], r["severity"], i
        db.add(row)
        db.flush()
        db.query(models.ActionStep).filter_by(risk_key=r["key"]).delete()
        for n, text in enumerate(r["steps"], start=1):
            db.add(models.ActionStep(risk_key=r["key"], step_no=n, text=text))
    db.commit()
