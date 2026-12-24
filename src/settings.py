import pygame
from dataclasses import dataclass
from src.utils import get_base_path


@dataclass(frozen=True)
class Colors:
    WHITE = pygame.Color("white")
    BLACK = pygame.Color("black")
    BLUE = pygame.Color("blue")
    RED = pygame.Color("red")
    GREEN = pygame.Color("green")
    YELLOW = pygame.Color("yellow")


@dataclass(frozen=True)
class Paths:
    BASE_DIR = get_base_path()
    ASSETS_PATH = BASE_DIR / "assets"

    FONTS_PATH = ASSETS_PATH / "fonts"
    BOLD_FONT_PATH = FONTS_PATH / "Handjet-Bold.ttf"
    MEDIUM_FONT_PATH = FONTS_PATH / "Handjet-Medium.ttf"
    REGULAR_FONT_PATH = FONTS_PATH / "Handjet-Regular.ttf"
    SEMIBOLD_FONT_PATH = FONTS_PATH / "Handjet-SemiBold.ttf"

    MAPS_PATH = ASSETS_PATH / "maps"

    MUSIC_PATH = ASSETS_PATH / "music"
    INGAME_MUSIC_PATH = MUSIC_PATH / "ingame_music.mp3"
    MAIN_MENU_MUSIC_PATH = MUSIC_PATH / "main_menu.mp3"
    PAUSE_MENU_MUSIC_PATH = MUSIC_PATH / "pause_menu.mp3"

    SOUNDS_PATH = ASSETS_PATH / "sounds"

    SPRITES_PATH = ASSETS_PATH / "sprites"

    UI_PATH = ASSETS_PATH / "ui"



@dataclass(frozen=True)
class GameConfig:
    COLORS = Colors()
    ASSETS_PATH = Paths()

    TILE_SIZE = 48
    GRID_WIDTH = 22
    GRID_HEIGHT = 14

    SCREEN_WIDTH = GRID_WIDTH * TILE_SIZE
    SCREEN_HEIGHT = GRID_HEIGHT * TILE_SIZE
    FPS = 60
    GAME_NAME = "Mini RPG"

    PLAYER_SPEED = 20
    PLAYER_MAX_HP = 500
    MOB_COUNT_MIN = 10
    MOB_COUNT_MAX = 20
    BOSS_COUNT = 3
