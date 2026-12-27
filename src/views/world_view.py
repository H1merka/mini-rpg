import pygame

from src.models.world import TileType, World
from src.settings import GameConfig, Paths
from src.views.view import BaseView


class WorldView(BaseView):

    ATLAS_CELL_SIZE = 16

    FLOOR_SOURCE_CELLS = (
        (10, 13),
        (11, 13),
        (12, 13),
    )

    WALL_SOURCE_CELLS = (
        (7, 13),
        (8, 13),
        (9, 13),
    )

    def __init__(self) -> None:

        self.tile_size = GameConfig.TILE_SIZE

        self.floor_tiles: list[pygame.Surface] = []
        self.wall_tiles: list[pygame.Surface] = []

        self._load_tilesets()

    def _load_tilesets(self) -> None:

        atlas_path = Paths.WALLS_FLOOR_ATLAS_PATH

        if not atlas_path.is_file():

            print(
                f"[WorldView] Атлас не найден: {atlas_path}"
            )

            return

        try:

            atlas = pygame.image.load(
                str(atlas_path)
            ).convert_alpha()

        except (pygame.error, OSError) as exc:

            print(
                f"[WorldView] Ошибка загрузки атласа: {exc}"
            )

            return

        self.floor_tiles = self._extract_cells(
            atlas,
            self.FLOOR_SOURCE_CELLS,
            GameConfig.COLORS.FLOOR_A,
        )

        self.wall_tiles = self._extract_cells(
            atlas,
            self.WALL_SOURCE_CELLS,
            GameConfig.COLORS.WALL,
        )

        print(
            f"[WorldView] Загружено текстур пола: "
            f"{len(self.floor_tiles)}"
        )

        print(
            f"[WorldView] Загружено текстур стен: "
            f"{len(self.wall_tiles)}"
        )

    def _extract_cells(
        self,
        atlas: pygame.Surface,
        cells: tuple[tuple[int, int], ...],
        background_color: pygame.Color,
    ) -> list[pygame.Surface]:

        result = []

        atlas_rect = atlas.get_rect()

        for column, row in cells:

            source_rect = pygame.Rect(
                column * self.ATLAS_CELL_SIZE,
                row * self.ATLAS_CELL_SIZE,
                self.ATLAS_CELL_SIZE,
                self.ATLAS_CELL_SIZE,
            )

            if not atlas_rect.contains(source_rect):
                continue

            source_tile = atlas.subsurface(
                source_rect
            ).copy()

            bounds = source_tile.get_bounding_rect(
                min_alpha=8
            )

            if bounds.width == 0 or bounds.height == 0:
                continue

            scaled_tile = pygame.transform.scale(
                source_tile,
                (
                    self.tile_size,
                    self.tile_size,
                ),
            )

            tile_surface = pygame.Surface(
                (
                    self.tile_size,
                    self.tile_size,
                ),
                pygame.SRCALPHA,
            )

            tile_surface.fill(background_color)

            tile_surface.blit(
                scaled_tile,
                (0, 0),
            )

            result.append(tile_surface)

        return result

    def draw(
        self,
        surface: pygame.Surface,
        world: World | None,
        camera_target=None,
    ) -> None:

        surface.fill(GameConfig.CAMERA_BACKGROUND)

        if world is None:
            return

        screen_width, screen_height = surface.get_size()

        if camera_target is None:

            camera_x = world.width / 2
            camera_y = world.height / 2

        else:

            camera_x = camera_target.rect.centerx
            camera_y = camera_target.rect.centery

        offset_x = camera_x - screen_width / 2
        offset_y = camera_y - screen_height / 2

        first_column = max(
            0,
            int(offset_x // self.tile_size),
        )

        first_row = max(
            0,
            int(offset_y // self.tile_size),
        )

        last_column = min(
            world.tile_map.width,
            int(
                (offset_x + screen_width)
                // self.tile_size
            ) + 2,
        )

        last_row = min(
            world.tile_map.height,
            int(
                (offset_y + screen_height)
                // self.tile_size
            ) + 2,
        )

        for row in range(first_row, last_row):

            for column in range(first_column, last_column):

                tile = world.tile_map.get_tile(
                    column,
                    row,
                )

                if tile is None:
                    continue

                destination = pygame.Rect(
                    round(
                        column * self.tile_size - offset_x
                    ),

                    round(
                        row * self.tile_size - offset_y
                    ),

                    self.tile_size,
                    self.tile_size,
                )

                is_floor = (
                    tile.tile_type is TileType.FLOOR
                )

                if is_floor:

                    images = self.floor_tiles
                    background = GameConfig.COLORS.FLOOR_A

                else:

                    images = self.wall_tiles
                    background = GameConfig.COLORS.WALL

                pygame.draw.rect(
                    surface,
                    background,
                    destination,
                )

                if images:

                    image_index = (
                        tile.variant % len(images)
                    )

                    surface.blit(
                        images[image_index],
                        destination,
                    )

                else:

                    self._draw_fallback(
                        surface,
                        destination,
                        is_floor,
                        row,
                        column,
                    )

        if camera_target is not None:

            trigger = world.boss_trigger_rect.move(
                -round(offset_x),
                -round(offset_y),
            )

            pygame.draw.rect(
                surface,
                (115, 64, 125),
                trigger,
                2,
                border_radius=8,
            )

    @staticmethod
    def _draw_fallback(
        surface: pygame.Surface,
        rect: pygame.Rect,
        is_floor: bool,
        row: int,
        column: int,
    ) -> None:

        if is_floor:

            color = (
                GameConfig.COLORS.FLOOR_A
                if (row + column) % 2
                else GameConfig.COLORS.FLOOR_B
            )

            pygame.draw.rect(
                surface,
                color,
                rect,
            )

            pygame.draw.rect(
                surface,
                (65, 69, 62),
                rect,
                1,
            )

        else:

            pygame.draw.rect(
                surface,
                GameConfig.COLORS.WALL,
                rect,
            )

            pygame.draw.rect(
                surface,
                (48, 52, 48),
                rect,
                2,
            )

    @staticmethod
    def camera_offset(
        surface: pygame.Surface,
        camera_target,
    ) -> pygame.Vector2:

        return pygame.Vector2(
            camera_target.rect.centerx
            - surface.get_width() / 2,

            camera_target.rect.centery
            - surface.get_height() / 2,
        )
