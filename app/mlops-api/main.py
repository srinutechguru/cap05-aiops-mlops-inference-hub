import os
import joblib
import numpy as np
from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel, Field
from prometheus_client import CONTENT_TYPE_LATEST, Counter, generate_latest

APP_ENV = os.getenv("APP_ENV", "dev")
MODEL_PATH = os.getenv("MODEL_PATH", "model.pkl")

app = FastAPI(title="SrinuTechGuru Cap05 MLOps Inference API", version="1.0.0")

PREDICTION_COUNTER = Counter(
    "srinutechguru_cap05_predictions_total",
    "Total ML inference predictions served",
    ["result", "environment"],
)

try:
    model = joblib.load(MODEL_PATH)
except Exception as exc:
    model = None
    LOAD_ERROR = str(exc)
else:
    LOAD_ERROR = None


class PredictionRequest(BaseModel):
    glucose: float = Field(..., ge=0, le=500, example=155.0)
    bmi: float = Field(..., ge=10, le=80, example=31.2)
    age: int = Field(..., ge=1, le=120, example=48)
    blood_pressure: float = Field(..., ge=30, le=220, example=82.0)


@app.get("/")
def root():
    return {
        "service": "cap05-mlops-api",
        "brand": "SrinuTechGuru",
        "environment": APP_ENV,
        "model_loaded": model is not None,
    }


@app.get("/health")
def health():
    if model is None:
        raise HTTPException(status_code=503, detail=f"Model not loaded: {LOAD_ERROR}")
    return {"status": "UP", "service": "cap05-mlops-api", "environment": APP_ENV}


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.post("/predict")
def predict(payload: PredictionRequest):
    if model is None:
        raise HTTPException(status_code=503, detail="Model unavailable")
    features = np.array([[payload.glucose, payload.bmi, payload.age, payload.blood_pressure]])
    pred = int(model.predict(features)[0])
    prob = float(model.predict_proba(features)[0][pred])
    label = "HIGH_RISK" if pred == 1 else "LOW_RISK"
    PREDICTION_COUNTER.labels(result=label, environment=APP_ENV).inc()
    return {
        "prediction": pred,
        "label": label,
        "confidence": round(prob, 4),
        "environment": APP_ENV,
    }
