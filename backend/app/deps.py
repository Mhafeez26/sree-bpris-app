import os
import jwt
from fastapi import Depends, Header, HTTPException
from sqlalchemy.orm import Session
from . import models, security, risk_library
from .database import get_db


def current_user(authorization: str = Header(default=""), db: Session = Depends(get_db)):
    if not authorization.lower().startswith("bearer "):
        raise HTTPException(401, "Please log in.")
    try:
        payload = jwt.decode(authorization[7:], security.JWT_SECRET, algorithms=["HS256"])
    except jwt.PyJWTError:
        raise HTTPException(401, "Your session ended. Please log in again.")
    user = db.get(models.User, int(payload["sub"]))
    if not user:
        raise HTTPException(401, "Please log in.")
    return user


def admin_user(user=Depends(current_user)):
    admins = {e.strip().lower() for e in os.getenv("ADMIN_EMAILS", "").split(",") if e.strip()}
    if user.email not in admins:
        raise HTTPException(403, "Only admins can do this.")
    return user


def get_profile(db: Session, user):
    p = db.query(models.BusinessProfile).filter_by(user_id=user.id).first()
    if not p:
        p = models.BusinessProfile(user_id=user.id, answers={})
        db.add(p)
        db.commit()
        db.refresh(p)
    return p


def sector_questions(db: Session, sector: str):
    """The 14 risk questions for a sector, ordered by category."""
    rows = db.query(models.RiskConfig).filter(models.RiskConfig.scope.in_(["universal", sector])).all()
    order = {c: i for i, c in enumerate(risk_library.CATEGORIES)}
    return sorted(rows, key=lambda r: (order.get(r.category, 99), r.sort))


def need_sector(profile):
    if not profile.sector:
        raise HTTPException(409, "Please choose your sector first.")
