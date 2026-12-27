from __future__ import annotations

import math
import random
from dataclasses import dataclass
from enum import Enum, auto

import pygame

from src.models.units import BOSS_TYPES, MOB_TYPES, Boss, Mob
from src.settings import GameConfig


class TileType(Enum):
    FLOOR = auto()
    WALL = auto()


@dataclass(frozen=True)
class Tile:
    tile_type: TileType
    variant: int = 0

    @property
    def passable(self) -> bool:
        return self.tile_type is TileType.FLOOR


class TileMap:
    def __init__(
        self,
        tiles: list[list[Tile]],
        *,
        start_cell: tuple[int, int],
        boss_cell: tuple[int, int],
        boss_room: pygame.Rect,
    ) -> None:
        self.tiles = tiles
        self.height = len(tiles)
        self.width = len(tiles[0]) if self.height else 0
        self.start_cell = start_cell
        self.boss_cell = boss_cell
        self.boss_room = boss_room
        total = max(1, self.width * self.height)
        self.walkable_ratio = (
            sum(tile.passable for row in tiles for tile in row) / total
        )

    def get_tile(self, column: int, row: int) -> Tile | None:
        if 0 <= column < self.width and 0 <= row < self.height:
            return self.tiles[row][column]
        return None

    def is_walkable_rect(self, rect: pygame.Rect, tile_size: int) -> bool:
        if rect.left < 0 or rect.top < 0:
            return False
        if rect.right > self.width * tile_size or rect.bottom > self.height * tile_size:
            return False
        left = rect.left // tile_size
        top = rect.top // tile_size
        right = max(rect.left, rect.right - 1) // tile_size
        bottom = max(rect.top, rect.bottom - 1) // tile_size
        for row in range(top, bottom + 1):
            for column in range(left, right + 1):
                tile = self.get_tile(column, row)
                if tile is None or not tile.passable:
                    return False
        return True

    def floor_cells(self) -> list[tuple[int, int]]:
        return [
            (column, row)
            for row, tiles in enumerate(self.tiles)
            for column, tile in enumerate(tiles)
            if tile.passable
        ]


@dataclass
class World:
    tile_map: TileMap
    start_position: pygame.Vector2
    boss_position: pygame.Vector2
    boss_trigger_rect: pygame.Rect

    @property
    def width(self) -> int:
        return self.tile_map.width * GameConfig.TILE_SIZE

    @property
    def height(self) -> int:
        return self.tile_map.height * GameConfig.TILE_SIZE

    @property
    def walkable_ratio(self) -> float:
        return self.tile_map.walkable_ratio

    def is_walkable_rect(self, rect: pygame.Rect) -> bool:
        return self.tile_map.is_walkable_rect(rect, GameConfig.TILE_SIZE)


