"""Statistical and frequency-domain feature extraction from sensor windows."""
import numpy as np
import pandas as pd
from scipy import stats


class FeatureExtractor:

    @staticmethod
    def rms(x: np.ndarray) -> float:
        return float(np.sqrt(np.mean(x ** 2)))

    @staticmethod
    def kurtosis(x: np.ndarray) -> float:
        return float(stats.kurtosis(x))

    @staticmethod
    def crest_factor(x: np.ndarray) -> float:
        rms = np.sqrt(np.mean(x ** 2))
        return float(np.max(np.abs(x)) / rms) if rms > 0 else 0.0

    @staticmethod
    def fft_peak_frequency(x: np.ndarray, fs: float = 1000.0) -> float:
        freqs = np.fft.rfftfreq(len(x), d=1.0 / fs)
        magnitude = np.abs(np.fft.rfft(x))
        return float(freqs[np.argmax(magnitude)])

    @staticmethod
    def spectral_entropy(x: np.ndarray) -> float:
        ps = np.abs(np.fft.rfft(x)) ** 2
        ps_norm = ps / (ps.sum() + 1e-12)
        return float(-np.sum(ps_norm * np.log2(ps_norm + 1e-12)))

    def extract(self, window: np.ndarray, fs: float = 1000.0) -> dict:
        return {
            "rms": self.rms(window),
            "kurtosis": self.kurtosis(window),
            "crest_factor": self.crest_factor(window),
            "peak_freq_hz": self.fft_peak_frequency(window, fs),
            "spectral_entropy": self.spectral_entropy(window),
            "std": float(np.std(window)),
            "skewness": float(stats.skew(window)),
        }

    def extract_from_df(self, df: pd.DataFrame, window_size: int = 512, fs: float = 1000.0) -> pd.DataFrame:
        features = []
        values = df["value"].to_numpy()
        for i in range(0, len(values) - window_size, window_size):
            feat = self.extract(values[i: i + window_size], fs)
            feat["start_idx"] = i
            features.append(feat)
        return pd.DataFrame(features)
