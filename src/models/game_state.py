from enum import Enum, auto
from dataclasses import dataclass
from src.models.world import World
from src.models import units


class GamePhase(Enum):
    MAIN_MENU = auto()
    PLAYING = auto()
    PAUSED = auto()
    VICTORY = auto()
    DEFEAT = auto()


@dataclass
class GameState:
    phase = None
    player = None
    world = None
    mobs = None
    boss = None
    is_running = True
