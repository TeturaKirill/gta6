import math
from pygame import Vector2


class ContactResolver:
    RADIUS = 12
    RESTITUTION = 0.45

    def __init__(self, collision):
        self.collision = collision
        self.busted = False

    def resolve(self, player, cops):
        self.busted = False
        for cop in cops:
            if self._resolve_pair(player, cop):
                self.busted = True
        for i in range(len(cops)):
            for j in range(i + 1, len(cops)):
                self._resolve_pair(cops[i], cops[j])

    def _resolve_pair(self, a, b):
        delta = a.pos - b.pos
        dist = delta.length()
        min_dist = self.RADIUS * 2
        if dist >= min_dist:
            return False
        n = delta / dist if dist > 0.001 else Vector2(1, 0)
        overlap = min_dist - dist
        self._separate(a, n, overlap / 2 + 0.2)
        self._separate(b, -n, overlap / 2 + 0.2)
        relative = (a.velocity - b.velocity).dot(n)
        if relative < 0:
            impulse = -(1 + self.RESTITUTION) * relative / 2
            a.velocity = a.velocity + n * impulse
            b.velocity = b.velocity - n * impulse
            self._sync_speed(a)
            self._sync_speed(b)
        return True

    def _separate(self, car, direction, amount):
        new_pos = car.pos + direction * amount
        if not self.collision.is_blocked(new_pos):
            car.pos = new_pos

    def _sync_speed(self, car):
        rad = math.radians(car.angle)
        forward = Vector2(math.cos(rad), math.sin(rad))
        car.speed = max(-car.max_reverse_speed,
                        min(car.max_speed, car.velocity.dot(forward)))