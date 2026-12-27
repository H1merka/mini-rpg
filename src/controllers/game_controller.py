"""Главный игровой цикл и координация моделей, контроллеров и представлений."""

import pygame

from src.controllers.input_controller import InputController
from src.controllers.menu_controller import MenuController
from src.models.game_state import GamePhase, GameState
from src.models.physics import PhysicsSystem
from src.models.units import Player
from src.models.world import LevelGenerator
from src.settings import GameConfig
from src.views.main_view import MainView
from src.views.sound_manager import SoundManager


class MainLoop:
    def __init__(self) -> None:
        self.config = GameConfig
        self.screen = pygame.display.set_mode(
            (self.config.SCREEN_WIDTH, self.config.SCREEN_HEIGHT)
        )
        pygame.display.set_caption(self.config.GAME_NAME)
        self.clock = pygame.time.Clock()

        self.state = GameState()
        self.input_controller = InputController()
        self.menu_controller = MenuController()
        self.physics = PhysicsSystem()
        self.level_generator = LevelGenerator()
        self.view = MainView()
        self.sound = SoundManager()

    def run(self) -> None:
        while self.state.is_running:
            dt = min(self.clock.tick(self.config.FPS) / 1000.0, 0.05)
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
                    self.pause_game()
            else:
                action = self.menu_controller.handle_menu_input(
                    event, self.state, self.screen.get_size()
                )
                if action:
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
            self.input_controller.clear()
            self.sound.play_music_for_phase(GamePhase.MAIN_MENU)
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
            self.state.message_timer = max(0.0, self.state.message_timer - dt)
            if self.state.message_timer == 0:
                self.state.message = ""

        player.update(dt)
        movement = self.input_controller.handle_player_movement()
        if movement.length_squared() > 0:
            player.set_facing(movement)
            self.physics.move_unit(player, movement, dt, world)
        else:
            player.body.velocity.update(0, 0)

        if self.input_controller.consume_attack_request():
            self._player_attack()

        remaining_mobs = []
        for mob in self.state.mobs:
            if mob.is_alive:
                incoming_damage = mob.update_ai(player, dt, self.physics, world)
                if incoming_damage:
                    self._damage_player(incoming_damage)
                remaining_mobs.append(mob)
            else:
                mob.update(dt)
                if mob.death_animation_timer > 0:
                    remaining_mobs.append(mob)
        self.state.mobs = remaining_mobs

        if not self.state.mobs and not self.state.boss_active:
            if world.boss_trigger_rect.colliderect(player.rect):
                self.state.boss_active = True
                self.state.message = "Появился босс!"
                self.state.message_timer = 2.2
                self.sound.play("boss_spawn")

        boss = self.state.boss
        if self.state.boss_active and boss is not None and boss.is_alive:
            incoming_damage = boss.update_ai(player, dt, self.physics, world)
            if incoming_damage:
                self._damage_player(incoming_damage)

        # Босс может погибнуть непосредственно от удара игрока в начале кадра.
        # Поэтому проверка победы не должна находиться только внутри update_ai.
        if (self.state.phase is GamePhase.PLAYING and self.state.boss_active
                and boss is not None and not boss.is_alive):
            self.state.phase = GamePhase.VICTORY
            self.sound.play("victory")
            self.sound.play_music_for_phase(GamePhase.VICTORY)

        self.check_defeat()

    def _player_attack(self) -> None:
        player = self.state.player
        if player is None:
            return
        attack_rect = player.attack()
        if attack_rect is None:
            return
        self.sound.play("player_attack")

        kept_mobs = []
        for mob in self.state.mobs:
            if mob.is_alive and attack_rect.colliderect(mob.rect):
                killed = mob.get_hit(player.damage)
                self.sound.play("enemy_hit")
                if killed:
                    player.heal(1)
                    self.state.score += 1
                    self.state.kills += 1
                    self.sound.play("enemy_death")
            kept_mobs.append(mob)
        self.state.mobs = kept_mobs

        boss = self.state.boss
        if self.state.boss_active and boss is not None and boss.is_alive:
            if attack_rect.colliderect(boss.rect):
                if boss.get_hit(player.damage):
                    self.state.score += 1
                    self.state.kills += 1
                    self.sound.play("boss_death")
                else:
                    self.sound.play("enemy_hit")

    def _damage_player(self, damage: int) -> None:
        player = self.state.player
        if player is None or not player.is_alive:
            return
        if player.get_hit(damage):
            self.sound.play("player_death")
        else:
            self.sound.play("player_hit")

    def render(self) -> None:
        buttons = self.menu_controller.get_buttons(self.screen.get_size(), self.state.phase)
        self.view.draw(self.screen, self.state, buttons)
        pygame.display.flip()

    def start_new_game(self) -> None:
        level = self.level_generator.generate()
        player = Player(
            level.world.start_position.x - self.config.PLAYER_WIDTH / 2,
            level.world.start_position.y - self.config.PLAYER_HEIGHT / 2,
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
        self.input_controller.clear()
        self.sound.play_music_for_phase(GamePhase.PLAYING)

    def pause_game(self) -> None:
        if self.state.phase is GamePhase.PLAYING:
            self.state.phase = GamePhase.PAUSED
            self.input_controller.clear()
            self.sound.play_music_for_phase(GamePhase.PAUSED)

    def resume_game(self) -> None:
        if self.state.phase is GamePhase.PAUSED:
            self.state.phase = GamePhase.PLAYING
            self.sound.play_music_for_phase(GamePhase.PLAYING)

    def check_victory(self) -> bool:
        boss = self.state.boss
        if self.state.boss_active and boss is not None and not boss.is_alive:
            self.state.phase = GamePhase.VICTORY
            return True
        return False

    def check_defeat(self) -> bool:
        player = self.state.player
        if player is not None and not player.is_alive:
            self.state.phase = GamePhase.DEFEAT
            self.sound.play("defeat")
            self.sound.play_music_for_phase(GamePhase.DEFEAT)
            return True
        return False
