from collections import defaultdict

import pygame

from src.models.game_state import GameState
from src.settings import GameConfig, Paths
from src.utils import natural_sort_key
from src.views.view import BaseView


class UnitView(BaseView):

    IMAGE_EXTENSIONS = {
        ".png",
        ".webp",
        ".jpg",
        ".jpeg",
    }

    ENTITY_ALIASES = {
        "player": ("player", "hero", "character"),
        "slime": ("slime",),
        "skeleton": ("skeleton", "skel"),
        "rogue": ("rogue",),
        "wizard": ("wizard", "wizrd", "mage"),
        "valkyrie": ("valkyrie", "valkyr"),
    }

    ACTION_ALIASES = {
        "idle": ("idle", "stand", "standing", "stay"),
        "move": ("move", "moving", "walk", "walking", "run", "running", "right"),
        "attack": ("attack", "attacking", "atk"),
        "death": ("death", "dead", "die", "dying"),
    }

    def __init__(self) -> None:

        self.animations: dict[
            tuple[str, str],
            list[pygame.Surface],
        ] = defaultdict(list)

        self._load_sprites()

    def _load_sprites(self) -> None:

        root = Paths.SPRITES_PATH

        if not root.exists():
            print(f"[UnitView] Каталог спрайтов не найден: {root}")
            return

        files = sorted(
            (
                path
                for path in root.rglob("*")
                if (
                    path.is_file()
                    and path.suffix.lower() in self.IMAGE_EXTENSIONS
                )
            ),
            key=natural_sort_key,
        )

        for path in files:

            descriptor = (
                path.relative_to(root)
                .as_posix()
                .lower()
            )

            entity_name = next(
                (
                    name
                    for name, aliases in self.ENTITY_ALIASES.items()
                    if any(alias in descriptor for alias in aliases)
                ),
                None,
            )

            if entity_name is None:
                continue

            action = self._detect_action(descriptor)

            if (
                action == "move"
                and "left" in descriptor
                and "right" not in descriptor
            ):
                continue

            try:

                image = pygame.image.load(
                    str(path)
                ).convert_alpha()

            except (pygame.error, OSError) as exc:

                print(
                    f"[UnitView] Ошибка загрузки {path}: {exc}"
                )

                continue

            frames = self._split_animation_strip(image)

            self.animations[
                (entity_name, action)
            ].extend(frames)

        for entity in self.ENTITY_ALIASES:

            loaded = [
                action
                for action in self.ACTION_ALIASES
                if self.animations.get((entity, action))
            ]

            if loaded:
                print(
                    f"[UnitView] {entity}: "
                    f"{', '.join(loaded)}"
                )

    @classmethod
    def _detect_action(cls, descriptor: str) -> str:

        for action in ("death", "attack", "move", "idle"):

            if any(
                alias in descriptor
                for alias in cls.ACTION_ALIASES[action]
            ):
                return action

        return "idle"

    @staticmethod
    def _split_animation_strip(
        image: pygame.Surface,
    ) -> list[pygame.Surface]:

        width, height = image.get_size()

        if width >= height * 2 and width % height == 0:

            return [
                image.subsurface(
                    pygame.Rect(x, 0, height, height)
                ).copy()

                for x in range(0, width, height)
            ]

        if height >= width * 2 and height % width == 0:

            return [
                image.subsurface(
                    pygame.Rect(0, y, width, width)
                ).copy()

                for y in range(0, height, width)
            ]

        return [image]

    @staticmethod
    def _animation_frame_index(
        unit,
        animation_state: str,
        frame_count: int,
    ) -> int:

        if frame_count <= 1:
            return 0

        if animation_state == "attack":

            duration = max(
                0.001,
                float(unit.attack_animation_duration),
            )

            elapsed = (
                duration - unit.attack_animation_timer
            )

            progress = elapsed / duration

        elif animation_state == "death":

            duration = max(
                0.001,
                GameConfig.DEATH_ANIMATION_TIME,
            )

            elapsed = (
                duration - unit.death_animation_timer
            )

            progress = elapsed / duration

        elif animation_state == "move":

            return (
                int(unit.movement_animation_timer * 10)
                % frame_count
            )

        else:

            return 0

        progress = max(
            0.0,
            min(1.0, progress),
        )

        return min(
            frame_count - 1,
            int(progress * frame_count),
        )

    def draw(
        self,
        surface: pygame.Surface,
        state: GameState,
        camera_offset: pygame.Vector2 | None = None,
    ) -> None:

        if state.world is None or state.player is None:
            return

        offset = camera_offset or pygame.Vector2()

        for mob in state.mobs:

            self._draw_unit(
                surface,
                mob,
                offset,
                show_health=mob.is_alive,
            )

        if state.boss_active and state.boss is not None:

            self._draw_boss_effect(
                surface,
                state.boss,
                offset,
            )

            self._draw_unit(
                surface,
                state.boss,
                offset,
                show_health=False,
            )

        self._draw_unit(
            surface,
            state.player,
            offset,
            show_health=False,
        )

    def _draw_unit(
        self,
        surface: pygame.Surface,
        unit,
        offset: pygame.Vector2,
        show_health: bool,
    ) -> None:

        screen_rect = unit.rect.move(
            -round(offset.x),
            -round(offset.y),
        )

        if not screen_rect.colliderect(
            surface.get_rect().inflate(100, 100)
        ):
            return

        state_name = unit.animation_state

        frames = self.animations.get(
            (unit.sprite_key, state_name)
        )

        if not frames:

            frames = self.animations.get(
                (unit.sprite_key, "idle")
            )

        if frames:

            frame_index = self._animation_frame_index(
                unit,
                state_name if (
                    self.animations.get(
                        (unit.sprite_key, state_name)
                    )
                ) else "idle",
                len(frames),
            )

            image = frames[frame_index]

            if unit.facing == "left":

                image = pygame.transform.flip(
                    image,
                    True,
                    False,
                )

            image_width, image_height = image.get_size()

            scale_x = screen_rect.width / image_width
            scale_y = screen_rect.height / image_height

            scale = max(scale_x, scale_y)

            target_size = (
                max(1, round(image_width * scale)),
                max(1, round(image_height * scale)),
            )

            if image.get_size() != target_size:

                image = pygame.transform.scale(
                    image,
                    target_size,
                )

            draw_rect = image.get_rect(
                midbottom=screen_rect.midbottom
            )

            if unit.damage_flash_timer > 0:

                image = image.copy()

                image.fill(
                    (255, 110, 110, 90),
                    special_flags=pygame.BLEND_RGBA_ADD,
                )

            surface.blit(image, draw_rect)

        else:

            self._draw_fallback(
                surface,
                unit,
                screen_rect,
            )

        if show_health and unit.health < unit.max_health:

            self._draw_health_bar(
                surface,
                screen_rect,
                unit.health,
                unit.max_health,
            )

    @staticmethod
    def _draw_fallback(
        surface: pygame.Surface,
        unit,
        rect: pygame.Rect,
    ) -> None:

        colors = {
            "player": GameConfig.COLORS.PLAYER,
            "slime": GameConfig.COLORS.SLIME,
            "skeleton": GameConfig.COLORS.SKELETON,
            "rogue": (185, 75, 110),
            "wizard": (125, 90, 190),
            "valkyrie": (190, 160, 85),
        }

        color = colors.get(
            unit.sprite_key,
            GameConfig.COLORS.RED,
        )

        if unit.damage_flash_timer > 0:
            color = (255, 125, 125)

        if unit.sprite_key == "slime":

            pygame.draw.ellipse(
                surface,
                color,
                rect,
            )

        else:

            pygame.draw.rect(
                surface,
                color,
                rect,
                border_radius=7,
            )

        eye_x = (
            rect.right - 9
            if unit.facing == "right"
            else rect.left + 9
        )

        pygame.draw.circle(
            surface,
            (20, 20, 20),
            (eye_x, rect.centery - 4),
            3,
        )

        if unit.animation_state == "attack":

            sword = pygame.Rect(0, 0, 18, 5)

            sword.midleft = (
                rect.midright
                if unit.facing == "right"
                else rect.midleft
            )

            if unit.facing == "left":
                sword.x -= sword.width

            pygame.draw.rect(
                surface,
                (225, 225, 210),
                sword,
            )

    @staticmethod
    def _draw_health_bar(
        surface: pygame.Surface,
        rect: pygame.Rect,
        health: int,
        max_health: int,
    ) -> None:

        width = max(24, rect.width)

        background = pygame.Rect(
            rect.centerx - width // 2,
            rect.top - 8,
            width,
            5,
        )

        foreground = background.copy()

        foreground.width = round(
            width * max(0, health) / max(1, max_health)
        )

        pygame.draw.rect(
            surface,
            (55, 25, 25),
            background,
        )

        pygame.draw.rect(
            surface,
            (190, 60, 60),
            foreground,
        )

    @staticmethod
    def _draw_boss_effect(
        surface: pygame.Surface,
        boss,
        offset: pygame.Vector2,
    ) -> None:

        if (
            boss.attack_effect_timer <= 0
            or boss.attack_effect_rect is None
        ):
            return

        effect = boss.attack_effect_rect.move(
            -round(offset.x),
            -round(offset.y),
        )

        overlay = pygame.Surface(
            surface.get_size(),
            pygame.SRCALPHA,
        )

        if boss.attack_effect_kind == "circle":

            pygame.draw.ellipse(
                overlay,
                (160, 75, 210, 48),
                effect,
            )

            pygame.draw.ellipse(
                overlay,
                (190, 120, 235, 160),
                effect,
                3,
            )

        else:

            pygame.draw.rect(
                overlay,
                (210, 65, 80, 72),
                effect,
                border_radius=10,
            )

            pygame.draw.rect(
                overlay,
                (235, 110, 115, 170),
                effect,
                2,
                border_radius=10,
            )

        surface.blit(overlay, (0, 0))
