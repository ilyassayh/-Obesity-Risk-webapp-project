from fastapi import APIRouter
from ..schemas import MetricsOut
from ..ml import metrics

router = APIRouter(tags=["model"])


@router.get("/metrics", response_model=MetricsOut)
def model_metrics():
    meta = metrics()
    return {
        "model_name": meta.get("model_name"),
        "trained_at": meta.get("trained_at"),
        "classes": meta.get("classes", []),
        "metrics": meta.get("metrics", {}),
    }
