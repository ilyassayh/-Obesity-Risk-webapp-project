# app/deps.py
from datetime import datetime, timezone
from typing import Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from sqlalchemy.orm import Session

from .database import get_db
from .models import User
from .settings import settings

# IMPORTANT: tokenUrl must match your /auth/login form endpoint
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

class TokenData:
    def __init__(self, sub: Optional[str] = None, role: Optional[str] = None, exp: Optional[int] = None):
        self.sub = sub
        self.role = role
        self.exp = exp

def decode_token(token: str) -> TokenData:
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALG])
        sub: str = payload.get("sub")
        role: str = payload.get("role")
        exp: int = payload.get("exp")
        if sub is None:
            raise JWTError("Missing sub")
        # Optional: check expiry (jose will raise if 'exp' invalid, but double-check)
        if exp is not None:
            now = datetime.now(timezone.utc).timestamp()
            if now > float(exp):
                raise JWTError("Token expired")
        return TokenData(sub=sub, role=role, exp=exp)
    except JWTError:
        # hide exact reason
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    data = decode_token(token)
    user = db.query(User).filter(User.username == data.sub).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    return user

def get_current_admin(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin privileges required")
    return current_user
