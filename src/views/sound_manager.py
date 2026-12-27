from pathlib import Path
import pygame
from src.models.game_state import GamePhase
from src.settings import Paths


class SoundManager:
    SOUND_ALIASES = {
        "player_attack": ("player_attack", "attack_player", "sword"),
        "player_hit": ("player_hit", "hurt_player", "player_damage"),
        "player_death": ("player_death", "death_player"),
        "enemy_hit": ("enemy_hit", "hit_enemy", "enemy_damage"),
        "enemy_death": ("enemy_death", "death_enemy", "mob_death"),
        "boss_spawn": ("boss_spawn", "boss_appear"),
        "boss_death": ("boss_death", "death_boss"),
        "victory": ("victory", "win"),
        "defeat": ("defeat", "game_over", "lose"),
    }
    MUSIC_BY_PHASE = {
        GamePhase.MAIN_MENU: Paths.MAIN_MENU_MUSIC_PATH,
        GamePhase.PLAYING: Paths.INGAME_MUSIC_PATH,
        GamePhase.PAUSED: Paths.PAUSE_MENU_MUSIC_PATH,
    }

    def __init__(self) -> None:
        self.sounds: dict[str, pygame.mixer.Sound] = {}
        self._music_path: Path | None = None
        self.enabled = False
        try:
            if pygame.mixer.get_init() is None:
                pygame.mixer.init()
            self.enabled = True
        except pygame.error:
            self.enabled = False
        if self.enabled:
            self._load_sounds()

    def _load_sounds(self) -> None:
        root = Paths.SOUNDS_PATH
        if not root.exists():
            return
        files = [path for path in root.rglob("*")
                 if path.is_file() and path.suffix.lower() in {".wav", ".ogg", ".mp3"}]
        for sound_name, aliases in self.SOUND_ALIASES.items():
            match = next((path for path in files
                          if any(alias in path.stem.lower() for alias in aliases)), None)
            if match is None:
                continue
            try:
                self.sounds[sound_name] = pygame.mixer.Sound(str(match))
            except pygame.error:
                continue

    def play(self, sound_name: str) -> None:
        if not self.enabled:
            return
        sound = self.sounds.get(sound_name)
        if sound is not None:
            try:
                sound.play()
            except pygame.error:
                pass

    def play_music_for_phase(self, phase: GamePhase) -> None:
        if not self.enabled:
            return
        if phase in (GamePhase.VICTORY, GamePhase.DEFEAT):
            try:
                pygame.mixer.music.stop()
            except pygame.error:
                pass
            self._music_path = None
            return

        path = self.MUSIC_BY_PHASE.get(phase)
        if path is None or not path.exists():
            if phase is GamePhase.PAUSED:
                try:
                    pygame.mixer.music.pause()
                except pygame.error:
                    pass
            return
        if self._music_path == path:
            if phase is GamePhase.PLAYING:
                try:
                    pygame.mixer.music.unpause()
                except pygame.error:
                    pass
            return
        try:
            pygame.mixer.music.load(str(path))
            pygame.mixer.music.play(-1)
            self._music_path = path
        except pygame.error:
            self._music_path = None

    def set_volume(self, value: float) -> None:
        volume = max(0.0, min(1.0, float(value)))
        if self.enabled:
            pygame.mixer.music.set_volume(volume)
            for sound in self.sounds.values():
                sound.set_volume(volume)
