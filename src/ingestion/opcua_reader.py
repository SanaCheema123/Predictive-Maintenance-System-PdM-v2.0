"""OPC-UA reader for industrial PLC/SCADA integration."""
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class OPCUAReader:
    def __init__(self, endpoint: str):
        self.endpoint = endpoint
        self._client = None

    def connect(self):
        from opcua import Client
        self._client = Client(self.endpoint)
        self._client.connect()
        logger.info(f"Connected to OPC-UA: {self.endpoint}")

    def read_node(self, node_id: str) -> dict:
        node = self._client.get_node(node_id)
        return {"node_id": node_id, "value": node.get_value(),
                "timestamp": datetime.utcnow().isoformat()}

    def disconnect(self):
        if self._client:
            self._client.disconnect()
