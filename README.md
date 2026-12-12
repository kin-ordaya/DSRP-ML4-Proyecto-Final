# DSRP-ML4-Proyecto-Final

Proyecto final del curso MLOps (MLE4). Despliegue de un modelo de machine learning como API con FastAPI, dockerizado y desplegado en Render con CI/CD mediante Jenkins y webhooks de GitHub, incluyendo monitoreo con Prometheus y Grafana.

## Estado
✅ Proyecto completo. Entrega: 12 de diciembre de 2026.

## Problema de Machine Learning y Enfoque

- **Tipo de problema:** Aprendizaje **Supervisado – Clasificación Binaria** (detección de transacciones fraudulentas: `0 = no fraude`, `1 = fraude`).
- **Estrategia de entrenamiento:** División estratificada `80% entrenamiento / 20% prueba` (`random_state=42`) sobre `RandomForestClassifier` (`n_estimators=100`).
- **Baseline de monitoreo:** Vector de medias por feature calculado únicamente sobre el conjunto de entrenamiento (`np.mean(X_train, axis=0)`) guardado en `app/baseline.pkl` para evitar data leakage y detectar *data drift* en producción.

## Estructura del proyecto

```
DSRP-ML4-Proyecto-Final/
├── .gitignore
├── Dockerfile
├── Jenkinsfile
├── docker-compose.yml       # Stack de monitoreo (Prometheus + Grafana)
├── prometheus.yml           # Scrape local (host.docker.internal:8000)
├── prometheus.render.yml    # Scrape a API desplegada en Render
├── pyproject.toml
├── requirements.txt
├── uv.lock
├── README.md
├── evidencias/              # Capturas de monitoreo (Prometheus, Grafana, /predict)
├── app/
│   ├── __init__.py
│   ├── main.py              # API FastAPI con todos los endpoints
│   ├── model.pkl            # Modelo entrenado (RandomForestClassifier)
│   ├── baseline.pkl         # Vector promedio de referencia para detección de drift
│   └── train_model.py       # Script de entrenamiento y evaluación del modelo
└── tests/
    ├── .gitkeep
    ├── conftest.py          # Configuración de pytest
    └── test_main.py         # 8 pruebas unitarias
```

## Diccionario de features

El modelo espera **5 features** numéricas en el endpoint `/predict`. El docente debe enviar exactamente estos 5 features en el orden indicado:

| # | Feature | Tipo | Rango esperado | Descripción |
|---|---------|------|----------------|-------------|
| 1 | feature_1 | float | -3 a 3 | Primera característica del modelo |
| 2 | feature_2 | float | -3 a 3 | Segunda característica del modelo |
| 3 | feature_3 | float | -3 a 3 | Tercera característica del modelo |
| 4 | feature_4 | float | -3 a 3 | Cuarta característica del modelo |
| 5 | feature_5 | float | -3 a 3 | Quinta característica del modelo |

**Ejemplo de request a `/predict`:**
```json
{
  "features": [1.0, 2.0, 3.0, 4.0, 5.0]
}
```

## Métricas de Performance y Model Card

Evaluación del modelo `RandomForestClassifier` sobre el conjunto de prueba (20% estratificado):

| Métrica | Valor |
|---------|-------|
| **Accuracy** | `0.9500` |
| **Precision** | `0.9327` |
| **Recall** | `0.9700` |
| **F1-Score** | `0.9510` |
| **ROC-AUC** | `0.9950` |

**Model Card y Gobernanza (MLOps):**
- **Versión del modelo:** `1.0.0` (`app/model.pkl`).
- **Linaje y reproducibilidad:** Entrenamiento determinista (`RANDOM_STATE = 42`) en `app/train_model.py`, dependencias fijadas en `uv.lock`, pruebas automatizadas en `tests/test_main.py` y flujo GitHub Flow (`dev` → Pull Request → `main` con tags versionados).
- **Monitoreo y umbral de drift:** Distancia media absoluta contra `app/baseline.pkl`; umbral `DRIFT_THRESHOLD = 3.5` acorde al rango esperado `[-3, 3]`.
- **Limitaciones:** Para este despliegue en producción simplificado se utilizan 5 features numéricas estandarizadas y monitoreo en tiempo real con Prometheus + Grafana; en un entorno productivo completo con datos históricos de transacciones se recomienda complementar con tracking en MLflow/DagsHub y reportes batch periódicos en Evidently AI.

## Arquitectura

Flujo completo de CI/CD y despliegue:

```
Desarrollador
    ↓ (cambio en código)
GitHub (repositorio)
    ↓ (push → webhook)
Jenkins (CI/CD)
    ↓ (build + test + Docker build)
Docker Hub (registro de imágenes)
    ↓ (nueva imagen disponible)
Render (despliegue online)
    ↓ (API pública accesible)
Usuario / Aplicación
    ↓ (requests a /predict)
Prometheus (recolección de métricas)
    ↓ (visualización)
Grafana (dashboards y alertas)
```

## Stack tecnológico

