from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.database import Base, engine, get_db
from app.models import User
from app.schemas import Registration
from app.inference import PredictionRequest, predict_features
from app.auth import passwords, DUMMY_HASH, unauthorized, issue_token, current_user

@asynccontextmanager
async def lifespan(app):
    Base.metadata.create_all(engine)
    yield

app = FastAPI(title="Data Science API", lifespan=lifespan)

@app.post("/register", status_code=201)
def register(data: Registration, db: Session = Depends(get_db)):
    user = User(username=data.username, password_hash=passwords.hash(data.password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Username already exists")
    return {"username": data.username}

@app.post("/token")
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.username == form.username))
    valid = passwords.verify(form.password, user.password_hash if user else DUMMY_HASH)
    if not valid or user is None:
        raise unauthorized()
    return {"access_token": issue_token(user), "token_type": "bearer"}

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/me")
def me(user: User = Depends(current_user)):
    return {"username": user.username}

@app.post("/predict")
def predict(request: PredictionRequest, user: User = Depends(current_user)):
    return predict_features(request)
