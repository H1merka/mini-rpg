from __future__ import annotations

import math
import random

import pygame

from src.models.physics import PhysicsBody
from src.settings import GameConfig


class Unit:

    def __init__(
        self,
        *,
        x: float,
        y: float,
        width: int,
        height: int,
        health: int,
        speed: float,
        damage: int,
        sprite_key: str,
    ) -> None:

        self.body = PhysicsBody(
            x,
            y,
            width,
            height,
        )

        self.max_health = int(health)
        self.health = int(health)

        self.speed = float(speed)
        self.damage = int(damage)

        self.sprite_key = sprite_key

        self.is_alive = True

        self.facing = "right"

        self.attack_animation_timer = 0.0
        self.attack_animation_duration = 0.0

        self.attack_started_this_frame = False

        self.death_animation_timer = 0.0
        self.damage_flash_timer = 0.0
        self.movement_animation_timer = 0.0

    @property
    def rect(self) -> pygame.Rect:
        return self.body.rect

    @property
    def center(self) -> pygame.Vector2:
        return pygame.Vector2(self.rect.center)

    @property
    def check_alive(self) -> bool:
        return self.is_alive

    @property
    def animation_state(self) -> str:

        if not self.is_alive:
            return "death"

        if self.attack_animation_timer > 0:
            return "attack"

        if self.body.velocity.length_squared() > 0.5:
            return "move"

        return "idle"

    def set_facing(self, direction: pygame.Vector2) -> None:

        if (
            abs(direction.x) >= abs(direction.y)
            and abs(direction.x) > 0.01
        ):

            self.facing = (
                "right"
                if direction.x >= 0
                else "left"
            )

    def start_attack_animation(self, duration: float) -> None:

        duration = max(0.0, float(duration))

        self.attack_animation_duration = duration
        self.attack_animation_timer = duration

        self.attack_started_this_frame = True

    def get_hit(self, value: int) -> bool:

        if not self.is_alive:
            return False

        self.health = max(
            0,
            self.health - max(0, int(value)),
        )

        self.damage_flash_timer = 0.16

        if self.health == 0:

            self.is_alive = False

            self.death_animation_timer = (
                GameConfig.DEATH_ANIMATION_TIME
            )

            self.body.velocity.update(0, 0)

            return True

        return False

    def heal(self, value: int) -> None:

        if self.is_alive:

            self.health = min(
                self.max_health,
                self.health + max(0, int(value)),
            )

    def update(self, dt: float) -> None:

        dt = max(0.0, float(dt))

        self.attack_started_this_frame = False

        self.attack_animation_timer = max(
            0.0,
            self.attack_animation_timer - dt,
        )

        self.death_animation_timer = max(
            0.0,
            self.death_animation_timer - dt,
        )

        self.damage_flash_timer = max(
            0.0,
            self.damage_flash_timer - dt,
        )

        self.movement_animation_timer += dt


class Player(Unit):

    def __init__(self, x: float, y: float) -> None:

        super().__init__(
            x=x,
            y=y,
            width=GameConfig.PLAYER_WIDTH,
            height=GameConfig.PLAYER_HEIGHT,
            health=GameConfig.PLAYER_MAX_HP,
            speed=GameConfig.PLAYER_SPEED,
            damage=GameConfig.PLAYER_DAMAGE,
            sprite_key="player",
        )

        self.attack_range = float(
            GameConfig.PLAYER_ATTACK_RANGE
        )

        self.attack_cooldown = float(
            GameConfig.PLAYER_ATTACK_COOLDOWN
        )

        self.attack_timer = 0.0

    def update(self, dt: float) -> None:

        super().update(dt)

        self.attack_timer = max(
            0.0,
            self.attack_timer - max(0.0, dt),
        )

    def create_attack_rect(self) -> pygame.Rect:

        width = 54
        height = 50

        rect = self.rect

        if self.facing == "left":

            return pygame.Rect(
                rect.left - width + 5,
                rect.centery - height // 2,
                width,
                height,
            )

        return pygame.Rect(
            rect.right - 5,
            rect.centery - height // 2,
            width,
            height,
        )

    def attack(self) -> pygame.Rect | None:

        if not self.is_alive or self.attack_timer > 0:
            return None

        self.attack_timer = self.attack_cooldown

        self.start_attack_animation(
            GameConfig.PLAYER_ATTACK_ANIMATION_TIME
        )

        return self.create_attack_rect()


