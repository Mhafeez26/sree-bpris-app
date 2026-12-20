from pathlib import Path
from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session
from . import models, security, lockout, seed
from .database import engine, get_db, SessionLocal
from .routers import sector, questionnaire, review, results, dashboard, risk_detail, actions, events

models.Base.metadata.create_all(bind=engine)
with SessionLocal() as _db:
    seed.seed_library(_db)

STATIC = Path(__file__).resolve().parent.parent / "static"
app = FastAPI(title="BPRIS API")
app.include_router(sector.router)
app.include_router(questionnaire.router)
app.include_router(review.router)
app.include_router(results.router)
app.include_router(dashboard.router)
app.include_router(risk_detail.router)
app.include_router(actions.router)
app.include_router(events.router)


class Credentials(BaseModel):
    email: EmailStr
    password: str


@app.post("/auth/register", status_code=201)  # SREE-1
def register(data: Credentials, db: Session = Depends(get_db)):
    err = security.check_password_rules(data.password)
    if err:
        raise HTTPException(400, err)
    email = data.email.lower()
    if db.query(models.User).filter_by(email=email).first():
        raise HTTPException(409, "This email is already registered.")
    user = models.User(email=email, password_hash=security.hash_password(data.password))
    db.add(user)
    db.commit()
    return {"id": user.id, "email": user.email}


@app.post("/auth/login")  # SREE-2, lock moved to the database by SREE-12
def login(data: Credentials, db: Session = Depends(get_db)):
    email = data.email.lower()
    user = db.query(models.User).filter_by(email=email).first()
    if user and lockout.is_locked(user, db):
        raise HTTPException(423, f"Account locked after too many wrong passwords. "
                                 f"Try again in {lockout.minutes_left(user)} minutes.")
    if not user or not security.verify_password(data.password, user.password_hash):
        if user:
            lockout.record_failure(user, db)
        raise HTTPException(401, "Wrong email or password.")
    lockout.reset(user, db)
    return {"access_token": security.make_token(user.id), "token_type": "bearer"}


@app.post("/auth/logout")  # SREE-2: sessions are tokens kept by the browser, so the client discards it
def logout():
    return {"ok": True}


app.mount("/static", StaticFiles(directory=STATIC), name="static")


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(STATIC / "index.html")
