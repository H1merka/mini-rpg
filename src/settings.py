from pathlib import Path

import pygame

from src.utils import get_base_path


class Colors:
    WHITE = pygame.Color("white")
    BLACK = pygame.Color("black")
    BLUE = pygame.Color(70, 125, 210)
    RED = pygame.Color(205, 65, 65)
    GREEN = pygame.Color(75, 170, 95)
    YELLOW = pygame.Color(235, 195, 75)

    FLOOR_A = pygame.Color(72, 76, 69)
    FLOOR_B = pygame.Color(78, 82, 74)
    WALL = pygame.Color(35, 38, 36)

    PLAYER = pygame.Color(75, 145, 235)
    SLIME = pygame.Color(95, 195, 105)
    SKELETON = pygame.Color(210, 205, 180)
    BOSS = pygame.Color(175, 75, 85)

    UI_PANEL = pygame.Color(12, 14, 15, 220)


class Paths:
    BASE_DIR: Path = get_base_path()
    ASSETS_PATH: Path = BASE_DIR / "assets"

    FONTS_PATH = ASSETS_PATH / "fonts"

    BOLD_FONT_PATH = FONTS_PATH / "Handjet-Bold.ttf"
    MEDIUM_FONT_PATH = FONTS_PATH / "Handjet-Medium.ttf"
    REGULAR_FONT_PATH = FONTS_PATH / "Handjet-Regular.ttf"
    SEMIBOLD_FONT_PATH = FONTS_PATH / "Handjet-SemiBold.ttf"

    MAPS_PATH = ASSETS_PATH / "maps"
    TILESETS_PATH = ASSETS_PATH / "tilesets"

    WALLS_FLOOR_ATLAS_PATH = MAPS_PATH / "walls_floor.png"

    MUSIC_PATH = ASSETS_PATH / "music"

    INGAME_MUSIC_PATH = MUSIC_PATH / "ingame_music.mp3"
    MAIN_MENU_MUSIC_PATH = MUSIC_PATH / "main_menu.mp3"
    PAUSE_MENU_MUSIC_PATH = MUSIC_PATH / "pause_menu.mp3"

    SOUNDS_PATH = ASSETS_PATH / "sounds"

    SPRITES_PATH = ASSETS_PATH / "sprites"

    UI_PATH = ASSETS_PATH / "ui"
    ICON_PATH = UI_PATH / "icon.ico"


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

    MAP_WIDTH = 64
    MAP_HEIGHT = 44

    MIN_WALKABLE_RATIO = 0.38
    MAP_GENERATION_ATTEMPTS = 12

    PLAYER_SPEED = 210.0
    PLAYER_MAX_HP = 200

    PLAYER_WIDTH = 34
    PLAYER_HEIGHT = 38

    PLAYER_DAMAGE = 20
    PLAYER_ATTACK_RANGE = 66
    PLAYER_ATTACK_COOLDOWN = 0.38
    PLAYER_ATTACK_ANIMATION_TIME = 0.22

    MOB_COUNT_MIN = 10
    MOB_COUNT_MAX = 20

    BOSS_COUNT = 3

    DEATH_ANIMATION_TIME = 0.55

    CAMERA_BACKGROUND = Colors.BLACK
