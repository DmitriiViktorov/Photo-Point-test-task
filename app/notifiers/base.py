from abc import ABC, abstractmethod


class NotificationError(Exception):
    pass


class Notifier(ABC):
    @abstractmethod
    async def send(self, *, to: str, message: str) -> None:
        """Отправить сообщение. Бросает исключение при неудаче."""
        raise NotImplementedError