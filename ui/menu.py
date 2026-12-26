import math
import random
import pygame
from constants import (SCREEN_SIZE, WHITE, YELLOW, DARK, NAVY, RED, CYAN, PINK)
from ui.hub import STAR_SIZE, STAR_GAP, _star_points

W, H = SCREEN_SIZE


def _mix(a, b, t):
    return (int(a[0] + (b[0] - a[0]) * t),
            int(a[1] + (b[1] - a[1]) * t),
            int(a[2] + (b[2] - a[2]) * t))


class Menu:
    def __init__(self):
        self.title_font = pygame.font.Font(None, 64)
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
        self._built = False
        self._last_tick = 0
        self._enter = 0

    def _build(self):
        rng = random.Random(11)

        # спокойный градиентный фон
        self.bg = pygame.Surface((W, H))
        stops = [(0.0, DARK), (0.6, NAVY), (1.0, (8, 8, 18))]
        for y in range(H):
            t = y / H
            c = stops[-1][1]
            for i in range(len(stops) - 1):
                t0, c0 = stops[i]
                t1, c1 = stops[i + 1]
                if t0 <= t <= t1:
                    c = _mix(c0, c1, (t - t0) / (t1 - t0))
                    break
            pygame.draw.line(self.bg, c, (0, y), (W, y))

        # редкие мерцающие звёзды
        self.stars = [(rng.randrange(W), rng.randrange(480), rng.uniform(0, 6.28))
                      for _ in range(28)]

        # тихий силуэт города внизу
        self.skyline = pygame.Surface((W, 200), pygame.SRCALPHA)
        x = 0
        while x < W:
            bw = rng.randrange(30, 70)
            bh = rng.randrange(40, 150)
            top = 200 - bh
            pygame.draw.rect(self.skyline, (16, 18, 36, 255), (x, top, bw, bh))
            for wy in range(top + 8, 192, 14):
                for wx in range(x + 5, x + bw - 6, 10):
                    if rng.random() < 0.10:
                        wc = rng.choice((CYAN, PINK, YELLOW))
                        self.skyline.fill(_mix((16, 18, 36), wc, 0.35) + (255,),
                                          (wx, wy, 3, 5))
            x += bw + rng.randrange(2, 8)

        core = self.title_font.render("БЕСКОНЕЧНЫЙ ГОРОД: ДРАЙВ", True, YELLOW)
        if core.get_width() > W - 36:
            k = (W - 36) / core.get_width()
            core = pygame.transform.smoothscale(
                core, (W - 36, max(1, int(core.get_height() * k))))
        self.title_core = core
        w, h = core.get_size()
        g = pygame.transform.smoothscale(core, (max(1, w // 6), max(1, h // 6)))
        self.title_glow = pygame.transform.smoothscale(g, (w + 26, h + 26))
        self.title_half = w // 2 - 16

        self.tagline = self.small_font.render(
            "УЙДИ ОТ ПОГОНИ  •  СОБЕРИ 5 ЗВЁЗД", True, (150, 158, 185))

        s = 20
        img = pygame.Surface((s, s), pygame.SRCALPHA)
        pts = _star_points(s / 2, s / 2, s / 2 - 1, s / 5)
        pygame.draw.polygon(img, (40, 42, 56), pts)
        pygame.draw.polygon(img, (12, 12, 18), pts, 2)
        self.star_img = img

        self.btn_enter = self._capsule("ENTER — играть", CYAN, WHITE, 34, 300)
        self.btn_esc = self._capsule("ESC — выход", (95, 105, 135),
                                     (160, 170, 195), 30, 240)
        glow = pygame.Surface((300, 54), pygame.SRCALPHA)
        pygame.draw.rect(glow, CYAN + (255,), (0, 0, 300, 54), 6, border_radius=27)
        glow = pygame.transform.smoothscale(glow, (75, 13))
        self.btn_glow = pygame.transform.smoothscale(glow, (326, 80))

        self.fade = pygame.Surface((W, H))
        self.fade.fill((0, 0, 0))

    def _capsule(self, text, border, text_color, size, width):
        font = pygame.font.Font(None, size)
        label = font.render(text, True, text_color)
        surf = pygame.Surface((width, 54), pygame.SRCALPHA)
        pygame.draw.rect(surf, (10, 12, 26, 205), (0, 0, width, 54), border_radius=27)
        pygame.draw.rect(surf, border + (255,), (0, 0, width, 54), 2, border_radius=27)
        surf.blit(label, label.get_rect(center=(width // 2, 27)))
        return surf

    def draw_menu(self, screen):
        now = pygame.time.get_ticks()
        if not self._built:
            self._build()
            self._built = True
        if now - self._last_tick > 250:
            self._enter = now
        self._last_tick = now
        T = now / 1000.0
        ent = (now - self._enter) / 1000.0

        screen.blit(self.bg, (0, 0))

        for x, y, ph in self.stars:
            b = 0.25 + 0.45 * (math.sin(T * 1.5 + ph) + 1) / 2
            screen.fill(_mix((10, 10, 22), WHITE, b), (x, y, 2, 2))

        screen.blit(self.skyline, (0, H - 200))

        self.title_glow.set_alpha(int(45 + 25 * (math.sin(T * 1.6) + 1) / 2))
        screen.blit(self.title_glow, self.title_glow.get_rect(center=(W // 2, 240)))
        screen.blit(self.title_core, self.title_core.get_rect(center=(W // 2, 240)))
        pygame.draw.line(screen, CYAN, (W // 2 - self.title_half, 284),
                         (W // 2 + self.title_half, 284), 2)

        screen.blit(self.tagline, self.tagline.get_rect(center=(W // 2, 318)))

        sx = W // 2 - (5 * 20 + 4 * 8) // 2
        for i in range(5):
            screen.blit(self.star_img, (sx + i * 28, 352))

        self.btn_glow.set_alpha(int(40 + 35 * (math.sin(T * 2.4) + 1) / 2))
        screen.blit(self.btn_glow, self.btn_glow.get_rect(center=(W // 2, 560)))
        screen.blit(self.btn_enter, self.btn_enter.get_rect(center=(W // 2, 560)))
        screen.blit(self.btn_esc, self.btn_esc.get_rect(center=(W // 2, 625)))

        if ent < 0.4:
            self.fade.set_alpha(int(255 * (1 - ent / 0.4)))
            screen.blit(self.fade, (0, 0))

    def draw_pause(self, screen):
        overlay = pygame.Surface(SCREEN_SIZE, pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        screen.blit(overlay, (0, 0))
        title = self.title_font.render("ПАУЗА", True, YELLOW)
        screen.blit(title, title.get_rect(center=(SCREEN_SIZE[0] // 2, 300)))
        for i, text in enumerate(("ESC — продолжить", "R — заново", "M — в меню")):
            surf = self.font.render(text, True, WHITE)
            screen.blit(surf, surf.get_rect(
                center=(SCREEN_SIZE[0] // 2, 420 + i * 46)))

    def draw_game_over(self, screen, session, hud):
        overlay = pygame.Surface(SCREEN_SIZE, pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 190))
        screen.blit(overlay, (0, 0))
        title = self.title_font.render("ТЕБЯ ПОЙМАЛИ", True, RED)
        screen.blit(title, title.get_rect(center=(SCREEN_SIZE[0] // 2, 300)))
        label = self.font.render("Твой розыск:", True, WHITE)
        screen.blit(label, label.get_rect(center=(SCREEN_SIZE[0] // 2, 380)))
        stars = session.wanted.stars
        row_w = 5 * STAR_SIZE + 4 * STAR_GAP
        hud.draw_stars(screen, stars, (SCREEN_SIZE[0] - row_w) // 2, 410)
        val = self.font.render(f"{stars:g} / 5", True, YELLOW)
        screen.blit(val, val.get_rect(center=(SCREEN_SIZE[0] // 2, 478)))
        for i, text in enumerate(("ENTER — заново", "M — в меню", "ESC — выход")):
            surf = self.font.render(text, True, WHITE)
            screen.blit(surf, surf.get_rect(
                center=(SCREEN_SIZE[0] // 2, 550 + i * 46)))