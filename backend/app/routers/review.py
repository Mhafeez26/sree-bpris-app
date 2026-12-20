from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from ..deps import current_user, get_profile, need_sector, sector_questions

router = APIRouter()


def answer_label(q, val):
    if val is None:
        return None
    return "I don't know" if val == "dk" else q.options[val]


@router.get("/profile/review")  # SREE-5
def review(user=Depends(current_user), db: Session = Depends(get_db)):
    p = get_profile(db, user)
    need_sector(p)
    items = []
    for q in sector_questions(db, p.sector):
        val = p.answers.get(q.key)
        items.append({"key": q.key, "category": q.category, "question": q.question,
                      "answer": answer_label(q, val), "answered": val is not None})
    missing = sum(1 for i in items if not i["answered"])
    return {"sector": p.sector, "items": items, "missing": missing, "submitted": p.submitted}
