import pygame
from constants import SCREEN_SIZE, WHITE, RED, GREEN


class Hud:
    def __init__(self):
        self.font = pygame.font.Font(None, 40)
        self.small_font = pygame.font.Font(None, 28)

    def draw(self, screen, session):
        car = session.car
        txt = self.font.render(f"speed: {int(abs(car.speed) * 10)}", True, WHITE)
        screen.blit(txt, (10, 10))
        pos_txt = self.small_font.render(
            f"pos: ({int(car.pos.x)}, {int(car.pos.y)})", True, WHITE)
        screen.blit(pos_txt, (10, 48))
        cops = len(session.police.cops)
        cop_txt = self.small_font.render(
            f"police: {cops}", True, RED if cops else WHITE)
        screen.blit(cop_txt, (10, 74))

        pursuit = session.pursuit
        if pursuit.chasing:
            label, color = "ПОГОНЯ", RED
        else:
            label, color = "ПЕРЕДЫШКА", GREEN
        seconds = pursuit.remaining // 60 + 1
        phase_txt = self.small_font.render(f"{label}  {seconds}s", True, color)
        screen.blit(phase_txt, (10, 100))
        bar_w = 180
        pygame.draw.rect(screen, (40, 40, 52), (10, 124, bar_w, 8), border_radius=4)
        pygame.draw.rect(screen, color,
                         (10, 124, int(bar_w * pursuit.fraction()), 8),
                         border_radius=4)

        if pursuit.phase_age < 120:
            msg = "КОПЫ СНОВА В ПОГОНЕ" if pursuit.chasing else "КОПЫ ОТСТАЛИ"
            banner = self.font.render(msg, True, color)
            screen.blit(banner, banner.get_rect(
                center=(SCREEN_SIZE[0] // 2, 170)))

        hint = self.small_font.render("ESC — пауза", True, WHITE)
        screen.blit(hint, (10, SCREEN_SIZE[1] - 34))