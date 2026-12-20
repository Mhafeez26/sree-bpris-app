from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import models, scoring
from ..database import get_db
from ..deps import current_user, get_profile, need_sector, sector_questions

router = APIRouter()


@router.post("/profile/submit")  # SREE-5 submit, SREE-6 scoring
def submit(user=Depends(current_user), db: Session = Depends(get_db)):
    p = get_profile(db, user)
    need_sector(p)
    questions = sector_questions(db, p.sector)
    missing = [q.key for q in questions if q.key not in p.answers]
    if missing:
        raise HTTPException(422, f"Please answer all questions first ({len(missing)} left).")
    db.query(models.RiskScore).filter_by(user_id=user.id).delete()
    for q in questions:
        r = scoring.score_risk(q, p.answers[q.key])
        db.add(models.RiskScore(user_id=user.id, risk_key=q.key, rule_score=r["score"], level=r["level"],
                                severity=r["severity"], likelihood=r["likelihood"],
                                hiddenness=r["hiddenness"], reasons=r["reasons"],
                                rule_trace=r["trace"]))
    p.submitted = True
    db.commit()
    return {"scored": len(questions)}
