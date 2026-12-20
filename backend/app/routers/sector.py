from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from .. import models, risk_library
from ..database import get_db
from ..deps import current_user, get_profile

router = APIRouter()


class SectorIn(BaseModel):
    sector: str


@router.get("/sectors")  # SREE-3
def list_sectors():
    return [{"key": k, "label": v} for k, v in risk_library.SECTORS.items()]


@router.put("/profile/sector")  # SREE-3
def set_sector(data: SectorIn, user=Depends(current_user), db: Session = Depends(get_db)):
    if data.sector not in risk_library.SECTORS:
        raise HTTPException(400, "Unknown sector.")
    p = get_profile(db, user)
    if p.sector != data.sector:  # a new sector means new questions: start clean
        p.answers = {}
        p.submitted = False
        db.query(models.RiskScore).filter_by(user_id=user.id).delete()
    p.sector = data.sector
    db.commit()
    return {"sector": p.sector}


@router.get("/profile")
def get_my_profile(user=Depends(current_user), db: Session = Depends(get_db)):
    p = get_profile(db, user)
    return {"email": user.email, "sector": p.sector, "submitted": p.submitted, "answers": p.answers}
