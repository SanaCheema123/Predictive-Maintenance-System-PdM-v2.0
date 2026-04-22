import numpy as np
import sys
sys.path.insert(0, ".")


def test_anomaly_detector_shape():
    from src.models.anomaly_detector import AnomalyDetector
    model = AnomalyDetector(input_size=7).build()
    X = np.zeros((4, 50, 7), dtype="float32")
    model.train(X, epochs=2)
    scores = model.predict(X)
    assert scores.shape == (4,)


def test_rul_predictor_non_negative():
    from src.models.rul_predictor import RULPredictor
    model = RULPredictor(input_size=7).build()
    X = np.random.randn(5, 100, 7).astype("float32")
    y = np.array([30, 15, 60, 5, 45], dtype="float32")
    model.train(X, y, epochs=2)
    preds = model.predict(X)
    assert (preds >= 0).all()
