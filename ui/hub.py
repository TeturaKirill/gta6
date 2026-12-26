import math
import pygame
from constants import SCREEN_SIZE, WHITE, RED, GREEN, YELLOW, ORANGE, DARK

STAR_SIZE = 30
STAR_GAP = 6


def _star_points(cx, cy, outer, inner):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        r = outer if i % 2 == 0 else inner
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return pts


class Hud:
    def __init__(self):
        self.font = pygame.font.Font(None, 40)
        self.small_font = pygame.font.Font(None, 28)
        self.big_font = pygame.font.Font(None, 76)
        self.star_imgs = [self._make_star(f) for f in (0.0, 0.5, 1.0)]

    def _make_star(self, fill):
        s = STAR_SIZE
        img = pygame.Surface((s, s), pygame.SRCALPHA)
        pts = _star_points(s / 2, s / 2, s / 2 - 1, s / 5)
        pygame.draw.polygon(img, (45, 45, 58), pts)
        if fill > 0:
            img.set_clip(pygame.Rect(0, 0, int(s * fill), s))
            pygame.draw.polygon(img, YELLOW, pts)
            img.set_clip(None)
        pygame.draw.polygon(img, (15, 15, 20), pts, 2)
        return img

    def draw_stars(self, screen, stars, x, y):
        for i in range(5):
            f = max(0.0, min(1.0, stars - i))
            idx = 2 if f >= 1.0 else (1 if f >= 0.5 else 0)
            screen.blit(self.star_imgs[idx], (x, y))
            x += STAR_SIZE + STAR_GAP

    def draw(self, screen, session):
        self.draw_stars(screen, session.wanted.stars, 10, 10)

        car = session.car
        txt = self.font.render(f"скорость: {int(abs(car.speed) * 10)}", True, WHITE)
        screen.blit(txt, (10, 48))
        cops = len(session.police.cops)
        cop_txt = self.small_font.render(
            f"копы: {cops}", True, RED if cops else WHITE)
        screen.blit(cop_txt, (10, 112))

        pursuit = session.pursuit
        if pursuit.chasing:
            label, color = "ПОГОНЯ", RED
        else:
            label, color = "ПЕРЕДЫШКА", GREEN
        seconds = pursuit.remaining // 60 + 1
        phase_txt = self.small_font.render(f"{label}  {seconds} сек", True, color)
        screen.blit(phase_txt, (10, 138))
        bar_w = 180
        pygame.draw.rect(screen, (40, 40, 52), (10, 162, bar_w, 8), border_radius=4)
        pygame.draw.rect(screen, color,
                         (10, 162, int(bar_w * pursuit.fraction()), 8),
                         border_radius=4)

        if pursuit.phase_age < 120:
            msg = "КОПЫ СНОВА В ПОГОНЕ" if pursuit.chasing else "КОПЫ ОТСТАЛИ"
            banner = self.font.render(msg, True, color)
            screen.blit(banner, banner.get_rect(
                center=(SCREEN_SIZE[0] // 2, 208)))

        hint = self.small_font.render("ESC — пауза", True, WHITE)
        screen.blit(hint, (10, SCREEN_SIZE[1] - 34))

        self._draw_crash(screen, session)

    def _draw_crash(self, screen, session):
        bust = getattr(session, "bust", None)
        if bust is None or not bust.crashed or bust.busted:
            return
        age = bust.crash_age
        cx, cy = SCREEN_SIZE[0] // 2, SCREEN_SIZE[1] // 2

        flash = pygame.Surface(SCREEN_SIZE, pygame.SRCALPHA)
        alpha = int(150 * max(0.0, 1.0 - age / bust.CRASH_DELAY))
        flash.fill((255, 30, 60, alpha))
        screen.blit(flash, (0, 0))

        for i in range(12):
            ang = math.radians(i * 30 + 15)
            dist = 16 + age * 5
            r = max(1, 6 - age // 6)
            color = (YELLOW, ORANGE, RED)[i % 3]
            pygame.draw.circle(screen, color,
                               (int(cx + math.cos(ang) * dist),
                                int(cy + math.sin(ang) * dist)), r)

        text = self.big_font.render("АВАРИЯ!", True, WHITE)
        shadow = self.big_font.render("АВАРИЯ!", True, DARK)
        f = 1.0 + age * 0.012
        w = max(1, int(text.get_width() * f))
        h = max(1, int(text.get_height() * f))
        text = pygame.transform.smoothscale(text, (w, h))
        shadow = pygame.transform.smoothscale(shadow, (w, h))
        rect = text.get_rect(center=(cx, cy - 130))
        screen.blit(shadow, rect.move(3, 3))
        screen.blit(text, rect)