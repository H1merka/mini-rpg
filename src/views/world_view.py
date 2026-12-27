"""Отрисовка тайлового мира и камера, постоянно центрированная на герое."""

from pathlib import Path

import pygame

from src.models.world import TileType, World
from src.settings import GameConfig, Paths
from src.utils import natural_sort_key
from src.views.view import BaseView


class WorldView(BaseView):
    IMAGE_EXTENSIONS = {".png", ".webp", ".jpg", ".jpeg"}
    FLOOR_WORDS = ("floor", "ground", "grass", "stone_floor", "path")
    WALL_WORDS = ("wall", "block", "obstacle", "rock", "barrier")

    def __init__(self) -> None:
        self.tile_size = GameConfig.TILE_SIZE
        self.floor_tiles: list[pygame.Surface] = []
        self.wall_tiles: list[pygame.Surface] = []
        self._load_tilesets()

    def _load_tilesets(self) -> None:
        """Загружает отдельные floor/wall изображения или нарезанные атласы.

        Поддерживаемая простая договорённость для ресурсов: имя файла или каталога
        должно содержать floor/ground либо wall/rock. Атласы нарезаются на квадраты
        TILE_SIZE. Если ассетов нет, используется процедурная отрисовка тайлов.
        """
        roots = (Paths.TILESETS_PATH, Paths.MAPS_PATH, Paths.SPRITES_PATH / "tilesets")
        found: set[Path] = set()
        for root in roots:
            if not root.exists():
                continue
            for path in root.rglob("*"):
                if path.is_file() and path.suffix.lower() in self.IMAGE_EXTENSIONS:
                    found.add(path)

        for path in sorted(found, key=natural_sort_key):
            descriptor = " ".join(part.lower() for part in path.parts)
            if any(word in descriptor for word in self.FLOOR_WORDS):
                target = self.floor_tiles
            elif any(word in descriptor for word in self.WALL_WORDS):
                target = self.wall_tiles
            else:
                continue
            try:
                image = pygame.image.load(str(path)).convert_alpha()
            except (pygame.error, OSError):
                continue
            width, height = image.get_size()
            if width <= self.tile_size and height <= self.tile_size:
                target.append(pygame.transform.smoothscale(image, (self.tile_size, self.tile_size)))
                continue
            for y in range(0, height - self.tile_size + 1, self.tile_size):
                for x in range(0, width - self.tile_size + 1, self.tile_size):
                    target.append(image.subsurface(
                        pygame.Rect(x, y, self.tile_size, self.tile_size)
                    ).copy())

    def draw(self, surface: pygame.Surface, world: World | None,
             camera_target=None) -> None:
        surface.fill(GameConfig.CAMERA_BACKGROUND)
        if world is None:
            return

        screen_width, screen_height = surface.get_size()
        if camera_target is None:
            camera_x = world.width / 2
            camera_y = world.height / 2
        else:
            # Центр героя всегда совпадает с центром экрана. Камера не зажимается
            # у границ мира: за пределами карты остаётся чёрный цвет.
            camera_x = camera_target.rect.centerx
            camera_y = camera_target.rect.centery
        offset_x = camera_x - screen_width / 2
        offset_y = camera_y - screen_height / 2

        first_column = max(0, int(offset_x // self.tile_size))
        first_row = max(0, int(offset_y // self.tile_size))
        last_column = min(world.tile_map.width,
                          int((offset_x + screen_width) // self.tile_size) + 2)
        last_row = min(world.tile_map.height,
                       int((offset_y + screen_height) // self.tile_size) + 2)

        for row in range(first_row, last_row):
            for column in range(first_column, last_column):
                tile = world.tile_map.get_tile(column, row)
                if tile is None:
                    continue
                destination = pygame.Rect(
                    round(column * self.tile_size - offset_x),
                    round(row * self.tile_size - offset_y),
                    self.tile_size,
                    self.tile_size,
                )
                images = self.floor_tiles if tile.tile_type is TileType.FLOOR else self.wall_tiles
                if images:
                    surface.blit(images[tile.variant % len(images)], destination)
                elif tile.tile_type is TileType.FLOOR:
                    base = GameConfig.COLORS.FLOOR_A if (row + column) % 2 else GameConfig.COLORS.FLOOR_B
                    pygame.draw.rect(surface, base, destination)
                    pygame.draw.rect(surface, (65, 69, 62), destination, 1)
                else:
                    pygame.draw.rect(surface, GameConfig.COLORS.WALL, destination)
                    pygame.draw.rect(surface, (48, 52, 48), destination, 2)

        # Пока обычные враги не побеждены, арена обозначается слабо заметным маркером.
        if camera_target is not None:
            trigger = world.boss_trigger_rect.move(-round(offset_x), -round(offset_y))
            pygame.draw.rect(surface, (115, 64, 125), trigger, 2, border_radius=8)

    @staticmethod
    def camera_offset(surface: pygame.Surface, camera_target) -> pygame.Vector2:
        return pygame.Vector2(
            camera_target.rect.centerx - surface.get_width() / 2,
            camera_target.rect.centery - surface.get_height() / 2,
        )
