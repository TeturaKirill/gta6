import math
import pygame
from constants import (GRASS, ROAD, MARKING, TRACK_FRESH, TRACK_OLD, DARK,
                       NAVY, WHITE, SIDEWALK, WATER, TREE_DARK, LINE, RED,
                       BLUE, ORANGE, CHUNK_SIZE)

class Renderer:
    def __init__(self, screen):
        self.screen = screen
        self.canvas = None
        self.bounds = None
        self._camera = None
        self._car_sprite = None

    def draw(self, session):
        self._camera = session.camera
        if self.canvas is None:
            size = self._camera.canvas_size
            self.canvas = pygame.Surface((size, size))
            self.bounds = self.canvas.get_rect()
        self.canvas.fill(GRASS)
        self._draw_roads(session.chunk_manager)
        self._draw_chunks(session.chunk_manager)
        self._draw_tracks(session.track_system)
        self._draw_roadblocks(session.roadblocks)
        self._draw_police(session.police.cops)
        self._present(session.car, getattr(session, "bust", None))

    def _pt(self, x, y):
        return self._camera.world_to_canvas((x, y))

    def _draw_roads(self, chunk_manager):
        for (cx, cy) in chunk_manager.loaded:
            wx, wy = cx * CHUNK_SIZE - 80, cy * CHUNK_SIZE - 80
            sx, sy = self._pt(wx, wy)
            h = pygame.Rect(sx, sy, CHUNK_SIZE, 160)
            v = pygame.Rect(sx, sy, 160, CHUNK_SIZE)
            if h.colliderect(self.bounds):
                pygame.draw.rect(self.canvas, SIDEWALK, (sx, sy - 6, CHUNK_SIZE, 172))
                pygame.draw.rect(self.canvas, ROAD, h)
                for i in range(0, CHUNK_SIZE, 50):
                    pygame.draw.rect(self.canvas, MARKING, (sx + i, sy + 78, 25, 4))
            if v.colliderect(self.bounds):
                pygame.draw.rect(self.canvas, SIDEWALK, (sx - 6, sy, 172, CHUNK_SIZE))
                pygame.draw.rect(self.canvas, ROAD, v)
                for i in range(0, CHUNK_SIZE, 50):
                    pygame.draw.rect(self.canvas, MARKING, (sx + 78, sy + i, 4, 25))
            z = pygame.Rect(sx, sy, 160, 160)
            if z.colliderect(self.bounds):
                for i in range(6):
                    pygame.draw.rect(self.canvas, LINE, (sx + 164, sy + 10 + i * 24, 14, 12))
                    pygame.draw.rect(self.canvas, LINE, (sx + 10 + i * 24, sy + 164, 12, 14))

    def _draw_chunks(self, chunk_manager):
        for chunk in chunk_manager.chunks.values():
            for kind, data, color in chunk["shapes"]:
                if kind in ("ground", "line"):
                    sx, sy = self._pt(data.x, data.y)
                    rect = pygame.Rect(sx, sy, data.w, data.h)
                    if rect.colliderect(self.bounds):
                        pygame.draw.rect(self.canvas, color, rect)

        wide = self.bounds.inflate(80, 80)
        for chunk in chunk_manager.chunks.values():
            for kind, data, color in chunk["shapes"]:
                if kind == "building":
                    sx, sy = self._pt(data.x, data.y)
                    rect = pygame.Rect(sx, sy, data.w, data.h)
                    if not rect.colliderect(self.bounds):
                        continue
                    pygame.draw.rect(self.canvas, DARK, rect.move(8, 8), border_radius=6)
                    pygame.draw.rect(self.canvas, color, rect, border_radius=6)
                    inner = rect.inflate(-data.w // 3, -data.h // 3)
                    pygame.draw.rect(self.canvas, NAVY, inner, border_radius=4)
                elif kind == "tree":
                    x, y, r = data
                    sx, sy = self._pt(x, y)
                    if not wide.collidepoint(sx, sy):
                        continue
                    pygame.draw.circle(self.canvas, DARK, (sx + 4, sy + 4), r)
                    pygame.draw.circle(self.canvas, color, (sx, sy), r)
                    pygame.draw.circle(self.canvas, TREE_DARK,
                                       (sx - r // 3, sy - r // 3), max(r // 2, 2))
                elif kind == "pond":
                    sx, sy = self._pt(data.x, data.y)
                    rect = pygame.Rect(sx, sy, data.w, data.h)
                    if rect.colliderect(self.bounds):
                        pygame.draw.ellipse(self.canvas, color, rect)
                        pygame.draw.ellipse(self.canvas, (90, 170, 230),
                                            rect.inflate(-20, -14))
                elif kind == "fountain":
                    sx, sy = self._pt(data.x, data.y)
                    cxp, cyp = sx + data.w / 2, sy + data.h / 2
                    r = data.w // 2
                    if wide.collidepoint(cxp, cyp):
                        pygame.draw.circle(self.canvas, SIDEWALK, (cxp, cyp), r)
                        pygame.draw.circle(self.canvas, WATER, (cxp, cyp), r - 10)
                        pygame.draw.circle(self.canvas, WHITE, (cxp, cyp), r // 3)
                elif kind == "parked":
                    sx, sy = self._pt(data.x, data.y)
                    rect = pygame.Rect(sx, sy, data.w, data.h)
                    if rect.colliderect(self.bounds):
                        pygame.draw.rect(self.canvas, color, rect, border_radius=5)
                        pygame.draw.rect(self.canvas, NAVY,
                                         (sx + data.w - 16, sy + 4, 8, data.h - 8))

    def _draw_tracks(self, track_system):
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
                sx, sy = self._pt(wx, wy)
                if self.bounds.collidepoint(sx, sy):
                    pygame.draw.rect(self.canvas, color,
                                     (int(sx) - 2, int(sy) - 2, 5, 5))

    def _draw_roadblocks(self, roadblocks):
        flash = pygame.time.get_ticks() // 200 % 2
        for b in roadblocks.blocks:
            rect = b["rect"]
            sx, sy = self._pt(rect.x, rect.y)
            r = pygame.Rect(sx, sy, rect.w, rect.h)
            if not r.colliderect(self.bounds):
                continue
            pygame.draw.rect(self.canvas, DARK, r.inflate(6, 6), border_radius=4)
            pygame.draw.rect(self.canvas, RED, r)
            if b["axis"] == "h":
                for i in range(0, rect.h, 20):
                    pygame.draw.rect(self.canvas, WHITE, (sx, sy + i, rect.w, 10))
            else:
                for i in range(0, rect.w, 20):
                    pygame.draw.rect(self.canvas, WHITE, (sx + i, sy, 10, rect.h))
            cx, cy = sx + rect.w / 2, sy + rect.h / 2
            pygame.draw.circle(self.canvas, ORANGE if flash else RED, (cx, cy), 6)

    def _draw_police(self, cops):
        flash = pygame.time.get_ticks() // 150 % 2
        wide = self.bounds.inflate(120, 120)
        for cop in cops:
            sx, sy = self._pt(cop.pos.x, cop.pos.y)
            if not wide.collidepoint(sx, sy):
                continue
            turned = pygame.transform.rotozoom(cop.image, -cop.angle, 1)
            self.canvas.blit(turned, turned.get_rect(center=(sx, sy)))
            if not cop.engaged:
                continue
            rad = math.radians(cop.angle)
            px, py = -math.sin(rad), math.cos(rad)
            c1 = RED if flash else BLUE
            c2 = BLUE if flash else RED
            pygame.draw.circle(self.canvas, c1, (sx + px * 8, sy + py * 8), 5)
            pygame.draw.circle(self.canvas, c2, (sx - px * 8, sy - py * 8), 5)

    def _present(self, car, bust=None):
        rotated = pygame.transform.rotate(self.canvas, self._camera.rotation())
        cx, cy = self._camera.screen_center
        # тряска камеры в момент аварии, затухает за ~0.2 секунды
        if bust is not None and bust.crashed and not bust.busted:
            k = max(0.0, 1.0 - bust.crash_age / 12.0) * 9
            cx += math.sin(bust.crash_age * 47.0) * k
            cy += math.cos(bust.crash_age * 31.0) * k
        self.screen.blit(rotated, rotated.get_rect(center=(cx, cy)))
        if self._car_sprite is None:
            self._car_sprite = pygame.transform.rotate(car.image, 90)
        self.screen.blit(self._car_sprite,
                         self._car_sprite.get_rect(center=(cx, cy)))