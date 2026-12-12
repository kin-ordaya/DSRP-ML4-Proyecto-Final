"""API FastAPI para el proyecto final MLOps (MLE4).

Expone un modelo de machine learning entrenado como servicio REST.
Incluye detección de data drift comparando contra un baseline y
métricas expuestas en formato Prometheus para monitoreo.

Endpoints:
- GET /          : estado de la API
- GET /health    : health check
- GET /info      : metadatos del modelo
- POST /predict  : predicción con detección de drift
- GET /metrics   : métricas en formato Prometheus
- GET /monitor   : porcentaje de drift detectado
"""

import logging
import joblib
import numpy as np
from typing import List

from fastapi import FastAPI
from pydantic import BaseModel
from prometheus_client import Counter, Gauge, generate_latest, CONTENT_TYPE_LATEST
from starlette.responses import Response

# ---------------------------------------------------------------------------
# Carga de artefactos (una sola vez al arrancar el servicio)
# ---------------------------------------------------------------------------
MODELO = joblib.load("app/model.pkl")
BASELINE = joblib.load("app/baseline.pkl")

# Umbral para detectar data drift (distancia media absoluta contra el baseline de features)
DRIFT_THRESHOLD = 3.5

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

# Nombres de las features que espera el modelo (5 features)
FEATURE_NAMES = ["feature_1", "feature_2", "feature_3", "feature_4", "feature_5"]
N_FEATURES = len(FEATURE_NAMES)

# ---------------------------------------------------------------------------
# Métricas Prometheus
# ---------------------------------------------------------------------------
prediction_count = Counter("prediction_count_total", "Total de predicciones realizadas")
drift_count = Counter("drift_count_total", "Total de drifts detectados")
drift_percentage = Gauge("drift_percentage", "Porcentaje de predicciones con drift")


# ---------------------------------------------------------------------------
# Modelos de entrada/salida
# ---------------------------------------------------------------------------
class FeaturesInput(BaseModel):
    features: List[float]


class PredictionOutput(BaseModel):
    prediccion: int
    probabilidad: float
    drift: bool
    distancia_baseline: float


# ---------------------------------------------------------------------------
# Aplicación FastAPI
# ---------------------------------------------------------------------------
app = FastAPI(
    title="DSRP-ML4-Proyecto-Final API",
    description="API de predicción de fraudes con detección de data drift",
    version="1.0.0",
)


@app.get("/", tags=["Estado"])
def root():
    """Estado básico de la API."""
    return {"status": "API activa", "modelo": "RandomForestClassifier", "version": "1.0.0"}


@app.get("/health", tags=["Estado"])
def health():
    """Health check para verificar que el servicio está funcionando."""
    return {"status": "healthy"}


@app.get("/info", tags=["Estado"])
def info():
    """Metadatos del modelo desplegado."""
    return {
        "modelo": "RandomForestClassifier",
        "version": "1.0.0",
        "n_features": N_FEATURES,
        "features": FEATURE_NAMES,
        "umbral_drift": DRIFT_THRESHOLD,
    }


@app.post("/predict", tags=["Predicción"])
def predict(input_data: FeaturesInput):
    """Realiza una predicción y detecta data drift contra el baseline."""
    if len(input_data.features) != N_FEATURES:
        return {
            "error": f"Se esperaban {N_FEATURES} features, se recibieron {len(input_data.features)}",
            "features_esperadas": FEATURE_NAMES,
        }

    X = np.array([input_data.features])

    # Predicción del modelo principal
    prediccion = int(MODELO.predict(X)[0])
    probabilidad = float(MODELO.predict_proba(X)[0].max())

    # Distancia media absoluta de las features contra el baseline de entrenamiento
    distancia = float(np.mean(np.abs(X[0] - BASELINE)))

    es_drift = distancia > DRIFT_THRESHOLD
    if es_drift:
        logger.warning(f"DATA DRIFT DETECTED: distancia={distancia:.4f} > {DRIFT_THRESHOLD}")

    # Actualizar métricas
    prediction_count.inc()
    if es_drift:
        drift_count.inc()
    drift_percentage.set((drift_count._value.get() / prediction_count._value.get()) * 100)

    return PredictionOutput(
        prediccion=prediccion,
        probabilidad=round(probabilidad, 4),
        drift=es_drift,
        distancia_baseline=round(distancia, 4),
    )


@app.get("/metrics", tags=["Monitoreo"])
def metrics():
    """Expone métricas en formato Prometheus para recolección."""
    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST,
    )


@app.get("/monitor", tags=["Monitoreo"])
def monitor():
    """Devuelve el porcentaje de drift y contadores actuales."""
    total = prediction_count._value.get()
    drifts = drift_count._value.get()
    pct = (drifts / total * 100) if total > 0 else 0.0
    return {
        "total_predicciones": total,
        "total_drifts": drifts,
        "porcentaje_drift": round(pct, 2),
        "umbral_drift": DRIFT_THRESHOLD,
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
