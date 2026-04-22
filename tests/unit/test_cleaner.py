import pandas as pd
import numpy as np
import sys
sys.path.insert(0, ".")
from src.preprocessing.cleaner import SensorDataCleaner


def make_df(n=100):
    return pd.DataFrame({
        "timestamp": pd.date_range("2024-01-01", periods=n, freq="1s"),
        "machine_id": "M-001",
        "sensor_type": "vibration",
        "value": np.random.randn(n),
    })


def test_remove_duplicates():
    df = pd.concat([make_df(10), make_df(10)])
    assert len(SensorDataCleaner().remove_duplicates(df)) == 10


def test_remove_outliers():
    df = make_df(100)
    df.loc[0, "value"] = 1000.0
    cleaned = SensorDataCleaner().remove_outliers(df)
    assert cleaned["value"].max() < 100
