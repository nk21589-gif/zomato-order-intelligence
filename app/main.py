"""FastAPI service: ETA and cancellation-risk predictions from the saved Part B models."""
import json
import time
from typing import Literal

import joblib
import pandas as pd
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from app.support import ask
from mlops.monitoring import MONITOR, model_version
from src.features import CAT_FEATURES, NUM_FEATURES

app = FastAPI(title="Zomato order intelligence")
ETA_MODEL = joblib.load("models/eta_pipeline.joblib")
CANCEL_MODEL = joblib.load("models/cancel_pipeline.joblib")
THRESHOLD = json.load(open("models/cancel_threshold.json"))["threshold"]
ETA_VERSION = model_version("models/eta_pipeline.joblib")
CANCEL_VERSION = model_version("models/cancel_pipeline.joblib")


@app.exception_handler(RequestValidationError)
async def _invalid(request, exc):
    MONITOR.error()
    return JSONResponse(status_code=422, content={"detail": "invalid order fields"})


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


@app.get("/")
def welcome():
    return {"message": "Zomato order intelligence API. See /docs for the interactive documentation."}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/info")
def info():
    return {
        "models": {
            "eta": {"file": "models/eta_pipeline.joblib", "name": "lasso regression (chosen by cross-validation)",
                    "version": ETA_VERSION},
            "cancel_risk": {"file": "models/cancel_pipeline.joblib", "name": "logistic regression",
                            "version": CANCEL_VERSION, "threshold": THRESHOLD},
        },
        "feature_lists": {"numeric": NUM_FEATURES, "categorical": CAT_FEATURES},
    }


@app.post("/predict/eta")
def predict_eta(order: OrderIn):
    start = time.perf_counter()
    minutes = float(ETA_MODEL.predict(_frame(order))[0])
    result = {"eta_minutes": round(minutes, 1)}
    MONITOR.record("/predict/eta", ETA_VERSION, result, None, (time.perf_counter() - start) * 1000)
    return result


@app.post("/predict/cancel-risk")
def predict_cancel(order: OrderIn):
    start = time.perf_counter()
    prob = float(CANCEL_MODEL.predict_proba(_frame(order))[0, 1])
    result = {"probability": round(prob, 4), "flag": prob >= THRESHOLD, "threshold": THRESHOLD}
    MONITOR.record("/predict/cancel-risk", CANCEL_VERSION, result, round(prob, 4),
                   (time.perf_counter() - start) * 1000)
    return result

class QuestionIn(BaseModel):
    question: str = Field(min_length=1, max_length=300)


@app.post("/support/ask")
def support_ask(body: QuestionIn):
    return ask(body.question)