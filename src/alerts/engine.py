"""Alert rule evaluation engine."""
import yaml
from dataclasses import dataclass
from datetime import datetime


@dataclass
class Alert:
    rule_name: str
    machine_id: str
    level: str
    message: str
    value: float
    triggered_at: datetime


class AlertEngine:
    def __init__(self, rules_path: str = "config/alert_rules.yaml"):
        with open(rules_path) as f:
            self.rules = yaml.safe_load(f)["rules"]

    def evaluate(self, machine_id: str, anomaly_score: float = 0.0,
                 rul_days: float = 999.0, fault_class: str = "normal",
                 confidence: float = 0.0) -> list:
        alerts = []
        ctx = {"anomaly_score": anomaly_score, "rul_days": rul_days,
               "fault_class": fault_class, "confidence": confidence}
        for rule in self.rules:
            try:
                if eval(rule["condition"], {}, ctx):
                    alerts.append(Alert(
                        rule_name=rule["name"], machine_id=machine_id,
                        level=rule["level"],
                        message=f"[{rule['level'].upper()}] {rule['name']} on {machine_id}",
                        value=anomaly_score, triggered_at=datetime.utcnow(),
                    ))
            except Exception:
                pass
        return alerts
