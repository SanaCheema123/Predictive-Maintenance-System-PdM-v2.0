"""MQTT client for real-time sensor data ingestion."""
import json
import logging
from dataclasses import dataclass
from datetime import datetime
import paho.mqtt.client as mqtt

logger = logging.getLogger(__name__)


@dataclass
class SensorReading:
    machine_id: str
    sensor_type: str
    value: float
    unit: str
    timestamp: datetime


class MQTTIngestionClient:
    """Subscribes to MQTT topics and ingests sensor readings."""

    def __init__(self, broker: str, port: int = 1883, topics: list = None):
        self.broker = broker
        self.port = port
        self.topics = topics or ["machines/+/vibration", "machines/+/temperature"]
        self.client = mqtt.Client()
        self.client.on_connect = self._on_connect
        self.client.on_message = self._on_message
        self._handlers = []

    def _on_connect(self, client, userdata, flags, rc):
        logger.info(f"Connected to MQTT broker rc={rc}")
        for topic in self.topics:
            client.subscribe(topic)

    def _on_message(self, client, userdata, msg):
        try:
            payload = json.loads(msg.payload.decode())
            parts = msg.topic.split("/")
            reading = SensorReading(
                machine_id=parts[1], sensor_type=parts[2],
                value=payload["value"], unit=payload.get("unit", ""),
                timestamp=datetime.fromisoformat(payload.get("timestamp", datetime.utcnow().isoformat())),
            )
            for handler in self._handlers:
                handler(reading)
        except Exception as e:
            logger.error(f"Failed to parse message: {e}")

    def add_handler(self, fn):
        self._handlers.append(fn)

    def start(self):
        self.client.connect(self.broker, self.port, keepalive=60)
        self.client.loop_forever()
