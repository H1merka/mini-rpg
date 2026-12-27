"""Базовый интерфейс графических представлений."""

from abc import ABC, abstractmethod


class BaseView(ABC):
    @abstractmethod
    def draw(self, surface, *args, **kwargs) -> None:
        """Отрисовывает представление на переданной поверхности Pygame."""
        raise NotImplementedError
