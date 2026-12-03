import os
from datetime import datetime, timedelta, timezone
import jwt
from dotenv import load_dotenv
from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pwdlib import PasswordHash

load_dotenv()
SECRET = os.environ["JWT_SECRET"]
USERNAME = os.environ["APP_USERNAME"]
PASSWORD_HASH = os.environ["APP_PASSWORD_HASH"]
if len(SECRET.encode()) < 32 or not USERNAME or not PASSWORD_HASH.startswith("$argon2id$"):
    raise RuntimeError("Configure a strong JWT secret and Argon2id password hash")
passwords = PasswordHash.recommended()
app = FastAPI(title="Data Science API")
bearer = OAuth2PasswordBearer(tokenUrl="token")

def unauthorized():
    return HTTPException(401, "Invalid credentials or token", headers={"WWW-Authenticate": "Bearer"})

@app.post("/token")
def login(form: OAuth2PasswordRequestForm = Depends()):
    valid = passwords.verify(form.password, PASSWORD_HASH)
    if not valid or form.username != USERNAME:
        raise unauthorized()
    now = datetime.now(timezone.utc)
    token = jwt.encode({"sub": USERNAME, "iat": now, "exp": now + timedelta(minutes=15), "iss": "datascience", "aud": "datascience-api"}, SECRET, algorithm="HS256")
    return {"access_token": token, "token_type": "bearer"}

def current_user(token: str = Depends(bearer)):
    try:
        claims = jwt.decode(token, SECRET, algorithms=["HS256"], issuer="datascience", audience="datascience-api", options={"require": ["sub", "iat", "exp", "iss", "aud"]})
        if claims["sub"] != USERNAME:
            raise unauthorized()
        return claims["sub"]
    except jwt.InvalidTokenError:
        raise unauthorized()

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/me")
def me(user: str = Depends(current_user)):
    return {"username": user}

@app.post("/predict")
def predict(user: str = Depends(current_user)):
    raise HTTPException(501, "Model not configured yet")
