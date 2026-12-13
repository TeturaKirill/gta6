import pygame


class CollisionDetector:
    def __init__(self, chunk_manager, hitbox_size=30):
        self.chunk_manager = chunk_manager
        self.hitbox_size = hitbox_size

    def is_blocked(self, pos):
        box = pygame.Rect(0, 0, self.hitbox_size, self.hitbox_size)
        box.center = (int(pos.x), int(pos.y))
        for b in self.chunk_manager.buildings.values():
            if box.colliderect(b):
                return True
        return False