from pathlib import Path

import pygame

from src.models.game_state import GamePhase
from src.settings import Paths


class SoundManager:

    SOUND_FILES = {
        "player_attack": "ingame/player_attack.wav",
        "player_hit": "ingame/player_hit.wav",
        "player_death": "ingame/player_death.mp3",

        "enemy_attack": "ingame/enemy_attack.mp3",
        "enemy_hit": "ingame/enemy_hit.wav",

        "slime_death": "ingame/slime_death.mp3",
        "skeleton_death": "ingame/skeleton_death.mp3",

        "rogue_spawn": "ingame/rogue_spawn.mp3",
        "wizard_spawn": "ingame/wizard_spawn.mp3",
        "valkyrie_spawn": "ingame/valkyrie_spawn.mp3",

        "boss_death": "ingame/boss_death.mp3",
        "victory": "ingame/victory.mp3",
        "defeat": "ingame/defeat.mp3",

        "footstep": "ingame/footstep.wav",

        "ui_click": "ui/click_button.mp3",
        "ui_select": "ui/select_button.mp3",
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

        self.volume = 0.75
        self.music_volume = 0.45

        self.load_errors: list[str] = []

        try:
            if pygame.mixer.get_init() is None:
                pygame.mixer.init()

            pygame.mixer.set_num_channels(
                max(24, pygame.mixer.get_num_channels())
            )

            self.enabled = pygame.mixer.get_init() is not None

        except pygame.error as exc:
            print(f"[SoundManager] Ошибка инициализации микшера: {exc}")

        if self.enabled:
            self._load_sounds()

    def _load_sounds(self) -> None:
        for sound_name, relative_path in self.SOUND_FILES.items():

            path = Paths.SOUNDS_PATH / relative_path

            if not path.is_file():
                message = f"Файл не найден: {path}"
                self.load_errors.append(message)
                print(f"[SoundManager] {message}")
                continue

            try:
                sound = pygame.mixer.Sound(str(path))
                sound.set_volume(self.volume)

                self.sounds[sound_name] = sound

            except (pygame.error, OSError) as exc:
                message = f"Ошибка загрузки {path}: {exc}"
                self.load_errors.append(message)
                print(f"[SoundManager] {message}")

        print(
            f"[SoundManager] Загружено звуков: "
            f"{len(self.sounds)}/{len(self.SOUND_FILES)}"
        )

    def play(self, sound_name: str) -> bool:
        if not self.enabled:
            return False

        sound = self.sounds.get(sound_name)

        if sound is None:
            return False

        try:
            return sound.play() is not None

        except pygame.error as exc:
            print(f"[SoundManager] Ошибка воспроизведения {sound_name}: {exc}")
            return False

    def play_music_for_phase(self, phase: GamePhase) -> None:
        if not self.enabled:
            return

        if phase in (GamePhase.VICTORY, GamePhase.DEFEAT):
            pygame.mixer.music.stop()
            self._music_path = None
            return

        path = self.MUSIC_BY_PHASE.get(phase)

        if path is None or not path.is_file():

            if phase is GamePhase.PAUSED:
                pygame.mixer.music.pause()

            return

        if self._music_path == path:
            if phase is GamePhase.PLAYING:
                pygame.mixer.music.unpause()

            return

        try:
            pygame.mixer.music.load(str(path))
            pygame.mixer.music.set_volume(self.music_volume)
            pygame.mixer.music.play(-1)

            self._music_path = path

        except pygame.error as exc:
            self._music_path = None
            print(f"[SoundManager] Ошибка загрузки музыки {path}: {exc}")

    def set_volume(self, value: float) -> None:
        self.volume = max(0.0, min(1.0, float(value)))

        if not self.enabled:
            return

        for sound in self.sounds.values():
            sound.set_volume(self.volume)

    def set_music_volume(self, value: float) -> None:
        self.music_volume = max(0.0, min(1.0, float(value)))

        if self.enabled:
            pygame.mixer.music.set_volume(self.music_volume)
