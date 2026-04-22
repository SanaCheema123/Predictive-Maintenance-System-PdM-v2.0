"""Kafka producer for high-throughput sensor streaming."""
import json
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class SensorKafkaProducer:
    def __init__(self, bootstrap_servers: str, topic: str = "sensor-readings"):
        self.topic = topic
        self.bootstrap_servers = bootstrap_servers
        self._producer = None

    def _get_producer(self):
        from kafka import KafkaProducer
        if self._producer is None:
            self._producer = KafkaProducer(
                bootstrap_servers=self.bootstrap_servers,
                value_serializer=lambda v: json.dumps(v).encode("utf-8"),
            )
        return self._producer

    def send(self, machine_id: str, sensor_type: str, value: float, unit: str = ""):
        record = {"machine_id": machine_id, "sensor_type": sensor_type,
                  "value": value, "unit": unit, "timestamp": datetime.utcnow().isoformat()}
        self._get_producer().send(self.topic, value=record)
        logger.debug(f"Sent: {record}")
