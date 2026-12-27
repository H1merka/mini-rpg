import math
from dataclasses import dataclass, field

import pygame


@dataclass
class PhysicsBody:
    x: float
    y: float
    width: int
    height: int
    velocity: pygame.Vector2 = field(default_factory=pygame.Vector2)

    @property
    def position(self) -> pygame.Vector2:
        return pygame.Vector2(self.x, self.y)

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(round(self.x), round(self.y), self.width, self.height)

    def set_position(self, position: pygame.Vector2) -> None:
        self.x = float(position.x)
        self.y = float(position.y)


class PhysicsSystem:
    MAX_STEP = 6.0

    def move_unit(self, unit, direction, dt: float, world) -> None:
        vector = pygame.Vector2(direction)
        if vector.length_squared() > 1:
            vector = vector.normalize()
        self.move_body(unit.body, vector * float(unit.speed) * max(0.0, dt), world)

    def move_body(self, body: PhysicsBody, displacement: pygame.Vector2, world) -> None:
        if displacement.length_squared() == 0:
            body.velocity.update(0, 0)
            return

        dx = float(displacement.x)
        dy = float(displacement.y)
        start = body.position
        self._move_axis(body, dx, "x", world)
        moved_x = body.x - start.x
        self._move_axis(body, dy, "y", world)
        moved_y = body.y - start.y
        body.velocity.update(moved_x, moved_y)

    def _move_axis(self, body: PhysicsBody, amount: float, axis: str, world) -> None:
        if amount == 0:
            return
        steps = max(1, math.ceil(abs(amount) / self.MAX_STEP))
        step = amount / steps
        for _ in range(steps):
            old = body.x if axis == "x" else body.y
            if axis == "x":
                body.x += step
            else:
                body.y += step

            if not world.is_walkable_rect(body.rect):
                if axis == "x":
                    body.x = old
                else:
                    body.y = old
                break
