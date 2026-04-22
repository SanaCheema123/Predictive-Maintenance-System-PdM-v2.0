"""Resample time-series to a uniform frequency."""
import pandas as pd


class TimeSeriesResampler:
    def __init__(self, target_freq: str = "1S"):
        self.target_freq = target_freq

    def resample(self, df: pd.DataFrame, agg: str = "mean") -> pd.DataFrame:
        df = df.set_index("timestamp").sort_index()
        return df.resample(self.target_freq).agg(agg).reset_index()
