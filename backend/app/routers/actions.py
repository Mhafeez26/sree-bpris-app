from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import models
from ..database import get_db
from ..deps import current_user

router = APIRouter()
SHOW_LEVELS = ("Medium", "High", "Critical")


def steps_for(db, key):
    rows = db.query(models.ActionStep).filter_by(risk_key=key).order_by(models.ActionStep.step_no).all()
    return [r.text for r in rows]


@router.get("/risks/{key}/actions")  # SREE-9
def risk_actions(key: str, user=Depends(current_user), db: Session = Depends(get_db)):
    s = db.query(models.RiskScore).filter_by(user_id=user.id, risk_key=key).first()
    if not s:
        raise HTTPException(404, "Risk not found.")
    if s.level not in SHOW_LEVELS:
        return {"key": key, "level": s.level, "steps": [],
                "message": "Action steps are shown for Medium risks and above."}
    return {"key": key, "level": s.level, "steps": steps_for(db, key)}


@router.get("/actions")  # SREE-9
def all_actions(user=Depends(current_user), db: Session = Depends(get_db)):
    rows = (db.query(models.RiskScore, models.RiskConfig)
            .join(models.RiskConfig, models.RiskConfig.key == models.RiskScore.risk_key)
            .filter(models.RiskScore.user_id == user.id, models.RiskScore.level.in_(SHOW_LEVELS))
            .order_by(models.RiskScore.rule_score.desc()).all())
    return {"actions": [{"key": c.key, "name": c.name, "level": s.level, "score": s.rule_score,
                         "steps": steps_for(db, c.key)} for s, c in rows]}
