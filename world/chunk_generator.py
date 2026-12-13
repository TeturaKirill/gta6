import random
import pygame
from constants import CHUNK_SIZE, BUILDING_PALETTE


class ChunkGenerator:
    def generate(self, cx, cy):
        rng = random.Random(self._seed(cx, cy))
        bx = cx * CHUNK_SIZE + 80
        by = cy * CHUNK_SIZE + 80
        building = pygame.Rect(bx, by, 240, 240)
        color = rng.choice(BUILDING_PALETTE)
        return building, color

    @staticmethod
    def _seed(cx, cy):
        return (cx * 73856093) ^ (cy * 19349663)