class MapGenerator:
    def __init__(
        self,
        width: int = GameConfig.MAP_WIDTH,
        height: int = GameConfig.MAP_HEIGHT,
        min_walkable_ratio: float = GameConfig.MIN_WALKABLE_RATIO,
        seed: int | None = None,
    ) -> None:
        self.width = max(24, int(width))
        self.height = max(20, int(height))
        self.min_walkable_ratio = min(0.75, max(0.20, float(min_walkable_ratio)))
        self.rng = random.Random(seed)

    def generate(self) -> TileMap:
        grid = [[False for _ in range(self.width)] for _ in range(self.height)]
        rooms: list[pygame.Rect] = []
        room_count = self.rng.randint(8, 12)

        for _ in range(room_count):
            room_width = self.rng.randint(7, 13)
            room_height = self.rng.randint(6, 11)
            x = self.rng.randint(2, max(2, self.width - room_width - 2))
            y = self.rng.randint(2, max(2, self.height - room_height - 2))
            room = pygame.Rect(x, y, room_width, room_height)
            self._carve_room(grid, room)
            if rooms:
                self._connect_rooms(grid, rooms[-1].center, room.center)
            rooms.append(room)

        if not rooms:
            fallback = pygame.Rect(3, 3, self.width - 6, self.height - 6)
            self._carve_room(grid, fallback)
            rooms = [fallback]

        floor_count = sum(sum(row) for row in grid)
        required = math.ceil(self.width * self.height * self.min_walkable_ratio)
        current = rooms[-1].center
        directions = ((1, 0), (-1, 0), (0, 1), (0, -1))
        guard = self.width * self.height * 8
        while floor_count < required and guard > 0:
            guard -= 1
            dx, dy = self.rng.choice(directions)
            current = (
                min(self.width - 3, max(2, current[0] + dx)),
                min(self.height - 3, max(2, current[1] + dy)),
            )
            added = self._carve_brush(
                grid, current[0], current[1], self.rng.choice((1, 1, 2))
            )
            floor_count += added
            if added == 0 and self.rng.random() < 0.1:
                current = self.rng.choice(rooms).center

        start_room = rooms[0]
        boss_room = max(
            rooms[1:] or rooms,
            key=lambda room: math_distance(start_room.center, room.center),
        )

        tiles: list[list[Tile]] = []
        for row in range(self.height):
            tile_row = []
            for column in range(self.width):
                tile_type = TileType.FLOOR if grid[row][column] else TileType.WALL
                tile_row.append(Tile(tile_type, self.rng.randrange(256)))
            tiles.append(tile_row)

        return TileMap(
            tiles,
            start_cell=(int(start_room.centerx), int(start_room.centery)),
            boss_cell=(int(boss_room.centerx), int(boss_room.centery)),
            boss_room=boss_room.copy(),
        )

    @staticmethod
    def _carve_room(grid: list[list[bool]], room: pygame.Rect) -> None:
        for row in range(max(1, room.top), min(len(grid) - 1, room.bottom)):
            for column in range(max(1, room.left), min(len(grid[0]) - 1, room.right)):
                grid[row][column] = True

    def _carve_brush(self, grid: list[list[bool]], x: int, y: int, radius: int) -> int:
        added = 0
        for row in range(max(1, y - radius), min(self.height - 1, y + radius + 1)):
            for column in range(
                max(1, x - radius), min(self.width - 1, x + radius + 1)
            ):
                if not grid[row][column]:
                    grid[row][column] = True
                    added += 1
        return added

    def _connect_rooms(self, grid: list[list[bool]], start, end) -> None:
        x1, y1 = map(int, start)
        x2, y2 = map(int, end)
        if self.rng.random() < 0.5:
            self._carve_horizontal(grid, x1, x2, y1)
            self._carve_vertical(grid, y1, y2, x2)
        else:
            self._carve_vertical(grid, y1, y2, x1)
            self._carve_horizontal(grid, x1, x2, y2)

    def _carve_horizontal(self, grid, x1: int, x2: int, y: int) -> None:
        for x in range(min(x1, x2), max(x1, x2) + 1):
            self._carve_brush(grid, x, y, 1)

    def _carve_vertical(self, grid, y1: int, y2: int, x: int) -> None:
        for y in range(min(y1, y2), max(y1, y2) + 1):
            self._carve_brush(grid, x, y, 1)


@dataclass
class GeneratedLevel:
    world: World
    mobs: list[Mob]
    boss: Boss


class LevelGenerator:
    def __init__(self, seed: int | None = None) -> None:
        self.rng = random.Random(seed)
        self.map_generator = MapGenerator(seed=self.rng.randrange(2**31))

    def generate(self) -> GeneratedLevel:
        tile_map = self.map_generator.generate()
        tile_size = GameConfig.TILE_SIZE
        start_x = (tile_map.start_cell[0] + 0.5) * tile_size
        start_y = (tile_map.start_cell[1] + 0.5) * tile_size
        boss_x = (tile_map.boss_cell[0] + 0.5) * tile_size
        boss_y = (tile_map.boss_cell[1] + 0.5) * tile_size
        boss_trigger = pygame.Rect(
            round(boss_x - tile_size * 2),
            round(boss_y - tile_size * 2),
            tile_size * 4,
            tile_size * 4,
        )
        world = World(
            tile_map=tile_map,
            start_position=pygame.Vector2(start_x, start_y),
            boss_position=pygame.Vector2(boss_x, boss_y),
            boss_trigger_rect=boss_trigger,
        )

        available = tile_map.floor_cells()
        start_cell = tile_map.start_cell
        boss_room = tile_map.boss_room
        spawn_cells = [
            cell
            for cell in available
            if math_distance(cell, start_cell) >= 6
            and not boss_room.inflate(4, 4).collidepoint(cell)
        ]
        if not spawn_cells:
            spawn_cells = [
                cell
                for cell in available
                if cell != start_cell and cell != tile_map.boss_cell
            ]

        mob_count = min(
            self.rng.randint(GameConfig.MOB_COUNT_MIN, GameConfig.MOB_COUNT_MAX),
            len(spawn_cells),
        )
        self.rng.shuffle(spawn_cells)
        mobs: list[Mob] = []
        for column, row in spawn_cells[:mob_count]:
            mob_type = self.rng.choice(MOB_TYPES)
            mob = mob_type(0, 0)
            mob.body.x = column * tile_size + (tile_size - mob.rect.width) / 2
            mob.body.y = row * tile_size + (tile_size - mob.rect.height) / 2
            mobs.append(mob)

        boss_type = self.rng.choice(BOSS_TYPES)
        boss = boss_type(boss_x - 24, boss_y - 26)
        return GeneratedLevel(world=world, mobs=mobs, boss=boss)


def math_distance(a: tuple[int, int], b: tuple[int, int]) -> float:
    return ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5
