import httpx
from .base import Notifier, NotificationError
from ..settings import settings


class SMSNotifier(Notifier):
    def __init__(self):
        if not all([settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN, settings.TWILIO_FROM]):
            raise NotificationError("Twilio is not configured")
        self.base_url = f"https://api.twilio.com/2010-04-01/Accounts/{settings.TWILIO_ACCOUNT_SID}/Messages.json"
        self.auth = (settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)

    async def send(self, *, to: str, message: str) -> None:
        data = {"From": settings.TWILIO_FROM, "To": to, "Body": message}
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                resp = await client.post(self.base_url, data=data, auth=self.auth)
                if resp.status_code >= 400:
                    raise NotificationError(f"Twilio error: {resp.status_code} {resp.text}")
        except Exception as e:
            raise NotificationError(str(e))