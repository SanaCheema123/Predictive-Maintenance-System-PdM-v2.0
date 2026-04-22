"""Notification dispatcher."""
import os
import logging
from .engine import Alert

logger = logging.getLogger(__name__)


class Notifier:
    def __init__(self):
        self.slack_token = os.getenv("SLACK_BOT_TOKEN")
        self.slack_channel = os.getenv("SLACK_CHANNEL", "#maintenance-alerts")

    def send(self, alert: Alert, channels: list):
        for ch in channels:
            if ch == "slack":
                self._slack(alert)
            elif ch == "email":
                self._email(alert)
            elif ch == "sms":
                self._sms(alert)

    def _slack(self, alert: Alert):
        if not self.slack_token:
            logger.warning("SLACK_BOT_TOKEN not set")
            return
        try:
            from slack_sdk import WebClient
            WebClient(token=self.slack_token).chat_postMessage(
                channel=self.slack_channel, text=alert.message)
        except Exception as e:
            logger.error(f"Slack error: {e}")

    def _email(self, alert: Alert):
        logger.info(f"Email (stub): {alert.message}")

    def _sms(self, alert: Alert):
        logger.info(f"SMS (stub): {alert.message}")
