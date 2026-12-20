from typing import Dict, Union
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from .. import ai_service
from ..database import get_db
from ..deps import current_user, get_profile, need_sector, sector_questions

router = APIRouter()


class AnswersIn(BaseModel):
    answers: Dict[str, Union[int, str]]


@router.get("/questionnaire")  # SREE-4
def get_questionnaire(user=Depends(current_user), db: Session = Depends(get_db)):
    p = get_profile(db, user)
    need_sector(p)
    cats = {}
    for q in sector_questions(db, p.sector):
        cats.setdefault(q.category, []).append(
            {"key": q.key, "question": q.question, "help": q.help_text, "options": q.options})
    return {"sector": p.sector,
            "categories": [{"name": n, "questions": qs} for n, qs in cats.items()],
            "answers": p.answers}


@router.put("/profile/answers")  # SREE-4
def save_answers(data: AnswersIn, user=Depends(current_user), db: Session = Depends(get_db)):
    p = get_profile(db, user)
    need_sector(p)
    valid = {q.key: q for q in sector_questions(db, p.sector)}
    merged = dict(p.answers or {})
    for key, val in data.answers.items():
        q = valid.get(key)
        if not q:
            raise HTTPException(400, f"Unknown question: {key}")
        if not (val == "dk" or (isinstance(val, int) and 0 <= val < len(q.options))):
            raise HTTPException(400, f"Invalid answer for: {key}")
        merged[key] = val
    p.answers = merged
    p.submitted = False  # changed answers must be reviewed and submitted again
    db.commit()
    return {"saved": len(data.answers), "answered": len(merged), "total": len(valid)}


class DescriptionIn(BaseModel):
    description: str


@router.post("/profile/ai-fill")  # SREE-14: AI suggests answers; NOTHING is saved here
def ai_fill(data: DescriptionIn, user=Depends(current_user), db: Session = Depends(get_db)):
    p = get_profile(db, user)
    need_sector(p)
    try:
        suggestions = ai_service.suggest_answers(data.description, sector_questions(db, p.sector))
    except ValueError as e:
        raise HTTPException(400, str(e))
    except ai_service.AIUnavailable as e:
        raise HTTPException(503, f"{e} You can still answer the questions by hand.")
    return {"suggestions": suggestions, "count": len(suggestions)}