class Enemy(Unit):

    def __init__(
        self,
        *,
        x: float,
        y: float,
        width: int,
        height: int,
        health: int,
        speed: float,
        damage: int,
        attack_range: float,
        attack_cooldown: float,
        hit_chance: float,
        sprite_key: str,
    ) -> None:

        super().__init__(
            x=x,
            y=y,
            width=width,
            height=height,
            health=health,
            speed=speed,
            damage=damage,
            sprite_key=sprite_key,
        )

        self.attack_range = float(attack_range)
        self.attack_cooldown = float(attack_cooldown)

        self.attack_timer = random.uniform(
            0.15,
            self.attack_cooldown * 0.55,
        )

        self.hit_chance = max(
            0.0,
            min(1.0, float(hit_chance)),
        )

    def update(self, dt: float) -> None:

        super().update(dt)

        self.attack_timer = max(
            0.0,
            self.attack_timer - max(0.0, dt),
        )

    def _attack_rect(self) -> pygame.Rect:

        length = int(self.attack_range)

        thickness = max(
            34,
            self.rect.height + 8,
        )

        if self.facing == "left":

            return pygame.Rect(
                self.rect.left - length,
                self.rect.centery - thickness // 2,
                length,
                thickness,
            )

        return pygame.Rect(
            self.rect.right,
            self.rect.centery - thickness // 2,
            length,
            thickness,
        )

    def update_ai(
        self,
        player: Player,
        dt: float,
        physics,
        world,
    ) -> int:

        if not self.is_alive or not player.is_alive:

            self.body.velocity.update(0, 0)

            return 0

        self.update(dt)

        direction = player.center - self.center
        distance = direction.length()

        if distance <= self.attack_range:

            self.body.velocity.update(0, 0)

            self.set_facing(direction)

            if self.attack_timer <= 0:

                self.attack_timer = self.attack_cooldown

                self.start_attack_animation(0.20)

                if random.random() <= self.hit_chance:
                    return self.damage

            return 0

        if distance > 0:

            direction.normalize_ip()

            self.set_facing(direction)

            physics.move_unit(
                self,
                direction,
                dt,
                world,
            )

        return 0


class Mob(Enemy):
    pass


class Slime(Mob):

    def __init__(self, x: float, y: float) -> None:

        super().__init__(
            x=x,
            y=y,
            width=34,
            height=30,
            health=34,
            speed=158,
            damage=5,
            attack_range=34,
            attack_cooldown=0.72,
            hit_chance=0.78,
            sprite_key="slime",
        )


class Skeleton(Mob):

    def __init__(self, x: float, y: float) -> None:

        super().__init__(
            x=x,
            y=y,
            width=36,
            height=42,
            health=58,
            speed=92,
            damage=12,
            attack_range=76,
            attack_cooldown=1.55,
            hit_chance=0.86,
            sprite_key="skeleton",
        )


class Boss(Enemy):

    def __init__(
        self,
        *,
        x: float,
        y: float,
        sprite_key: str,
        health: int,
        speed: float,
        damage: int,
        attack_range: float,
        attack_cooldown: float,
        hit_chance: float,
        size: tuple[int, int],
    ) -> None:

        super().__init__(
            x=x,
            y=y,
            width=size[0],
            height=size[1],
            health=health,
            speed=speed,
            damage=damage,
            attack_range=attack_range,
            attack_cooldown=attack_cooldown,
            hit_chance=hit_chance,
            sprite_key=sprite_key,
        )

        self.attack_effect_timer = 0.0
        self.attack_effect_rect: pygame.Rect | None = None
        self.attack_effect_kind = "rect"

    def update(self, dt: float) -> None:

        super().update(dt)

        self.attack_effect_timer = max(
            0.0,
            self.attack_effect_timer - max(0.0, dt),
        )

        if self.attack_effect_timer == 0:
            self.attack_effect_rect = None


