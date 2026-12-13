from world.chunk_generator import ChunkGenerator
from constants import CHUNK_SIZE, VIEW_RADIUS, CLEAN_DIST


class ChunkManager:
    def __init__(self):
        self.generator = ChunkGenerator()
        self.buildings = {}   # (cx, cy) -> pygame.Rect
        self.colors = {}      # (cx, cy) -> color
        self.loaded = set()

    def update(self, player_pos):
        cx0 = int(player_pos.x // CHUNK_SIZE)
        cy0 = int(player_pos.y // CHUNK_SIZE)

        for dx in range(-VIEW_RADIUS, VIEW_RADIUS + 1):
            for dy in range(-VIEW_RADIUS, VIEW_RADIUS + 1):
                key = (cx0 + dx, cy0 + dy)
                if key not in self.loaded:
                    self._load(key)

        for key in list(self.loaded):
            if abs(key[0] - cx0) > CLEAN_DIST or abs(key[1] - cy0) > CLEAN_DIST:
                self._unload(key)

    def _load(self, key):
        cx, cy = key
        building, color = self.generator.generate(cx, cy)
        self.buildings[key] = building
        self.colors[key] = color
        self.loaded.add(key)

    def _unload(self, key):
        del self.buildings[key]
        del self.colors[key]
        self.loaded.discard(key)