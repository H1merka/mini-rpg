import pygame

from src.models.game_state import GamePhase, GameState
from src.views.ui_view import UIView
from src.views.unit_view import UnitView
from src.views.view import BaseView
from src.views.world_view import WorldView


class MainView(BaseView):
    def __init__(self) -> None:
        self.world_view = WorldView()
        self.unit_view = UnitView()
        self.ui_view = UIView()

    def draw(
        self,
        surface: pygame.Surface,
        state: GameState,
        buttons: dict[str, pygame.Rect] | None = None,
    ) -> None:
        surface.fill((0, 0, 0))
        if state.world is not None and state.phase is not GamePhase.MAIN_MENU:
            self.world_view.draw(surface, state.world, state.player)
            offset = (
                self.world_view.camera_offset(surface, state.player)
                if state.player
                else pygame.Vector2()
            )
            self.unit_view.draw(surface, state, offset)
        self.ui_view.draw(surface, state, buttons)
