from abc import ABC, abstractmethod


class BaseView(ABC):
    @abstractmethod
    def draw(self, surface, *args, **kwargs) -> None:
        raise NotImplementedError
