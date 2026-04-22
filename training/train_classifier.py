"""Train fault classification model."""
import argparse
import numpy as np
import sys
sys.path.insert(0, ".")
import mlflow
from src.models.fault_classifier import FaultClassifier


def main(args):
    mlflow.set_experiment("fault-classification")
    with mlflow.start_run():
        mlflow.log_params(vars(args))
        X_train = np.random.randn(400, 1, 64, 64).astype("float32")
        y_train = np.random.randint(0, 6, 400)
        model = FaultClassifier(num_classes=6)
        model.build()
        model.train(X_train, y_train, epochs=args.epochs)
        run_id = mlflow.active_run().info.run_id
        model.save(f"mlruns/fault_classifier_{run_id}.pt")
        print(f"Model saved — run_id: {run_id}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--epochs", type=int, default=100)
    main(p.parse_args())
