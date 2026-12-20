from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import or_
from sqlalchemy.orm import Session
from .. import models, risk_library
from ..database import get_db
from ..deps import admin_user, current_user, get_profile

router = APIRouter()


class EventIn(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    description: str = Field(min_length=3, max_length=2000)
    sector: Optional[str] = None  # empty = all sectors


def out(e):
    return {"id": e.id, "title": e.title, "description": e.description,
            "sector": e.sector, "created_at": e.created_at.isoformat()}


@router.post("/admin/events", status_code=201)  # SREE-10
def add_event(data: EventIn, admin=Depends(admin_user), db: Session = Depends(get_db)):
    sector = data.sector or None
    if sector and sector not in risk_library.SECTORS:
        raise HTTPException(400, "Unknown sector.")
    e = models.WorldEvent(title=data.title, description=data.description, sector=sector, created_by=admin.id)
    db.add(e)
    db.commit()
    return out(e)


@router.get("/admin/events")  # SREE-10
def admin_list(admin=Depends(admin_user), db: Session = Depends(get_db)):
    return {"events": [out(e) for e in db.query(models.WorldEvent).order_by(models.WorldEvent.id.desc())]}


@router.get("/events")  # SREE-10: owners see events for their sector and for all sectors
def owner_events(user=Depends(current_user), db: Session = Depends(get_db)):
    p = get_profile(db, user)
    q = db.query(models.WorldEvent).filter(
        or_(models.WorldEvent.sector.is_(None), models.WorldEvent.sector == p.sector))
    return {"events": [out(e) for e in q.order_by(models.WorldEvent.id.desc())]}
