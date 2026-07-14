import os
import logging
import requests

logger = logging.getLogger(__name__)

class TelegramAlerter:
    def __init__(self):
        self.token = os.getenv("TELEGRAM_BOT_TOKEN")
        self.chat_id = os.getenv("TELEGRAM_CHAT_ID")
        
        if not self.token or not self.chat_id:
            logger.warning("Telegram credentials not configured. Alerts will be logged to console only.")
            
    async def send_alert(self, message: str):
        if not self.token or not self.chat_id:
            logger.info(f"[TELEGRAM MOCK] {message}")
            return
            
        url = f"https://api.telegram.org/bot{self.token}/sendMessage"
        payload = {
            "chat_id": self.chat_id,
            "text": message,
            "parse_mode": "HTML"
        }
        
        try:
            # Synchronous request here, but ok for simplicity in this context
            # A full async implementation would use aiohttp
            res = requests.post(url, json=payload, timeout=5)
            res.raise_for_status()
        except Exception as e:
            logger.error(f"Failed to send Telegram alert: {e}")
