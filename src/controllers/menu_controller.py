"""Обработка действий стартового меню, паузы и экранов завершения."""

import pygame

from src.models.game_state import GamePhase


class MenuController:
    BUTTON_WIDTH = 280
    BUTTON_HEIGHT = 52
    BUTTON_GAP = 13

    _ACTIONS = {
        GamePhase.MAIN_MENU: ("start", "quit"),
        GamePhase.PAUSED: ("resume", "restart", "main_menu", "quit"),
        GamePhase.VICTORY: ("restart", "main_menu", "quit"),
        GamePhase.DEFEAT: ("restart", "main_menu", "quit"),
    }

    _KEYS = {
        "start": "Начать игру",
        "resume": "Продолжить",
        "restart": "Играть заново",
        "main_menu": "Главное меню",
        "quit": "Выход",
    }

    def get_buttons(self, screen_size: tuple[int, int], phase: GamePhase) -> dict[str, pygame.Rect]:
        actions = self._ACTIONS.get(phase, ())
        width, height = screen_size
        total_height = len(actions) * self.BUTTON_HEIGHT + max(0, len(actions) - 1) * self.BUTTON_GAP
        top = height // 2 + 25 - total_height // 2
        return {
            action: pygame.Rect(
                width // 2 - self.BUTTON_WIDTH // 2,
                top + index * (self.BUTTON_HEIGHT + self.BUTTON_GAP),
                self.BUTTON_WIDTH,
                self.BUTTON_HEIGHT,
            )
            for index, action in enumerate(actions)
        }

    def button_label(self, action: str) -> str:
        return self._KEYS.get(action, action)

    def handle_menu_input(self, event: pygame.event.Event, state,
                          screen_size: tuple[int, int]) -> str | None:
        if event.type == pygame.KEYDOWN:
            key = event.key
            if state.phase is GamePhase.MAIN_MENU:
                if key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    return "start"
                if key == pygame.K_ESCAPE:
                    return "quit"
            elif state.phase is GamePhase.PAUSED:
                if key == pygame.K_ESCAPE:
                    return "resume"
                if key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    return "resume"
                if key == pygame.K_r:
                    return "restart"
                if key == pygame.K_m:
                    return "main_menu"
                if key == pygame.K_q:
                    return "quit"
            elif state.phase in (GamePhase.VICTORY, GamePhase.DEFEAT):
                if key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_r):
                    return "restart"
                if key == pygame.K_m or key == pygame.K_ESCAPE:
                    return "main_menu"
                if key == pygame.K_q:
                    return "quit"

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for action, rect in self.get_buttons(screen_size, state.phase).items():
                if rect.collidepoint(event.pos):
                    return action
        return None
