import pygame

from src.controllers.input_controller import InputController
from src.controllers.menu_controller import MenuController

from src.models.game_state import GamePhase, GameState
from src.models.physics import PhysicsSystem
from src.models.units import Player
from src.models.world import LevelGenerator

from src.settings import GameConfig, Paths

from src.views.main_view import MainView
from src.views.sound_manager import SoundManager


class MainLoop:

    FOOTSTEP_INTERVAL = 0.36

    def __init__(self) -> None:
        self.config = GameConfig

        self.screen = pygame.display.set_mode(
            (
                self.config.SCREEN_WIDTH,
                self.config.SCREEN_HEIGHT,
            )
        )

        pygame.display.set_caption(self.config.GAME_NAME)

        self._window_icon = None
        self._set_window_icon()

        self.clock = pygame.time.Clock()

        self.state = GameState()

        self.input_controller = InputController()
        self.menu_controller = MenuController()

        self.physics = PhysicsSystem()
        self.level_generator = LevelGenerator()

        self.view = MainView()
        self.sound = SoundManager()

        self._footstep_timer = 0.0

        # Музыка стартового меню.
        self.sound.play_music_for_phase(GamePhase.MAIN_MENU)

    def _set_window_icon(self) -> None:
        path = Paths.ICON_PATH

        if not path.is_file():
            print(f"[MainLoop] Иконка не найдена: {path}")
            return

        try:
            self._window_icon = pygame.image.load(
                str(path)
            ).convert_alpha()

            pygame.display.set_icon(self._window_icon)

        except (pygame.error, OSError) as exc:
            print(f"[MainLoop] Ошибка загрузки иконки: {exc}")

    def run(self) -> None:
        while self.state.is_running:

            dt = min(
                self.clock.tick(self.config.FPS) / 1000.0,
                0.05,
            )

            self._handle_events()

            self.update(dt)

            self.render()

    def _handle_events(self) -> None:
        for event in self.input_controller.process_events():

            if event.type == pygame.QUIT:
                self.state.is_running = False
                continue

            if self.state.phase is GamePhase.PLAYING:

                action = self.input_controller.handle_keyboard(event)

                if action == "pause":
                    self.sound.play("ui_select")
                    self.pause_game()

            else:

                action = self.menu_controller.handle_menu_input(
                    event,
                    self.state,
                    self.screen.get_size(),
                )

                if action:
                    if event.type == pygame.MOUSEBUTTONDOWN:
                        self.sound.play("ui_click")

                    elif event.type == pygame.KEYDOWN:
                        self.sound.play("ui_select")

                    self._handle_menu_action(action)

    def _handle_menu_action(self, action: str) -> None:

        if action == "start":
            self.start_new_game()

        elif action == "resume":
            self.resume_game()

        elif action == "restart":
            self.start_new_game()

        elif action == "main_menu":

            self.state.phase = GamePhase.MAIN_MENU

            self.state.player = None
            self.state.world = None

            self.state.mobs.clear()
            self.state.boss = None

            self.state.boss_active = False

            self._footstep_timer = 0.0

            self.input_controller.clear()

            self.sound.play_music_for_phase(
                GamePhase.MAIN_MENU
            )

        elif action == "quit":
            self.state.is_running = False

    def update(self, dt: float) -> None:

        if self.state.phase is not GamePhase.PLAYING:
            return

        player = self.state.player
        world = self.state.world

        if player is None or world is None:
            return

        self.state.elapsed_time += dt

        if self.state.message_timer > 0:

            self.state.message_timer = max(
                0.0,
                self.state.message_timer - dt,
            )

            if self.state.message_timer == 0:
                self.state.message = ""

        # Обновление игрока.
        player.update(dt)

        movement = self.input_controller.handle_player_movement()

        if movement.length_squared() > 0:

            player.set_facing(movement)

            self.physics.move_unit(
                player,
                movement,
                dt,
                world,
            )

        else:
            player.body.velocity.update(0, 0)

        # Шаги воспроизводятся только при фактическом перемещении.
        if player.body.velocity.length_squared() > 0.5:
            self._update_footsteps(dt)
        else:
            self._footstep_timer = 0.0

        # Атака игрока.
        if self.input_controller.consume_attack_request():
            self._player_attack()

        # Обновление обычных противников.
        remaining_mobs = []

        for mob in self.state.mobs:

            if mob.is_alive:

                incoming_damage = mob.update_ai(
                    player,
                    dt,
                    self.physics,
                    world,
                )

                # Звук воспроизводится при начале атаки,
                # даже если противник промахнулся.
                if mob.attack_started_this_frame:
                    self.sound.play("enemy_attack")

                if incoming_damage:
                    self._damage_player(incoming_damage)

                remaining_mobs.append(mob)

            else:

                mob.update(dt)

                if mob.death_animation_timer > 0:
                    remaining_mobs.append(mob)

        self.state.mobs = remaining_mobs

        # Появление босса после уничтожения обычных врагов.
        if not self.state.mobs and not self.state.boss_active:

            if world.boss_trigger_rect.colliderect(player.rect):

                self.state.boss_active = True

                self.state.message = "Появился босс!"
                self.state.message_timer = 2.2

                boss = self.state.boss

                if boss is not None:
                    self.sound.play(
                        f"{boss.sprite_key}_spawn"
                    )

        # Обновление босса.
        boss = self.state.boss

        if (
            self.state.boss_active
            and boss is not None
            and boss.is_alive
        ):

            incoming_damage = boss.update_ai(
                player,
                dt,
                self.physics,
                world,
            )

            if boss.attack_started_this_frame:
                self.sound.play("enemy_attack")

            if incoming_damage:
                self._damage_player(incoming_damage)

        # Проверяем победу.
        if (
            self.state.phase is GamePhase.PLAYING
            and self.state.boss_active
            and boss is not None
            and not boss.is_alive
        ):

            self.state.phase = GamePhase.VICTORY

            self.sound.play("victory")

            self.sound.play_music_for_phase(
                GamePhase.VICTORY
            )

        self.check_defeat()

    def _update_footsteps(self, dt: float) -> None:

        self._footstep_timer -= dt

        if self._footstep_timer <= 0:

            self.sound.play("footstep")

            self._footstep_timer = self.FOOTSTEP_INTERVAL

    def _player_attack(self) -> None:

        player = self.state.player

        if player is None:
            return

        attack_rect = player.attack()

        if attack_rect is None:
            return

        # Звук атаки воспроизводится даже при промахе.
        self.sound.play("player_attack")

        for mob in self.state.mobs:

            if not mob.is_alive:
                continue

            if attack_rect.colliderect(mob.rect):

                killed = mob.get_hit(player.damage)

                if killed:

                    player.heal(1)

                    self.state.score += 1
                    self.state.kills += 1

                    # Звук смерти конкретного вида моба.
                    self.sound.play(
                        f"{mob.sprite_key}_death"
                    )

                else:
                    self.sound.play("enemy_hit")

        # Проверка попадания по боссу.
        boss = self.state.boss

        if (
            self.state.boss_active
            and boss is not None
            and boss.is_alive
        ):

            if attack_rect.colliderect(boss.rect):

                killed = boss.get_hit(player.damage)

                if killed:

                    self.state.score += 1
                    self.state.kills += 1

                    self.sound.play("boss_death")

                else:
                    self.sound.play("enemy_hit")

    def _damage_player(self, damage: int) -> None:

        player = self.state.player

        if player is None or not player.is_alive:
            return

        killed = player.get_hit(damage)

        if killed:
            self.sound.play("player_death")
        else:
            self.sound.play("player_hit")

    def render(self) -> None:

        buttons = self.menu_controller.get_buttons(
            self.screen.get_size(),
            self.state.phase,
        )

        self.view.draw(
            self.screen,
            self.state,
            buttons,
        )

        pygame.display.flip()

    def start_new_game(self) -> None:

        level = self.level_generator.generate()

        player = Player(
            level.world.start_position.x
            - self.config.PLAYER_WIDTH / 2,

            level.world.start_position.y
            - self.config.PLAYER_HEIGHT / 2,
        )

        self.state = GameState(
            phase=GamePhase.PLAYING,
            player=player,
            world=level.world,
            mobs=level.mobs,
            boss=level.boss,
            boss_active=False,
            is_running=True,
        )

        self._footstep_timer = 0.0

        self.input_controller.clear()

        self.sound.play_music_for_phase(
            GamePhase.PLAYING
        )

    def pause_game(self) -> None:

        if self.state.phase is GamePhase.PLAYING:

            self.state.phase = GamePhase.PAUSED

            self.input_controller.clear()

            self.sound.play_music_for_phase(
                GamePhase.PAUSED
            )

    def resume_game(self) -> None:

        if self.state.phase is GamePhase.PAUSED:

            self.state.phase = GamePhase.PLAYING

            self.sound.play_music_for_phase(
                GamePhase.PLAYING
            )

    def check_victory(self) -> bool:

        boss = self.state.boss

        if (
            self.state.boss_active
            and boss is not None
            and not boss.is_alive
        ):

            self.state.phase = GamePhase.VICTORY

            return True

        return False

    def check_defeat(self) -> bool:

        player = self.state.player

        if player is not None and not player.is_alive:

            self.state.phase = GamePhase.DEFEAT

            self.sound.play("defeat")

            self.sound.play_music_for_phase(
                GamePhase.DEFEAT
            )

            return True

        return False
