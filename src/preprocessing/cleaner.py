"""Data cleaning — missing values, outliers, deduplication."""
import numpy as np
import pandas as pd
from scipy import stats


class SensorDataCleaner:
    def __init__(self, max_gap_seconds: int = 5, z_score_threshold: float = 5.0):
        self.max_gap_seconds = max_gap_seconds
        self.z_threshold = z_score_threshold

    def remove_duplicates(self, df: pd.DataFrame) -> pd.DataFrame:
        return df.drop_duplicates(subset=["timestamp", "machine_id", "sensor_type"])

    def interpolate_gaps(self, df: pd.DataFrame) -> pd.DataFrame:
        df = df.set_index("timestamp").sort_index()
        df = df.interpolate(method="time", limit=self.max_gap_seconds)
        return df.reset_index()

    def remove_outliers(self, df: pd.DataFrame, column: str = "value") -> pd.DataFrame:
        z = np.abs((df[column] - df[column].mean()) / (df[column].std() + 1e-9))
        return df[z < self.z_threshold]

    def clean(self, df: pd.DataFrame) -> pd.DataFrame:
        df = self.remove_duplicates(df)
        df = self.interpolate_gaps(df)
        df = self.remove_outliers(df)
        return df
