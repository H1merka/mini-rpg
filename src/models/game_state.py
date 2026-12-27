from dataclasses import dataclass, field
from enum import Enum, auto

from src.models.units import Boss, Mob, Player
from src.models.world import World


class GamePhase(Enum):
    MAIN_MENU = auto()
    PLAYING = auto()
    PAUSED = auto()
    VICTORY = auto()
    DEFEAT = auto()


@dataclass
class GameState:
    phase: GamePhase = GamePhase.MAIN_MENU
    player: "Player | None" = None
    world: "World | None" = None
    mobs: list["Mob"] = field(default_factory=list)
    boss: "Boss | None" = None
    boss_active: bool = False
    is_running: bool = True
    elapsed_time: float = 0.0
    score: int = 0
    kills: int = 0
    message: str = ""
    message_timer: float = 0.0

    def reset_statistics(self) -> None:
        self.elapsed_time = 0.0
        self.score = 0
        self.kills = 0
        self.boss_active = False
        self.message = ""
        self.message_timer = 0.0
