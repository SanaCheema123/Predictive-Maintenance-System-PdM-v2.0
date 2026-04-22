"""Evaluate all models and log metrics to MLflow."""
import numpy as np
import sys
sys.path.insert(0, ".")
from sklearn.metrics import classification_report, mean_absolute_error
import mlflow


def evaluate_classifier(model, X_test, y_test):
    labels, probs = model.predict(X_test)
    report = classification_report(y_test, labels, output_dict=True)
    with mlflow.start_run(run_name="eval-classifier"):
        mlflow.log_metric("accuracy", report["accuracy"])
    return report


def evaluate_rul(model, X_test, y_test):
    preds = model.predict(X_test)
    mae = mean_absolute_error(y_test, preds)
    with mlflow.start_run(run_name="eval-rul"):
        mlflow.log_metric("mae_days", mae)
    return mae
