import os
from datetime import datetime, timedelta, timezone
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from pwdlib import PasswordHash
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User

SECRET = os.environ["JWT_SECRET"]
if len(SECRET.encode()) < 32:
    raise RuntimeError("Configure a strong JWT secret")
passwords = PasswordHash.recommended()
DUMMY_HASH = passwords.hash("unused dummy password")
bearer = OAuth2PasswordBearer(tokenUrl="token")

def unauthorized():
    return HTTPException(401, "Invalid credentials or token", headers={"WWW-Authenticate": "Bearer"})

def issue_token(user):
    now = datetime.now(timezone.utc)
    return jwt.encode({"sub": str(user.id), "iat": now, "exp": now + timedelta(minutes=15), "iss": "datascience", "aud": "datascience-api"}, SECRET, algorithm="HS256")

def current_user(token: str = Depends(bearer), db: Session = Depends(get_db)):
    try:
        claims = jwt.decode(token, SECRET, algorithms=["HS256"], issuer="datascience", audience="datascience-api", options={"require": ["sub", "iat", "exp", "iss", "aud"]})
        user = db.get(User, int(claims["sub"]))
    except (jwt.InvalidTokenError, ValueError):
        raise unauthorized()
    if user is None:
        raise unauthorized()
    return user