class RogueBoss(Boss):

    def __init__(self, x: float, y: float) -> None:

        super().__init__(
            x=x,
            y=y,
            sprite_key="rogue",
            health=210,
            speed=142,
            damage=18,
            attack_range=225,
            attack_cooldown=2.15,
            hit_chance=0.84,
            size=(48, 52),
        )

        self.dash_remaining = 0.0
        self.dash_direction = pygame.Vector2()

        self.dash_hit_applied = False
        self.dash_speed = 610.0

    def _start_dash(self, target: Player) -> None:

        direction = target.center - self.center

        if direction.length_squared() == 0:
            direction.update(1, 0)

        direction.normalize_ip()

        self.set_facing(direction)

        start = self.center
        end = start + direction * 150

        half_width = 28

        left = round(min(start.x, end.x) - half_width)
        top = round(min(start.y, end.y) - half_width)

        right = round(max(start.x, end.x) + half_width)
        bottom = round(max(start.y, end.y) + half_width)

        self.attack_effect_rect = pygame.Rect(
            left,
            top,
            max(1, right - left),
            max(1, bottom - top),
        )

        self.attack_effect_kind = "rect"
        self.attack_effect_timer = 0.30

        self.dash_direction = direction

        self.dash_remaining = 0.24
        self.dash_hit_applied = False

        self.dash_speed = 610.0

        self.attack_timer = self.attack_cooldown

        self.start_attack_animation(0.30)

    def update_ai(
        self,
        player: Player,
        dt: float,
        physics,
        world,
    ) -> int:

        if not self.is_alive or not player.is_alive:
            return 0

        self.update(dt)

        if self.dash_remaining > 0:

            dash_dt = min(
                max(0.0, dt),
                self.dash_remaining,
            )

            physics.move_body(
                self.body,
                self.dash_direction * self.dash_speed * dash_dt,
                world,
            )

            self.dash_remaining = max(
                0.0,
                self.dash_remaining - max(0.0, dt),
            )

            if (
                not self.dash_hit_applied
                and self.attack_effect_rect is not None
                and self.attack_effect_rect.colliderect(player.rect)
            ):

                self.dash_hit_applied = True

                return (
                    self.damage
                    if random.random() <= self.hit_chance
                    else 0
                )

            return 0

        direction = player.center - self.center
        distance = direction.length()

        if (
            distance <= self.attack_range
            and self.attack_timer <= 0
        ):

            self._start_dash(player)

            if (
                self.attack_effect_rect
                and self.attack_effect_rect.colliderect(player.rect)
            ):

                self.dash_hit_applied = True

                return (
                    self.damage
                    if random.random() <= self.hit_chance
                    else 0
                )

            return 0

        if distance > 0:

            direction.normalize_ip()

            self.set_facing(direction)

            physics.move_unit(
                self,
                direction,
                dt,
                world,
            )

        return 0


