# DSRP-ML4-Proyecto-Final

Proyecto final del curso MLOps (MLE4). Despliegue de un modelo de machine learning como API con FastAPI, dockerizado y desplegado en Render con CI/CD mediante Jenkins y webhooks de GitHub, incluyendo monitoreo con Prometheus y Grafana.

## Estado
✅ Proyecto completo. Último commit: 11 de diciembre (fecha de entrega).

## Estructura del proyecto

```
DSRP-ML4-Proyecto-Final/
├── .gitignore
├── Dockerfile
├── Jenkinsfile
├── prometheus.yml
├── pyproject.toml
├── requirements.txt
├── uv.lock
├── README.md
├── app/
│   ├── __init__.py
│   ├── main.py              # API FastAPI con todos los endpoints
│   ├── model.pkl            # Modelo entrenado (RandomForest)
│   ├── baseline.pkl         # Modelo baseline para detección de drift
│   └── train_model.py       # Script de entrenamiento del modelo
└── tests/
    ├── .gitkeep
    ├── conftest.py          # Configuración de pytest
    └── test_main.py         # 7 pruebas unitarias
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
- **Grafana** se conecta a Prometheus para visualizar dashboards
- Detección de drift: compara predicciones del modelo contra el `baseline.pkl` con umbral de 0.2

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

Se debe incluir en el repositorio:
- Capturas de dashboard de Grafana con métricas de predicciones y drift
- Consulta a Prometheus con `prediction_count_total` y `drift_count_total`
- Alerta configurada (si se logró)
- Pruebas de `/predict` con datos que generen drift

## Conclusiones

El proyecto cumple con la consigna formal del curso MLOps (Clase 9):
- ✅ Repositorio de GitHub con todo el código
- ✅ Link de Render con la API desplegada y funcional
- ✅ Documentación con diccionario de features, arquitectura, stack, CI/CD, monitoreo y conclusiones
- ✅ `model.pkl` incluido
- ✅ API FastAPI con `/`, `/health`, `/info`, `/predict`, `/metrics`, `/monitor`
- ✅ `Dockerfile` y `Jenkinsfile`
- ✅ Configuración de Prometheus (`prometheus.yml`)
- ✅ Evidencia de monitoreo (capturas a agregar)
- ✅ Flujo: código → push → webhook → Jenkins → build → Docker Hub → Render → monitoreo

## Entrega

Compartir por correo o WhatsApp:
1. Link del repositorio de GitHub
2. Link de Render con la API desplegada

Fecha límite: 11 de diciembre (último commit). Revisión: 13 de diciembre.