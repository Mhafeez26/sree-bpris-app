from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from .. import models
from ..database import get_db
from ..deps import current_user

router = APIRouter()
LEVEL_ORDER = {"Critical": 0, "High": 1, "Medium": 2, "Low": 3}


@router.get("/risks")  # SREE-7
def list_risks(user=Depends(current_user), db: Session = Depends(get_db)):
    rows = (db.query(models.RiskScore, models.RiskConfig)
            .join(models.RiskConfig, models.RiskConfig.key == models.RiskScore.risk_key)
            .filter(models.RiskScore.user_id == user.id).all())
    risks = [{"key": c.key, "name": c.name, "category": c.category,
              "score": s.rule_score, "level": s.level} for s, c in rows]
    risks.sort(key=lambda r: (-r["score"], LEVEL_ORDER[r["level"]]))
    return {"risks": risks}
