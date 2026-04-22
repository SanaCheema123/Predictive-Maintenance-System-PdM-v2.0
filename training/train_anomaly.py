"""Train anomaly detection model."""
import argparse
import numpy as np
import sys
sys.path.insert(0, ".")
import mlflow
from src.models.anomaly_detector import AnomalyDetector


def main(args):
    mlflow.set_experiment("anomaly-detection")
    with mlflow.start_run():
        mlflow.log_params(vars(args))
        X_train = np.random.randn(500, args.seq_len, 7).astype("float32")
        model = AnomalyDetector(input_size=7, hidden_size=args.hidden_size, threshold=args.threshold)
        model.build()
        model.train(X_train, epochs=args.epochs)
        run_id = mlflow.active_run().info.run_id
        model.save(f"mlruns/anomaly_detector_{run_id}.pt")
        mlflow.log_metric("threshold", args.threshold)
        print(f"Model saved — run_id: {run_id}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--epochs", type=int, default=50)
    p.add_argument("--hidden_size", type=int, default=128)
    p.add_argument("--seq_len", type=int, default=100)
    p.add_argument("--threshold", type=float, default=0.85)
    main(p.parse_args())