class WizardBoss(Boss):

    def __init__(self, x: float, y: float) -> None:

        super().__init__(
            x=x,
            y=y,
            sprite_key="wizard",
            health=340,
            speed=48,
            damage=22,
            attack_range=175,
            attack_cooldown=3.0,
            hit_chance=0.88,
            size=(54, 60),
        )

        self.area_radius = 178
        self.attack_effect_kind = "circle"

    def update_ai(
        self,
        player: Player,
        dt: float,
        physics,
        world,
    ) -> int:

        if not self.is_alive or not player.is_alive:
            return 0

        self.update(dt)

        direction = player.center - self.center
        distance = direction.length()

        if (
            distance <= self.attack_range
            and self.attack_timer <= 0
        ):

            self.attack_timer = self.attack_cooldown

            self.start_attack_animation(0.55)

            self.attack_effect_timer = 0.48

            self.attack_effect_rect = pygame.Rect(
                round(self.center.x - self.area_radius),
                round(self.center.y - self.area_radius),
                self.area_radius * 2,
                self.area_radius * 2,
            )

            self.attack_effect_kind = "circle"

            if (
                distance <= self.area_radius
                and random.random() <= self.hit_chance
            ):
                return self.damage

            return 0

        if (
            distance > self.attack_range * 0.82
            and distance > 0
        ):

            direction.normalize_ip()

            self.set_facing(direction)

            physics.move_unit(
                self,
                direction,
                dt,
                world,
            )

        else:
            self.body.velocity.update(0, 0)

        return 0


class ValkyrieBoss(Boss):

    def __init__(self, x: float, y: float) -> None:

        super().__init__(
            x=x,
            y=y,
            sprite_key="valkyrie",
            health=275,
            speed=105,
            damage=16,
            attack_range=250,
            attack_cooldown=2.25,
            hit_chance=0.86,
            size=(52, 56),
        )

        self.melee_range = 108

    def update_ai(
        self,
        player: Player,
        dt: float,
        physics,
        world,
    ) -> int:

        if not self.is_alive or not player.is_alive:
            return 0

        self.update(dt)

        direction = player.center - self.center
        distance = direction.length()

        if (
            distance <= self.attack_range
            and self.attack_timer <= 0
        ):

            self.attack_timer = self.attack_cooldown

            self.start_attack_animation(0.38)

            self.attack_effect_timer = 0.30

            self.set_facing(direction)

            target_in_zone = False

            if distance <= self.melee_range:

                width, height = 96, 86

                if self.facing == "left":

                    self.attack_effect_rect = pygame.Rect(
                        self.rect.left - width + 8,
                        self.rect.centery - height // 2,
                        width,
                        height,
                    )

                else:

                    self.attack_effect_rect = pygame.Rect(
                        self.rect.right - 8,
                        self.rect.centery - height // 2,
                        width,
                        height,
                    )

                target_in_zone = (
                    self.attack_effect_rect.colliderect(player.rect)
                )

            else:

                center = self.center

                line_length = min(
                    distance + 28,
                    self.attack_range,
                )

                direction.normalize_ip()

                end = center + direction * line_length

                padding = 22

                left = round(min(center.x, end.x) - padding)
                top = round(min(center.y, end.y) - padding)

                right = round(max(center.x, end.x) + padding)
                bottom = round(max(center.y, end.y) + padding)

                self.attack_effect_rect = pygame.Rect(
                    left,
                    top,
                    right - left,
                    bottom - top,
                )

                px, py = player.center.x, player.center.y

                vx = end.x - center.x
                vy = end.y - center.y

                length_squared = vx * vx + vy * vy

                projection = (
                    0.0
                    if length_squared == 0
                    else (
                        (px - center.x) * vx
                        + (py - center.y) * vy
                    ) / length_squared
                )

                projection = max(
                    0.0,
                    min(1.0, projection),
                )

                nearest_x = center.x + projection * vx
                nearest_y = center.y + projection * vy

                target_in_zone = (
                    math.hypot(
                        px - nearest_x,
                        py - nearest_y,
                    ) <= 42
                )

            self.attack_effect_kind = "rect"

            if (
                target_in_zone
                and random.random() <= self.hit_chance
            ):
                return self.damage

            return 0

        if distance > 92 and distance > 0:

            direction.normalize_ip()

            self.set_facing(direction)

            physics.move_unit(
                self,
                direction,
                dt,
                world,
            )

        else:
            self.body.velocity.update(0, 0)

        return 0


BOSS_TYPES = (
    RogueBoss,
    WizardBoss,
    ValkyrieBoss,
)

MOB_TYPES = (
    Slime,
    Skeleton,
)
