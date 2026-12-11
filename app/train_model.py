"""Entrenamiento simple del modelo para el proyecto final MLOps.

Entrena un Random Forest con datos sintéticos de ejemplo y guarda:
- app/model.pkl : modelo principal usado por la API
- app/baseline.pkl : modelo de referencia para detección de drift
"""

import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.datasets import make_classification

RANDOM_STATE = 42


def entrenar_y_guardar():
    # Generar dataset sintético de clasificación binaria (fraude / no fraude)
    X, y = make_classification(
        n_samples=1000,
        n_features=5,
        n_informative=3,
        n_redundant=1,
        n_clusters_per_class=1,
        random_state=RANDOM_STATE,
    )

    # Modelo principal
    modelo = RandomForestClassifier(n_estimators=100, random_state=RANDOM_STATE)
    modelo.fit(X, y)

    # Modelo baseline (usa la media de las features como referencia simple)
    baseline = RandomForestClassifier(n_estimators=10, random_state=RANDOM_STATE)
    baseline.fit(X, y)

    # Guardar artefactos
    joblib.dump(modelo, "app/model.pkl")
    joblib.dump(baseline, "app/baseline.pkl")

    print("Modelos guardados: app/model.pkl y app/baseline.pkl")


if __name__ == "__main__":
    entrenar_y_guardar()
