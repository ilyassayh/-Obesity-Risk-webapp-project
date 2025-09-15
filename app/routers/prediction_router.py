from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
import json

from ..schemas import FeaturesSchema, PredictionResult, HistoryItem, HistoryQuery
from ..auth import get_current_user
from ..database import get_db
from ..models import Prediction
from ..crud import save_prediction
from ..ml import predict_one

router = APIRouter(tags=["prediction"])


@router.post("/predict", response_model=PredictionResult)
def predict(features: FeaturesSchema, db: Session = Depends(get_db), user=Depends(get_current_user)):
    feature_dict = features.model_dump()
    out = predict_one(feature_dict)
    save_prediction(
        db,
        user_id=user.id,
        inputs=feature_dict,
        predicted_class=out["predicted_class"],
        probabilities=out["probabilities"],
    )
    return out


@router.get("/history", response_model=list[HistoryItem])
def my_history(
    q: HistoryQuery = Depends(),
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    items = (
        db.query(Prediction)
        .filter(Prediction.user_id == user.id)
        .order_by(Prediction.created_at.desc())
        .offset(q.offset)
        .limit(q.limit)
        .all()
    )
    out = []
    for p in items:
        out.append(
            {
                "id": p.id,
                "predicted_class": p.predicted_class,
                "probabilities": json.loads(p.probabilities),
                "inputs": json.loads(p.inputs),
                "created_at": p.created_at.isoformat(),
            }
        )
    return out
