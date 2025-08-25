from datetime import datetime
from sqlalchemy import BigInteger, String, Text, Integer, ForeignKey, Enum, DateTime, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .db import Base
import enum


class Channel(enum.Enum):
    email = "email"
    sms = "sms"
    telegram = "telegram"


class Notification(Base):
    __tablename__ = "notifications"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[str] = mapped_column(String(128), index=True)
    message: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now())
    delivered: Mapped[bool] = mapped_column(Boolean, default=False)
    delivered_channel: Mapped[str | None] = mapped_column(String(32), nullable=True)

    attempts: Mapped[list["DeliveryAttempt"]] = relationship(back_populates="notification", cascade="all, delete-orphan")


class DeliveryAttempt(Base):
    __tablename__ = "delivery_attempts"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    notification_id: Mapped[int] = mapped_column(ForeignKey("notifications.id", ondelete="CASCADE"))
    channel: Mapped[str] = mapped_column(String(32))
    success: Mapped[bool] = mapped_column(Boolean, default=False)
    error: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    notification: Mapped[Notification] = relationship(back_populates="attempts")