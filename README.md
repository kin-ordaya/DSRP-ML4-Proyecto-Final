# DSRP-ML4-Proyecto-Final

API REST construida con FastAPI para exponer un modelo de clasificación binaria (`RandomForestClassifier`) con detección básica de *data drift*, empaquetada en Docker, desplegada en Render y monitoreada con Prometheus.

**API en producción (Render):** https://dsrp-ml4-proyecto-final-latest.onrender.com  
**Swagger UI:** https://dsrp-ml4-proyecto-final-latest.onrender.com/docs

## Problema de Machine Learning

- **Tipo:** Aprendizaje supervisado, clasificación binaria (`0` / `1`).
- **Entrenamiento:** División estratificada 80% entrenamiento y 20% prueba (`random_state=42`) en `app/train_model.py` sobre un dataset sintético de 1000 muestras y 5 variables numéricas.
- **Detección de drift:** Se guarda el vector promedio por feature del conjunto de entrenamiento en `app/baseline.pkl`. En cada consulta a `/predict`, se calcula la distancia media absoluta contra ese baseline; si supera `DRIFT_THRESHOLD = 3.5`, la predicción se marca con `drift: true` y se incrementa el contador correspondiente.

## Métricas del modelo (conjunto de prueba)

| Métrica | Valor |
|---------|-------|
| Accuracy | `0.9500` |
| Precision | `0.9327` |
| Recall | `0.9700` |
| F1-Score | `0.9510` |
| ROC-AUC | `0.9950` |

## Estructura del proyecto

```
DSRP-ML4-Proyecto-Final/
├── .gitignore
├── Dockerfile
├── Jenkinsfile              # Pipeline CI/CD para test, build y push a Docker Hub
├── docker-compose.yml       # Levanta Prometheus (y Grafana opcional) en local
├── prometheus.yml           # Scrape local (host.docker.internal:8000)
├── prometheus.render.yml    # Scrape hacia la API en Render
├── pyproject.toml
├── requirements.txt
├── uv.lock
├── README.md
├── evidencias/              # Capturas de Prometheus y pruebas en /predict
│   ├── predict-drift.png
│   ├── prometheus-metrics-1.png
│   ├── prometheus-metrics-2.png
│   └── prometheus-targets.png
├── app/
│   ├── __init__.py
│   ├── main.py              # API FastAPI y exposición de métricas Prometheus
│   ├── model.pkl            # RandomForestClassifier serializado con joblib
│   ├── baseline.pkl         # Vector promedio de entrenamiento para drift
│   └── train_model.py       # Entrenamiento, evaluación y guardado de artefactos
└── tests/
    ├── .gitkeep
    ├── conftest.py
    └── test_main.py         # Pruebas unitarias de los endpoints
```

## Diccionario de features

El endpoint `POST /predict` recibe un arreglo `features` con **5 valores numéricos** en orden:

| # | Feature | Tipo | Rango esperado | Descripción |
|---|---------|------|----------------|-------------|
| 1 | `feature_1` | float | -3 a 3 | Primera variable numérica de entrada |
| 2 | `feature_2` | float | -3 a 3 | Segunda variable numérica de entrada |
| 3 | `feature_3` | float | -3 a 3 | Tercera variable numérica de entrada |
| 4 | `feature_4` | float | -3 a 3 | Cuarta variable numérica de entrada |
| 5 | `feature_5` | float | -3 a 3 | Quinta variable numérica de entrada |

Ejemplo de payload para `/predict`:

```json
{
  "features": [1.0, 2.0, 3.0, 4.0, 5.0]
}
```

## Flujo del proyecto

```
GitHub (dev -> PR -> main)
        │
        ▼
Jenkinsfile (test + docker build + push)
        │
        ▼
Docker Hub (aokifree/dsrp-ml4-proyecto-final:latest)
        │
        ▼
Render (Web Service público)
        │
        ▼  GET /metrics
Prometheus (prometheus.render.yml)
```

## Stack utilizado

| Componente | Herramienta |
|------------|-------------|
| Lenguaje | Python 3.12 |
| API | FastAPI + Uvicorn + Pydantic |
| Modelo y serialización | scikit-learn (`RandomForestClassifier`) + joblib |
| Métricas | `prometheus-client` |
| Pruebas | Pytest + httpx |
| Gestor de dependencias | `uv` |
| Contenedor y registro | Docker + Docker Hub |
| CI/CD | Jenkins (`Jenkinsfile`) |
| Despliegue | Render |
| Monitoreo | Prometheus (`docker-compose.yml` también define Grafana para uso local) |

## Endpoints de la API

| Método | Ruta | Descripción |
|--------|------|-------------|
| `GET` | `/` | Estado general y versión de la API |
| `GET` | `/health` | Health check del servicio |
| `GET` | `/info` | Metadatos del modelo y features esperadas |
| `POST` | `/predict` | Predicción de clase, probabilidad y detección de drift |
| `GET` | `/metrics` | Métricas en formato Prometheus (`prediction_count_total`, `drift_count_total`, `drift_percentage`) |
| `GET` | `/monitor` | Resumen JSON con contadores y porcentaje de drift |

## Ejecución local

```powershell
# Activar entorno virtual
.venv\Scripts\activate

# Instalar dependencias
uv pip install -r requirements.txt

# Levantar la API
uv run uvicorn app.main:app --host 0.0.0.0 --port 8000

# Ejecutar pruebas
uv run pytest tests/ -v
```

Para levantar Prometheus apuntando al despliegue de Render:

```powershell
docker compose up -d
```

- Prometheus queda disponible en `http://localhost:9090`.
- El archivo `docker-compose.yml` también levanta un contenedor de Grafana en `http://localhost:3000` (`admin`/`admin`) por si se desea conectar a `http://prometheus:9090` para armar tableros.

## Evidencias de monitoreo

Se realizaron pruebas contra la API desplegada en Render (5 solicitudes dentro de rango y 3 solicitudes con valores atípicos) verificando la recolección de métricas en Prometheus:

1. **Target activo en Prometheus (`fastapi-api-render` UP):**

   ![Prometheus Targets](evidencias/prometheus-targets.png)

2. **Métrica `prediction_count_total` (8 predicciones registradas):**

   ![Prometheus prediction_count_total](evidencias/prometheus-metrics-1.png)

3. **Métrica `drift_count_total` (3 drifts detectados):**

   ![Prometheus drift_count_total](evidencias/prometheus-metrics-2.png)

4. **Prueba de `/predict` con valores normales (`drift: False`) y atípicos (`drift: True`):**

   ![Prueba predict drift](evidencias/predict-drift.png)

## Conclusiones

El repositorio integra entrenamiento reproducible del modelo, exposición mediante FastAPI, pruebas automatizadas, definición de pipeline CI/CD en Jenkins, empaquetado con Docker y despliegue público en Render. A nivel de observabilidad, se verificó en local el scraping de Prometheus sobre el endpoint `/metrics` en producción y la detección de drift en `/predict`; queda como trabajo pendiente configurar los tableros y alertas visuales en Grafana y migrar el entrenamiento al dataset transaccional completo con tracking en MLflow.
