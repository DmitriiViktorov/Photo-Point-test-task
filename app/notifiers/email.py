import aiosmtplib
from email.message import EmailMessage
from .base import Notifier, NotificationError
from ..settings import settings


class EmailNotifier(Notifier):
    def __init__(self):
        if not all(
                [
                    settings.SMTP_HOST,
                    settings.SMTP_PORT,
                    settings.SMTP_USERNAME,
                    settings.SMTP_PASSWORD,
                    settings.SMTP_FROM
                ]
        ):
            raise NotificationError("SMTP is not configured")

    async def send(self, *, to: str, message: str) -> None:
        msg = EmailMessage()
        msg["From"] = settings.SMTP_FROM
        msg["To"] = to
        msg["Subject"] = "Notification"
        msg.set_content(message)

        try:
            await aiosmtplib.send(
                msg,
                hostname=settings.SMTP_HOST,
                port=settings.SMTP_PORT,
                username=settings.SMTP_USERNAME,
                password=settings.SMTP_PASSWORD,
                start_tls=True,
                timeout=10,
            )
        except Exception as e:
            raise NotificationError(str(e))