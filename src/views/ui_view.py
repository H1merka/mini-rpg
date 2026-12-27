import pygame

from src.models.game_state import GamePhase, GameState
from src.settings import GameConfig, Paths
from src.views.view import BaseView


class UIView(BaseView):
    def __init__(self) -> None:
        self.font = self._load_font(Paths.REGULAR_FONT_PATH, 25)
        self.small_font = self._load_font(Paths.REGULAR_FONT_PATH, 19)
        self.title_font = self._load_font(Paths.BOLD_FONT_PATH, 58)
        self.button_font = self._load_font(Paths.SEMIBOLD_FONT_PATH, 26)

    @staticmethod
    def _load_font(path, size: int) -> pygame.font.Font:
        try:
            if path.exists():
                return pygame.font.Font(str(path), size)
        except (pygame.error, OSError):
            pass
        return pygame.font.SysFont("arial", size, bold=size >= 26)

    def draw(
        self,
        surface: pygame.Surface,
        state: GameState,
        buttons: dict[str, pygame.Rect] | None = None,
    ) -> None:
        if state.phase in (
            GamePhase.PLAYING,
            GamePhase.PAUSED,
            GamePhase.VICTORY,
            GamePhase.DEFEAT,
        ):
            self._draw_hud(surface, state)

        if state.message and state.message_timer > 0:
            self._draw_message(surface, state.message)

        if state.phase is not GamePhase.PLAYING:
            self._draw_menu(surface, state, buttons or {})

    def _draw_hud(self, surface: pygame.Surface, state: GameState) -> None:
        player = state.player
        if player is None:
            return
        panel = pygame.Surface((350, 104), pygame.SRCALPHA)
        panel.fill(GameConfig.COLORS.UI_PANEL)
        surface.blit(panel, (14, 14))

        self._draw_text(
            surface,
            f"HP  {player.health}/{player.max_health}",
            self.font,
            (245, 245, 235),
            (28, 22),
        )
        bar = pygame.Rect(28, 56, 300, 12)
        pygame.draw.rect(surface, (65, 35, 38), bar, border_radius=5)
        health_bar = bar.copy()
        health_bar.width = round(bar.width * player.health / max(1, player.max_health))
        pygame.draw.rect(surface, (175, 65, 70), health_bar, border_radius=5)
        elapsed = self._format_time(state.elapsed_time)
        self._draw_text(
            surface,
            f"Счёт: {state.score}   Убийства: {state.kills}   Время: {elapsed}",
            self.small_font,
            (235, 235, 225),
            (28, 76),
        )

        if state.boss_active and state.boss is not None and state.boss.is_alive:
            boss = state.boss
            width = min(520, surface.get_width() - 80)
            x = (surface.get_width() - width) // 2
            y = surface.get_height() - 42
            self._draw_text(
                surface,
                self._boss_name(boss.sprite_key),
                self.small_font,
                (245, 235, 230),
                (x, y - 25),
            )
            bar = pygame.Rect(x, y, width, 13)
            pygame.draw.rect(surface, (52, 28, 35), bar, border_radius=5)
            fill = bar.copy()
            fill.width = round(width * boss.health / max(1, boss.max_health))
            pygame.draw.rect(surface, (175, 55, 75), fill, border_radius=5)

        if state.phase is GamePhase.PLAYING and state.mobs:
            hint = f"Осталось врагов: {sum(mob.is_alive for mob in state.mobs)}"
            self._draw_text(
                surface,
                hint,
                self.small_font,
                (230, 230, 220),
                (surface.get_width() - 210, 22),
            )

    def _draw_menu(
        self, surface: pygame.Surface, state: GameState, buttons: dict[str, pygame.Rect]
    ) -> None:
        overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        overlay.fill((5, 7, 9, 190 if state.phase is not GamePhase.MAIN_MENU else 150))
        surface.blit(overlay, (0, 0))

        titles = {
            GamePhase.MAIN_MENU: "MINI RPG",
            GamePhase.PAUSED: "ПАУЗА",
            GamePhase.VICTORY: "ПОБЕДА!",
            GamePhase.DEFEAT: "ПОРАЖЕНИЕ",
        }
        title = titles.get(state.phase, "MINI RPG")
        title_surface = self.title_font.render(title, True, (242, 232, 205))
        surface.blit(
            title_surface,
            title_surface.get_rect(
                center=(surface.get_width() // 2, surface.get_height() // 2 - 150)
            ),
        )

        if state.phase is GamePhase.MAIN_MENU:
            subtitle = "Исследуйте подземелье и победите босса"
        elif state.phase is GamePhase.PAUSED:
            subtitle = "Игра приостановлена"
        elif state.phase is GamePhase.VICTORY:
            subtitle = (
                f"Счёт: {state.score}   Убийства: {state.kills}   "
                f"Время: {self._format_time(state.elapsed_time)}"
            )
        else:
            subtitle = (
                f"Счёт: {state.score}   Убийства: {state.kills}   "
                f"Время: {self._format_time(state.elapsed_time)}"
            )
        subtitle_surface = self.small_font.render(subtitle, True, (215, 215, 205))
        surface.blit(
            subtitle_surface,
            subtitle_surface.get_rect(
                center=(surface.get_width() // 2, surface.get_height() // 2 - 90)
            ),
        )

        labels = {
            "start": "Начать игру",
            "resume": "Продолжить",
            "restart": "Играть заново",
            "main_menu": "Главное меню",
            "quit": "Выход",
        }
        mouse_position = pygame.mouse.get_pos()
        for action, rect in buttons.items():
            hovered = rect.collidepoint(mouse_position)
            fill = (105, 90, 67) if hovered else (54, 57, 55)
            border = (220, 195, 135) if hovered else (125, 128, 116)
            pygame.draw.rect(surface, fill, rect, border_radius=8)
            pygame.draw.rect(surface, border, rect, 2, border_radius=8)
            text = self.button_font.render(
                labels.get(action, action), True, (245, 240, 225)
            )
            surface.blit(text, text.get_rect(center=rect.center))

        if state.phase is GamePhase.MAIN_MENU:
            controls = "Стрелки — движение    Enter — атака    Esc — пауза"
            control_surface = self.small_font.render(controls, True, (185, 185, 175))
            surface.blit(
                control_surface,
                control_surface.get_rect(
                    center=(surface.get_width() // 2, surface.get_height() - 34)
                ),
            )

    def _draw_message(self, surface: pygame.Surface, message: str) -> None:
        text = self.font.render(message, True, (255, 230, 170))
        rect = text.get_rect(center=(surface.get_width() // 2, 34))
        background = rect.inflate(28, 16)
        pygame.draw.rect(surface, (20, 17, 15), background, border_radius=7)
        surface.blit(text, rect)

    @staticmethod
    def _draw_text(surface, value, font, color, position) -> None:
        surface.blit(font.render(value, True, color), position)

    @staticmethod
    def _format_time(seconds: float) -> str:
        total = max(0, int(seconds))
        minutes, seconds = divmod(total, 60)
        return f"{minutes:02d}:{seconds:02d}"

    @staticmethod
    def _boss_name(sprite_key: str) -> str:
        return {
            "rogue": "ROGUE",
            "wizard": "WIZARD",
            "valkyrie": "VALKYRIE",
        }.get(sprite_key, "BOSS")
