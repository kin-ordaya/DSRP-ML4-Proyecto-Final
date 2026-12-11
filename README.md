# DSRP-ML4-Proyecto-Final

Proyecto final del curso MLOps (MLE4). Despliegue de un modelo de machine learning como API con FastAPI, dockerizado y desplegado en Render con CI/CD mediante Jenkins y webhooks de GitHub.

## Estado
En desarrollo. Se sigue la consigna formal de la Clase 9 (último commit 11 de diciembre).

## Estructura del proyecto
- `app/`: código de la API y modelo entrenado
- `tests/`: pruebas unitarias
- `Dockerfile`: imagen de contenedor
- `Jenkinsfile`: pipeline de CI/CD
- `prometheus.yml`: configuración de monitoreo con Prometheus
- `README.md`: documentación con diccionario de features, arquitectura, stack, CI/CD, monitoreo y evidencias

## Flujo esperado
Cambio en código → push a GitHub → webhook → Jenkins → build → Docker Hub → Render → monitoreo con Prometheus y Grafana