"""Train RUL prediction model."""
import argparse
import numpy as np
import sys
sys.path.insert(0, ".")
import mlflow
from src.models.rul_predictor import RULPredictor


def main(args):
    mlflow.set_experiment("rul-prediction")
    with mlflow.start_run():
        mlflow.log_params(vars(args))
        X_train = np.random.randn(300, 200, 7).astype("float32")
        y_train = np.random.uniform(0, 90, 300).astype("float32")
        model = RULPredictor(input_size=7, d_model=args.d_model)
        model.build()
        model.train(X_train, y_train, epochs=args.epochs)
        run_id = mlflow.active_run().info.run_id
        model.save(f"mlruns/rul_predictor_{run_id}.pt")
        print(f"Model saved — run_id: {run_id}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--epochs", type=int, default=80)
    p.add_argument("--d_model", type=int, default=128)
    main(p.parse_args())
