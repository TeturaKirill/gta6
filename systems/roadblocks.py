import math
import random
import pygame
from pygame import Vector2
from constants import CHUNK_SIZE


class RoadblockManager:
    MIN_AHEAD = 700
    MAX_AHEAD = 1100
    MAX_BLOCKS = 3
    DESPAWN_DIST = 1600

    def __init__(self):
        self.blocks = []
        self.rng = random.Random()

    def update(self, player):
        self.blocks = [
            b for b in self.blocks
            if (Vector2(b["rect"].center) - player.pos).length() < self.DESPAWN_DIST
        ]

        if abs(player.speed) < 3 or len(self.blocks) >= self.MAX_BLOCKS:
            return
        if self._has_block_ahead(player):
            return
        self._spawn(player)

    def rects(self):
        return [b["rect"] for b in self.blocks]

    def _has_block_ahead(self, player):
        rad = math.radians(player.angle)
        forward = Vector2(math.cos(rad), math.sin(rad))
        for b in self.blocks:
            delta = Vector2(b["rect"].center) - player.pos
            if delta.length() < self.MAX_AHEAD + 300 and delta.dot(forward) > 0:
                return True
        return False

    def _spawn(self, player):
        rad = math.radians(player.angle)
        forward = Vector2(math.cos(rad), math.sin(rad))
        dist = self.rng.uniform(self.MIN_AHEAD, self.MAX_AHEAD)
        target = player.pos + forward * dist

        if abs(forward.x) > abs(forward.y):
            line = round(target.y / CHUNK_SIZE) * CHUNK_SIZE
            bx = round(target.x / CHUNK_SIZE) * CHUNK_SIZE + (70 if forward.x > 0 else -70)
            rect = pygame.Rect(bx - 20, line - 80, 40, 160)
            axis = "h"
        else:
            line = round(target.x / CHUNK_SIZE) * CHUNK_SIZE
            by = round(target.y / CHUNK_SIZE) * CHUNK_SIZE + (70 if forward.y > 0 else -70)
            rect = pygame.Rect(line - 80, by - 20, 160, 40)
            axis = "v"

        if rect.inflate(100, 100).collidepoint(int(player.pos.x), int(player.pos.y)):
            return
        self.blocks.append({"rect": rect, "axis": axis})