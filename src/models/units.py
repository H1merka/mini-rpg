import pygame


class Unit:
    def __init__(self, health, speed, x, y, width, height, damage, hit_range, reload_time):
        self.health = health
        self.speed = speed
        self.area = pygame.Rect((x, y), (width, height))
        self.is_alive = True
        self.damage = damage
        self.hit_range = hit_range
        self.reload_time = reload_time
        self.is_attack = False
        self.attack_timer = 0

    def get_hit(self, value):
        self.health -= value
        if self.health <= 0:
            self.is_alive = False

    def move(self, dx, dy):
        self.area.move_ip(dx * self.speed, dy * self.speed)

    @property
    def check_alive(self):
        return self.is_alive

    def update(self, dt):
        if self.attack_timer > 0:
            self.attack_timer = max(0.0, self.attack_timer - dt)

    @property
    def can_attack(self):
        return self.attack_timer == 0.0

    @property
    def is_attacking_now(self):
        if not self.can_attack:
            return False

        self.attack_timer = self.attack_cooldown
        self.is_attacking = True
        return True


class Rogue(Unit):
    def attack(self, dx, dy):
        if self.is_attacking_now:
            pass


class Wizard(Unit):
    def attack(self):
        if self.is_attacking_now:
            pass


class Valkyrie(Unit):
    def attack(self):
        if self.is_attacking_now:
            pass