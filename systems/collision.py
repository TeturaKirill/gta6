import pygame


class CollisionDetector:
    def __init__(self, chunk_manager, roadblocks=None, hitbox_size=30):
        self.chunk_manager = chunk_manager
        self.roadblocks = roadblocks
        self.hitbox_size = hitbox_size

    def _solids(self, pos):
        solids = self.chunk_manager.solids_near(pos)
        if self.roadblocks:
            for rect in self.roadblocks.rects():
                if abs(rect.centerx - pos.x) < 600 and abs(rect.centery - pos.y) < 600:
                    solids.append(rect)
        return solids

    def is_blocked(self, pos):
        box = pygame.Rect(0, 0, self.hitbox_size, self.hitbox_size)
        box.center = (int(pos.x), int(pos.y))
        for rect in self._solids(pos):
            if box.colliderect(rect):
                return True
        return False

    def point_blocked(self, pos):
        px, py = int(pos.x), int(pos.y)
        for rect in self._solids(pos):
            if rect.collidepoint(px, py):
                return True
        return False

    def los_clear(self, a, b):
        d = b - a
        length = d.length()
        if length < 1:
            return True
        steps = int(length // 24) + 1
        for i in range(1, steps):
            if self.point_blocked(a + d * (i / steps)):
                return False
        return True