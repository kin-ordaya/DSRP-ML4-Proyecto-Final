"""Entrenamiento del modelo para el proyecto final MLOps.

Entrena un RandomForestClassifier con split train/test y guarda:
- app/model.pkl    : modelo principal usado por la API
- app/baseline.pkl : vector promedio de features de entrenamiento para detección de data drift
"""

import joblib
import numpy as np
from sklearn.datasets import make_classification
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split

RANDOM_STATE = 42


def entrenar_y_guardar():
    # Dataset supervisado de clasificación binaria (0 = no fraude, 1 = fraude)
    X, y = make_classification(
        n_samples=1000,
        n_features=5,
        n_informative=3,
        n_redundant=1,
        n_clusters_per_class=1,
        random_state=RANDOM_STATE,
    )

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=RANDOM_STATE, stratify=y
    )

    # Modelo principal
    modelo = RandomForestClassifier(n_estimators=100, random_state=RANDOM_STATE)
    modelo.fit(X_train, y_train)

    # Métricas de evaluación en test
    y_pred = modelo.predict(X_test)
    y_prob = modelo.predict_proba(X_test)[:, 1]
    print(
        f"Métricas test -> Accuracy: {accuracy_score(y_test, y_pred):.4f} | "
        f"Precision: {precision_score(y_test, y_pred):.4f} | "
        f"Recall: {recall_score(y_test, y_pred):.4f} | "
        f"F1: {f1_score(y_test, y_pred):.4f} | "
        f"ROC-AUC: {roc_auc_score(y_test, y_prob):.4f}"
    )

    # Baseline: vector promedio por feature de la data de entrenamiento (referencia para drift)
    baseline = np.mean(X_train, axis=0)

    # Guardar artefactos
    joblib.dump(modelo, "app/model.pkl")
    joblib.dump(baseline, "app/baseline.pkl")

    print("Modelos guardados: app/model.pkl y app/baseline.pkl")


if __name__ == "__main__":
    entrenar_y_guardar()
