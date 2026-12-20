import math
import random
import pygame
from pygame import Vector2
from entities.police import PoliceCar
from constants import CHUNK_SIZE, COP_COUNT


class PoliceManager:
    def __init__(self, collision):
        self.collision = collision
        self.cops = []
        self.last_spawn = 0
        self.rng = random.Random()

    def update(self, player, director):
        now = pygame.time.get_ticks()
        self.cops = [c for c in self.cops
                     if (c.pos - player.pos).length() < 1700]

        chasing = director.chasing
        if chasing and len(self.cops) < COP_COUNT and now - self.last_spawn > 1600:
            self._spawn(player)
            self.last_spawn = now

        for cop in self.cops:
            cop.update(player, self.collision, self.cops, chasing)

    def _spawn(self, player):
        ang = math.radians(self.rng.uniform(0, 360))
        base = player.pos + Vector2(math.cos(ang), math.sin(ang)) * \
            self.rng.uniform(700, 1000)
        vx = round(base.x / CHUNK_SIZE) * CHUNK_SIZE
        hy = round(base.y / CHUNK_SIZE) * CHUNK_SIZE
        if abs(base.x - vx) < abs(base.y - hy):
            pos = Vector2(vx + self.rng.uniform(-35, 35), base.y)
        else:
            pos = Vector2(base.x, hy + self.rng.uniform(-35, 35))
        if self.collision.is_blocked(pos):
            return
        angle = math.degrees(math.atan2(player.pos.y - pos.y,
                                        player.pos.x - pos.x))
        self.cops.append(PoliceCar(pos, angle))