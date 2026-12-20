from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session
from . import models, security
from .database import engine, get_db

models.Base.metadata.create_all(bind=engine)
app = FastAPI(title="BPRIS API")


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
