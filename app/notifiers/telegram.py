import httpx
from .base import Notifier, NotificationError
from ..settings import settings


class TelegramNotifier(Notifier):
    def __init__(self):
        if not settings.TELEGRAM_BOT_TOKEN:
            raise NotificationError("Telegram bot token is not configured")
        self.base_url = f"https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}/sendMessage"


    async def send(self, *, to: str, message: str) -> None:
        payload = {"chat_id": to, "text": message}
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                resp = await client.post(self.base_url, json=payload)
                if resp.status_code >= 400:
                    raise NotificationError(f"Telegram error: {resp.status_code} {resp.text}")
        except Exception as e:
            raise NotificationError(str(e))