import pygame
from constants import (
    GRASS, ROAD, MARKING, TRACK_FRESH, TRACK_OLD,
    DARK, NAVY, WHITE, CHUNK_SIZE, VIEW_RADIUS,
)


class Renderer:
    def __init__(self, screen, camera):
        self.screen = screen
        self.camera = camera
        self.font = pygame.font.Font(None, 40)

    def clear(self):
        self.screen.fill(GRASS)

    def draw_roads(self, chunk_manager):
        cx0 = int(self.camera.offset.x // CHUNK_SIZE)
        cy0 = int(self.camera.offset.y // CHUNK_SIZE)

        for dx in range(-VIEW_RADIUS - 1, VIEW_RADIUS + 2):
            for dy in range(-VIEW_RADIUS - 1, VIEW_RADIUS + 2):
                rx = (cx0 + dx) * CHUNK_SIZE - 80
                ry = (cy0 + dy) * CHUNK_SIZE - 80
                sx, sy = self.camera.world_to_screen((rx, ry))
                pygame.draw.rect(self.screen, ROAD, (sx, sy, CHUNK_SIZE, 160))
                pygame.draw.rect(self.screen, ROAD, (sx, sy, 160, CHUNK_SIZE))
                for i in range(0, CHUNK_SIZE, 50):
                    pygame.draw.rect(self.screen, MARKING,
                                     (sx + i, sy + 78, 25, 4))
                    pygame.draw.rect(self.screen, MARKING,
                                     (sx + 78, sy + i, 4, 25))

    def draw_tracks(self, track_system):
        now = pygame.time.get_ticks()
        for pts in track_system.tracks.values():
            for (wx, wy, timestamp) in pts:
                age = now - timestamp
                if age < 500:
                    color = TRACK_FRESH
                else:
                    t = min((age - 500) / 500, 1.0)
                    color = (
                        int(TRACK_FRESH[0] + (TRACK_OLD[0] - TRACK_FRESH[0]) * t),
                        int(TRACK_FRESH[1] + (TRACK_OLD[1] - TRACK_FRESH[1]) * t),
                        int(TRACK_FRESH[2] + (TRACK_OLD[2] - TRACK_FRESH[2]) * t),
                    )
                sx, sy = self.camera.world_to_screen((wx, wy))
                pygame.draw.rect(self.screen, color,
                                 (int(sx) - 2, int(sy) - 2, 5, 5))

    def draw_buildings(self, chunk_manager):
        for key, building in chunk_manager.buildings.items():
            sx, sy = self.camera.world_to_screen((building.x, building.y))
            color = chunk_manager.colors[key]
            pygame.draw.rect(self.screen, DARK,
                             (sx + 8, sy + 8, 240, 240), border_radius=6)
            pygame.draw.rect(self.screen, color,
                             (sx, sy, 240, 240), border_radius=6)
            pygame.draw.rect(self.screen, NAVY,
                             (sx + 40, sy + 40, 160, 160), border_radius=4)

    def draw_car(self, car):
        turned = pygame.transform.rotozoom(car.image, -car.angle, 1)
        sx, sy = self.camera.world_to_screen((car.pos.x, car.pos.y))
        place = turned.get_rect(center=(sx, sy))
        self.screen.blit(turned, place)

    def draw_hud(self, car):
        txt = self.font.render(
            f"pos: ({int(car.pos.x)}, {int(car.pos.y)})", True, WHITE)
        self.screen.blit(txt, (10, 10))