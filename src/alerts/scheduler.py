"""Maintenance work order scheduler."""
from datetime import datetime, timedelta
from dataclasses import dataclass, field


@dataclass
class WorkOrder:
    id: str
    machine_id: str
    fault_class: str
    rul_days: float
    priority: str
    created_at: datetime = field(default_factory=datetime.utcnow)
    scheduled_for: datetime = None

    def __post_init__(self):
        if self.scheduled_for is None:
            lead_days = max(1, int(self.rul_days * 0.5))
            self.scheduled_for = self.created_at + timedelta(days=lead_days)


class MaintenanceScheduler:
    def __init__(self):
        self._orders = []

    def create_order(self, machine_id: str, fault_class: str, rul_days: float) -> WorkOrder:
        priority = "critical" if rul_days < 7 else "high" if rul_days < 14 else "medium"
        order = WorkOrder(
            id=f"WO-{machine_id}-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}",
            machine_id=machine_id, fault_class=fault_class, rul_days=rul_days, priority=priority,
        )
        self._orders.append(order)
        return order

    def get_orders(self, machine_id: str = None) -> list:
        if machine_id:
            return [o for o in self._orders if o.machine_id == machine_id]
        return self._orders
