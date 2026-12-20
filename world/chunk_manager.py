from world.chunk_generator import ChunkGenerator
from constants import CHUNK_SIZE, VIEW_RADIUS, CLEAN_DIST


class ChunkManager:
    def __init__(self):
        self.generator = ChunkGenerator()
        self.chunks = {}
        self.loaded = set()

    def update(self, player_pos):
        cx0 = int(player_pos.x // CHUNK_SIZE)
        cy0 = int(player_pos.y // CHUNK_SIZE)

        for dx in range(-VIEW_RADIUS, VIEW_RADIUS + 1):
            for dy in range(-VIEW_RADIUS, VIEW_RADIUS + 1):
                key = (cx0 + dx, cy0 + dy)
                if key not in self.loaded:
                    self.chunks[key] = self.generator.generate(*key)
                    self.loaded.add(key)

        for key in list(self.loaded):
            if abs(key[0] - cx0) > CLEAN_DIST or abs(key[1] - cy0) > CLEAN_DIST:
                del self.chunks[key]
                self.loaded.discard(key)

    def solids_near(self, pos):
        cx = int(pos.x // CHUNK_SIZE)
        cy = int(pos.y // CHUNK_SIZE)
        result = []
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                chunk = self.chunks.get((cx + dx, cy + dy))
                if chunk:
                    result.extend(chunk["solids"])
        return result