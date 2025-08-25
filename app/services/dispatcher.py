from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from ..models import Notification, DeliveryAttempt
from ..notifiers.base import Notifier
from ..notifiers.email import EmailNotifier
from ..notifiers.sms import SMSNotifier
from ..notifiers.telegram import TelegramNotifier
from ..schemas import Channel
import asyncio

CHANNELS_MAP: dict[str, type[Notifier]] = {
    "email": EmailNotifier,
    "sms": SMSNotifier,
    "telegram": TelegramNotifier,
}

async def _safe_send(
        provider: Notifier,
        *,
        to: str,
        message: str,
        retries: int = 2,
        delay: float = 1.5
) -> None:
    """Отправка с локальными повторами для конкретного канала."""
    attempt = 0
    while True:
        try:
            await provider.send(to=to, message=message)
            return
        except Exception as e:
            attempt += 1
            if attempt > retries:
                raise
            await asyncio.sleep(delay * attempt)

async def dispatch_notification(
        session: AsyncSession,
        *,
        notification_id: int,
        user_id: str,
        message: str,
        channels: list[Channel],
        recipient: dict
) -> None:
    """Пробует каналы по порядку, записывает попытки и итоги."""
    last_error: str | None = None
    for ch in channels:
        cls = CHANNELS_MAP.get(ch)
        if not cls:
            logger.warning(f"Unknown channel: {ch}")
            continue
        try:
            provider = cls()
        except Exception as e:
            last_error = f"{ch} init error: {e}"
            await _save_attempt(session, notification_id, ch, success=False, error=last_error)
            continue

        to = None
        if ch == "email":
            to = recipient.get("email")
        elif ch == "sms":
            to = recipient.get("phone")
        elif ch == "telegram":
            to = recipient.get("telegram_chat_id")

        if not to:
            last_error = f"{ch} recipient is missing."
            await _save_attempt(session, notification_id, ch, success=False, error=last_error)
            continue

        try:
            await _safe_send(provider, to=to, message=message, retries=2, delay=1.5)
            await _save_attempt(session, notification_id, ch, success=True)

            await session.execute(
                update(Notification)
                .where(Notification.id == notification_id)
                .values(delivered=True, delivered_channel=ch)
            )
            await session.commit()
            logger.info(f"Notification {notification_id} delivered via {ch}")
            return
        except Exception as e:
            last_error = str(e)
            await _save_attempt(session, notification_id, ch, success=False, error=last_error)
            continue

    await session.execute(
        update(Notification)
        .where(Notification.id == notification_id)
        .values(delivered=False)
    )
    await session.commit()
    logger.error(f"Notification {notification_id} failed. Last error: {last_error}")

async def _save_attempt(
        session: AsyncSession,
        notification_id: int,
        channel: str,
        *,
        success: bool,
        error: str | None = None
) -> None:
    attempt = DeliveryAttempt(notification_id=notification_id,
    channel=channel, success=success, error=error)
    session.add(attempt)
    await session.commit()