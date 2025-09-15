from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from typing import List, Optional, Literal
from pydantic import BaseModel, EmailStr, Field
from pathlib import Path
import json

from ..database import get_db
from ..models import User, Prediction
from ..deps import get_current_admin
from ..utils import hash_password
from ..settings import settings

router = APIRouter(prefix="/admin", tags=["admin"])


# ---------- Helpers ----------
def _load_metadata_safe() -> dict:
    """Read model/metadata.json if available; return {} otherwise."""
    try:
        meta_path = Path(settings.MODEL_DIR) / "metadata.json"
        if meta_path.exists():
            with open(meta_path, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception:
        pass
    return {}


# ---------- Schemas ----------
class UserOut(BaseModel):
    id: int
    username: str
    email: EmailStr
    role: Literal["user", "admin"]

    class Config:
        from_attributes = True  # pydantic v2


class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=128)
    role: Literal["user", "admin"] = "user"


class UserRoleUpdate(BaseModel):
    role: Literal["user", "admin"]


class UserPasswordReset(BaseModel):
    new_password: str = Field(..., min_length=6, max_length=128)


class AdminStats(BaseModel):
    total_users: int
    total_predictions: int
    last_prediction_at: Optional[str] = None
    model_name: Optional[str] = None
    classes_count: Optional[int] = None


class PredictionOut(BaseModel):
    id: int
    user_id: int
    username: str
    predicted_class: str
    probabilities: dict
    inputs: dict
    created_at: str

    class Config:
        from_attributes = True


# ---------- Users ----------
@router.get("/users", response_model=List[UserOut])
def list_users(db: Session = Depends(get_db), _: User = Depends(get_current_admin)):
    users = db.query(User).order_by(User.id.asc()).all()
    return users


@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_admin)):
    u = db.get(User, user_id)
    if not u:
        raise HTTPException(status_code=404, detail="User not found")
    # cascade delete predictions for that user
    db.query(Prediction).filter(Prediction.user_id == user_id).delete()
    db.delete(u)
    db.commit()
    return


@router.post("/users", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def create_user(payload: UserCreate, db: Session = Depends(get_db), _: User = Depends(get_current_admin)):
    if db.query(User).filter(User.username == payload.username).first():
        raise HTTPException(status_code=409, detail="Username already exists")
    if db.query(User).filter(User.email == payload.email).first():
        raise HTTPException(status_code=409, detail="Email already exists")
    u = User(
        username=payload.username,
        email=payload.email,
        password_hash=hash_password(payload.password),
        role=payload.role,
    )
    db.add(u)
    db.commit()
    db.refresh(u)
    return u


@router.patch("/users/{user_id}/role", response_model=UserOut)
def update_user_role(user_id: int, payload: UserRoleUpdate, db: Session = Depends(get_db), _: User = Depends(get_current_admin)):
    u = db.get(User, user_id)
    if not u:
        raise HTTPException(status_code=404, detail="User not found")
    u.role = payload.role
    db.add(u)
    db.commit()
    db.refresh(u)
    return u


@router.post("/users/{user_id}/reset_password", status_code=status.HTTP_204_NO_CONTENT)
def reset_user_password(user_id: int, payload: UserPasswordReset, db: Session = Depends(get_db), _: User = Depends(get_current_admin)):
    u = db.get(User, user_id)
    if not u:
        raise HTTPException(status_code=404, detail="User not found")
    u.password_hash = hash_password(payload.new_password)
    db.add(u)
    db.commit()
    return


# ---------- Predictions (admin-wide) ----------
@router.get("/predictions", response_model=List[PredictionOut])
def list_predictions_admin(
    user_id: Optional[int] = Query(None, description="Filter by user id"),
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    q = db.query(Prediction, User.username).join(User, Prediction.user_id == User.id)
    if user_id is not None:
        q = q.filter(Prediction.user_id == user_id)
    q = q.order_by(Prediction.created_at.desc()).offset(offset).limit(limit)
    rows = q.all()

    out = []
    for pred, username in rows:
        out.append(PredictionOut(
            id=pred.id,
            user_id=pred.user_id,
            username=username,
            predicted_class=pred.predicted_class,
            probabilities=pred.probabilities or {},
            inputs=pred.inputs or {},
            created_at=pred.created_at.isoformat() if pred.created_at else None,
        ))
    return out


@router.delete("/predictions/{prediction_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_prediction_admin(prediction_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_admin)):
    p = db.get(Prediction, prediction_id)
    if not p:
        raise HTTPException(status_code=404, detail="Prediction not found")
    db.delete(p)
    db.commit()
    return


# ---------- Platform stats ----------
@router.get("/stats", response_model=AdminStats)
def platform_stats(db: Session = Depends(get_db), _: User = Depends(get_current_admin)):
    total_users = db.query(User).count()
    total_predictions = db.query(Prediction).count()
    last_pred = db.query(Prediction).order_by(Prediction.created_at.desc()).first()

    meta = _load_metadata_safe()
    model_name = meta.get("model_name")
    classes = meta.get("classes") or []
    classes_count = len(classes) if classes else None

    return AdminStats(
        total_users=total_users,
        total_predictions=total_predictions,
        last_prediction_at=last_pred.created_at.isoformat() if last_pred and last_pred.created_at else None,
        model_name=model_name,
        classes_count=classes_count,
    )
