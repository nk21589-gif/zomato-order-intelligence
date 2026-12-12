"""FastAPI service: ETA and cancellation-risk predictions from the saved Part B models."""
import json
from typing import Literal

import joblib
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(title="Zomato order intelligence")
ETA_MODEL = joblib.load("models/eta_pipeline.joblib")
CANCEL_MODEL = joblib.load("models/cancel_pipeline.joblib")
THRESHOLD = json.load(open("models/cancel_threshold.json"))["threshold"]


class OrderIn(BaseModel):
    order_ts: str = Field(examples=["2026-03-05 20:15"])
    restaurant_id: int = Field(ge=1, le=240)
    city: Literal["Bengaluru", "Mumbai", "Delhi", "Hyderabad", "Pune"]
    items: int = Field(ge=1, le=60)
    order_value_inr: float = Field(gt=0)
    distance_km: float = Field(ge=0)
    rider_load: float = Field(ge=0)
    weather: Literal["clear", "rain", "heavy_rain"]
    payment_mode: Literal["upi", "card", "cod", "wallet"]
    promo_used: int = Field(ge=0, le=1)


def _frame(order: OrderIn) -> pd.DataFrame:
    return pd.DataFrame([order.model_dump()])


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict/eta")
def predict_eta(order: OrderIn):
    minutes = float(ETA_MODEL.predict(_frame(order))[0])
    return {"eta_minutes": round(minutes, 1)}


@app.post("/predict/cancel-risk")
def predict_cancel(order: OrderIn):
    prob = float(CANCEL_MODEL.predict_proba(_frame(order))[0, 1])
    return {"probability": round(prob, 4), "flag": prob >= THRESHOLD, "threshold": THRESHOLD}