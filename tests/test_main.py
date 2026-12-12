"""Pruebas unitarias de la API FastAPI (Paso 5).

Valida que los endpoints principales respondan correctamente:
- GET /
- GET /health
- GET /info
- POST /predict (datos válidos e inválidos)
- GET /metrics
- GET /monitor
"""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_root():
    """GET / debe devolver estado activo."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "API activa"


def test_health():
    """GET /health debe devolver healthy."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_info():
    """GET /info debe devolver metadatos del modelo con 5 features."""
    response = client.get("/info")
    assert response.status_code == 200
    data = response.json()
    assert data["modelo"] == "RandomForestClassifier"
    assert data["n_features"] == 5
    assert len(data["features"]) == 5


def test_predict_valido():
    """POST /predict con 5 features válidas debe devolver predicción."""
    response = client.post(
        "/predict",
        json={"features": [1.0, 2.0, 3.0, 4.0, 5.0]},
    )
    assert response.status_code == 200
    data = response.json()
    assert "prediccion" in data
    assert "probabilidad" in data
    assert "drift" in data
    assert "distancia_baseline" in data
    assert isinstance(data["prediccion"], int)
    assert isinstance(data["drift"], bool)


def test_predict_features_incorrectas():
    """POST /predict con cantidad incorrecta de features debe devolver error."""
    response = client.post(
        "/predict",
        json={"features": [1.0, 2.0, 3.0]},  # solo 3, se esperan 5
    )
    assert response.status_code == 200
    data = response.json()
    assert "error" in data


def test_predict_drift_outlier():
    """POST /predict debe distinguir datos dentro de rango vs datos atípicos con drift."""
    normal = client.post(
        "/predict",
        json={"features": [0.5, 1.0, 0.0, 0.0, -1.0]},
    )
    assert normal.status_code == 200
    assert normal.json()["drift"] is False

    outlier = client.post(
        "/predict",
        json={"features": [100.0, -100.0, 50.0, 200.0, 10.0]},
    )
    assert outlier.status_code == 200
    assert outlier.json()["drift"] is True


def test_metrics():
    """GET /metrics debe devolver contenido en formato Prometheus."""
    response = client.get("/metrics")
    assert response.status_code == 200
    assert "prediction_count_total" in response.text or response.text == ""


def test_monitor():
    """GET /monitor debe devolver contadores y porcentaje de drift."""
    response = client.get("/monitor")
    assert response.status_code == 200
    data = response.json()
    assert "total_predicciones" in data
    assert "total_drifts" in data
    assert "porcentaje_drift" in data
