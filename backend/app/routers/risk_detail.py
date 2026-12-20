from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import models
from ..database import get_db
from ..deps import current_user

router = APIRouter()


@router.get("/risks/{key}")  # SREE-8
def risk_detail(key: str, user=Depends(current_user), db: Session = Depends(get_db)):
    s = db.query(models.RiskScore).filter_by(user_id=user.id, risk_key=key).first()
    if not s:
        raise HTTPException(404, "Risk not found.")
    c = db.get(models.RiskConfig, key)
    return {"key": key, "name": c.name, "category": c.category, "score": s.rule_score, "level": s.level,
            "severity": s.severity, "likelihood": s.likelihood, "hiddenness": s.hiddenness,
            "reasons": (s.rule_trace or {}).get("reasons", s.reasons)}  # same text as before, now from the trace
