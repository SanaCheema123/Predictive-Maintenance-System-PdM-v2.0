import pytest
from unittest.mock import patch, mock_open
import sys
sys.path.insert(0, ".")
from src.alerts.engine import AlertEngine

MOCK_RULES = """
rules:
  - name: high_anomaly
    condition: "anomaly_score > 0.85"
    level: critical
    notify: [slack]
  - name: low_rul
    condition: "rul_days < 7"
    level: critical
    notify: [slack, sms]
"""

@patch("builtins.open", mock_open(read_data=MOCK_RULES))
def test_anomaly_alert_triggered():
    engine = AlertEngine()
    alerts = engine.evaluate("M-001", anomaly_score=0.90)
    assert any(a.rule_name == "high_anomaly" for a in alerts)

@patch("builtins.open", mock_open(read_data=MOCK_RULES))
def test_no_alert_when_normal():
    engine = AlertEngine()
    alerts = engine.evaluate("M-001", anomaly_score=0.10, rul_days=60)
    assert len(alerts) == 0
