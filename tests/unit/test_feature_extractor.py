import numpy as np
import pytest
import sys
sys.path.insert(0, ".")
from src.preprocessing.feature_extractor import FeatureExtractor


def test_rms_sine():
    fe = FeatureExtractor()
    t = np.linspace(0, 1, 1000)
    x = np.sin(2 * np.pi * 50 * t)
    assert abs(fe.rms(x) - 1 / 2**0.5) < 0.01


def test_extract_returns_dict():
    fe = FeatureExtractor()
    result = fe.extract(np.random.randn(512))
    assert "rms" in result and "kurtosis" in result and "spectral_entropy" in result


def test_kurtosis_gaussian():
    fe = FeatureExtractor()
    assert abs(fe.kurtosis(np.random.randn(10000))) < 0.5
