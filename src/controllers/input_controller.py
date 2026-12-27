"""Преобразование событий Pygame в игровые команды."""

import pygame


class InputController:
    def __init__(self) -> None:
        self._attack_requested = False

    def process_events(self) -> list[pygame.event.Event]:
        return pygame.event.get()

    def handle_keyboard(self, event: pygame.event.Event) -> str | None:
        if event.type != pygame.KEYDOWN:
            return None
        if event.key == pygame.K_ESCAPE:
            return "pause"
        if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            self._attack_requested = True
            return "attack"
        return None

    def handle_player_movement(self, keys=None) -> pygame.Vector2:
        """Возвращает нормализованный вектор движения по стрелкам."""
        if keys is None:
            keys = pygame.key.get_pressed()
        direction = pygame.Vector2(
            float(keys[pygame.K_RIGHT]) - float(keys[pygame.K_LEFT]),
            float(keys[pygame.K_DOWN]) - float(keys[pygame.K_UP]),
        )
        if direction.length_squared() > 1:
            direction.normalize_ip()
        return direction

    def consume_attack_request(self) -> bool:
        requested = self._attack_requested
        self._attack_requested = False
        return requested

    def clear(self) -> None:
        self._attack_requested = False


# Совместимость с ранней версией файла, где в имени класса была опечатка.
InputContoller = InputController
