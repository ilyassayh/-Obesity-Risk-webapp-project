import json
from sqlalchemy.orm import Session
from .models import User, Prediction
from .utils import hash_password


def create_user(db: Session, username: str, email: str, password: str, role: str = "user") -> User:
    user = User(username=username, email=email, password_hash=hash_password(password), role=role)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def get_user_by_username(db: Session, username: str):
    return db.query(User).filter(User.username == username).first()


def save_prediction(db: Session, user_id: int, inputs: dict, predicted_class: str, probabilities: dict) -> Prediction:
    p = Prediction(
        user_id=user_id,
        inputs=json.dumps(inputs, ensure_ascii=False),
        predicted_class=predicted_class,
        probabilities=json.dumps(probabilities, ensure_ascii=False),
    )
    db.add(p)
    db.commit()
    db.refresh(p)
    return p
