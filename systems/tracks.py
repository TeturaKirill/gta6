import pygame
from pygame import Vector2
from constants import CHUNK_SIZE, TRACK_LIFETIME_MS, TRACK_SPACING


class TrackSystem:
    def __init__(self, chunk_manager):
        self.chunk_manager = chunk_manager
        self.tracks = {}   # (cx, cy) -> [(x, y, timestamp), ...]
        self.last_pos = None

    def update(self, car):
        if self.last_pos is None:
            self.last_pos = Vector2(car.pos)

        if abs(car.speed) <= 0.3:
            return

        moved = (car.pos - self.last_pos).length()
        while moved >= TRACK_SPACING:
            t = TRACK_SPACING / moved
            step_pos = self.last_pos + (car.pos - self.last_pos) * t
            self._add_tracks(step_pos, car.angle)
            self.last_pos = step_pos
            moved = (car.pos - self.last_pos).length()

    def _add_tracks(self, pos, angle):
        now = pygame.time.get_ticks()
        rad = __import__("math").radians(angle)
        cos_a, sin_a = __import__("math").cos(rad), __import__("math").sin(rad)
        for side in (-12, 12):
            lx = -20 * cos_a - side * (-sin_a)
            ly = -20 * sin_a + side * cos_a
            wx, wy = pos.x + lx, pos.y + ly
            key = (int(wx // CHUNK_SIZE), int(wy // CHUNK_SIZE))
            if key in self.chunk_manager.loaded:
                self.tracks.setdefault(key, []).append((wx, wy, now))

    def cleanup(self):
        now = pygame.time.get_ticks()
        for key in list(self.tracks.keys()):
            self.tracks[key] = [
                p for p in self.tracks[key] if now - p[2] < TRACK_LIFETIME_MS
            ]
            if not self.tracks[key]:
                del self.tracks[key]