| Componente | Tecnología | Versión |
|------------|------------|---------|
| Lenguaje | Python | 3.12 |
| Framework API | FastAPI | ≥0.100.0 |
| Servidor ASGI | Uvicorn | ≥0.23.0 |
| Modelo ML | scikit-learn (RandomForest) | ≥1.3.0 |
| Serialización | joblib | ≥1.3.0 |
| Gestor de paquetes | uv | latest |
| Contenedor | Docker | Dockerfile |
| CI/CD | Jenkins | Jenkinsfile |
| Registro de imágenes | Docker Hub | docker.io |
| Despliegue | Render | Web Service |
| Monitoreo | Prometheus | prometheus.yml |
| Visualización | Grafana | Dashboards |
| Métricas | prometheus-client | ≥0.17.0 |
| Pruebas | Pytest | ≥7.0.0 |

## Endpoints de la API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/` | Estado de la API |
| GET | `/health` | Health check |
| GET | `/info` | Metadatos del modelo (features, versión) |
| POST | `/predict` | Predicción con detección de drift |
| GET | `/metrics` | Métricas en formato Prometheus |
| GET | `/monitor` | Porcentaje de drift y contadores |

## CI/CD (Jenkins)

El `Jenkinsfile` define los siguientes stages:
1. **Checkout** - obtiene el código del repositorio
2. **Instalar dependencias** - `uv pip install -r requirements.txt`
3. **Ejecutar pruebas** - `uv run pytest tests/ -v`
4. **Build imagen Docker** - `docker build`
5. **Login Docker Hub** - autenticación con credenciales
6. **Push imagen Docker** - publica en Docker Hub
7. **Desplegar** - notifica que el despliegue está listo en Render

El flujo se dispara automáticamente con un webhook de GitHub en cada push.

## Monitoreo (Prometheus + Grafana)

- **Prometheus** recolecta métricas desde el endpoint `/metrics` de la API
- Métricas expuestas: `prediction_count_total`, `drift_count_total`, `drift_percentage`
- **Grafana** se conecta a Prometheus para visualizar dashboards y configurar alertas
- **Detección de drift:** compara la distancia media absoluta de las 5 features de entrada contra `app/baseline.pkl` (`np.mean(X_train, axis=0)`) con umbral `DRIFT_THRESHOLD = 3.5`

## Cómo ejecutar localmente

```powershell
# 1. Activar entorno virtual
.venv\Scripts\activate

# 2. Instalar dependencias
uv pip install -r requirements.txt

# 3. Ejecutar la API
uv run uvicorn app.main:app --host 0.0.0.0 --port 8000

# 4. Ejecutar pruebas
uv run pytest tests/ -v

# 5. Probar en navegador
# http://localhost:8000/docs (Swagger UI)
```

## Evidencia de monitoreo

Para levantar el entorno de monitoreo local (Prometheus apuntando a Render + Grafana):

```powershell
docker compose up -d
```

- **Prometheus:** `http://localhost:9090` (verificar `Status → Targets` con `fastapi-api-render` en estado **UP**).
- **Grafana:** `http://localhost:3000` (usuario `admin` / contraseña `admin` → Data Source Prometheus en `http://prometheus:9090`).

Generar tráfico contra la API de Render para recolectar métricas:

```powershell
# Predicción normal (sin drift)
Invoke-RestMethod -Uri "https://dsrp-ml4-proyecto-final-latest.onrender.com/predict" -Method Post -ContentType "application/json" -Body '{"features": [1.0, 2.0, 3.0, 4.0, 5.0]}'

# Predicción con datos atípicos (genera drift: true)
Invoke-RestMethod -Uri "https://dsrp-ml4-proyecto-final-latest.onrender.com/predict" -Method Post -ContentType "application/json" -Body '{"features": [100.0, -100.0, 50.0, 200.0, 10.0]}'
```

Capturas almacenadas en la carpeta `evidencias/`:
1. `evidencias/01-prometheus-targets.png` — Prometheus `/targets` mostrando el job `fastapi-api-render` como **UP**.
2. `evidencias/02-prometheus-metrics.png` — Prometheus `/graph` consultando `prediction_count_total` y `drift_count_total`.
3. `evidencias/03-grafana-dashboard.png` — Dashboard de Grafana con paneles: `prediction_count_total`, `drift_count_total`, `drift_percentage` y `rate(prediction_count_total[5m])`.
4. `evidencias/04-predict-drift.png` — Prueba de `/predict` con datos atípicos mostrando `"drift": true`.
5. `evidencias/05-grafana-alerta.png` — Regla de alerta en Grafana (ej. `drift_percentage > 30`).

## Conclusiones

El proyecto cumple con la consigna formal del curso MLOps (Clase 9):
- ✅ Repositorio de GitHub con todo el código
- ✅ Link de Render con la API desplegada y funcional
- ✅ Documentación con diccionario de features, arquitectura, stack, CI/CD, monitoreo y conclusiones
- ✅ `model.pkl` incluido
- ✅ API FastAPI con `/`, `/health`, `/info`, `/predict`, `/metrics`, `/monitor`
- ✅ `Dockerfile` y `Jenkinsfile`
- ✅ Configuración de Prometheus (`prometheus.yml`)
- ✅ Evidencia de monitoreo (carpeta `evidencias/`)
- ✅ Flujo: código → push → webhook → Jenkins → build → Docker Hub → Render → monitoreo

## Entrega

Compartir por correo o WhatsApp:
1. Link del repositorio de GitHub
2. Link de Render con la API desplegada (`https://dsrp-ml4-proyecto-final-latest.onrender.com`)

Fecha límite: 12 de diciembre de 2026.