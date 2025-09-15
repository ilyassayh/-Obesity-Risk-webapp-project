from typing import Dict, Any, List
from pydantic import BaseModel, EmailStr, Field, ConfigDict, conint, confloat
from enum import Enum


# -------- Enums matching dataset categories --------
class YesNo(str, Enum):
    Yes = "Yes"
    No = "No"


class Gender(str, Enum):
    Male = "Male"
    Female = "Female"


class CAECEnum(str, Enum):
    Always = "Always"
    Frequently = "Frequently"
    Sometimes = "Sometimes"
    No = "No"


class CALCEnum(str, Enum):
    Always = "Always"
    Frequently = "Frequently"
    Sometimes = "Sometimes"
    No = "No"


class MTRANS(str, Enum):
    Automobile = "Automobile"
    Motorbike = "Motorbike"
    Public_Transportation = "Public_Transportation"
    Walking = "Walking"
    Bike = "Bike"


# Base config for Pydantic v2
class AppBase(BaseModel):
    model_config = ConfigDict(from_attributes=True, protected_namespaces=())


# -------- Auth Schemas --------
class UserRegister(AppBase):
    username: str = Field(..., min_length=3, max_length=50, examples=["alice"])
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=128)


class UserLogin(AppBase):
    username: str
    password: str


class TokenResponse(AppBase):
    access_token: str
    token_type: str = "bearer"


class UserOut(AppBase):
    id: int
    username: str
    email: EmailStr
    role: str


# -------- Prediction Schemas (strict) --------
class FeaturesSchema(AppBase):
    """
    Strictly-typed schema for prediction inputs.
    Ranges reflect typical values in the dataset; adjust if your dataset differs.
    """
    Gender: Gender
    Age: conint(ge=10, le=120)
    Height: confloat(ge=1.2, le=2.3)
    Weight: confloat(ge=30, le=250)
    family_history_with_overweight: YesNo
    FAVC: YesNo
    FCVC: confloat(ge=1, le=3)
    NCP: conint(ge=1, le=4)
    CAEC: CAECEnum
    SMOKE: YesNo
    CH2O: confloat(ge=1, le=3)
    SCC: YesNo
    FAF: confloat(ge=0, le=3)
    TUE: confloat(ge=0, le=2)
    CALC: CALCEnum
    MTRANS: MTRANS


class PredictionResult(AppBase):
    predicted_class: str
    probabilities: Dict[str, float]


# -------- History & Pagination --------
class HistoryItem(AppBase):
    id: int
    predicted_class: str
    probabilities: Dict[str, float]
    inputs: Dict[str, Any]
    created_at: str


class HistoryQuery(AppBase):
    limit: conint(ge=1, le=500) = 100
    offset: conint(ge=0) = 0


# -------- Metrics --------
class MetricsOut(AppBase):
    model_name: str
    trained_at: str
    classes: List[str]
    metrics: Dict[str, Any]
