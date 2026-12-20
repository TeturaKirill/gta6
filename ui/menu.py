import pygame
from constants import SCREEN_SIZE, WHITE, YELLOW, DARK


class Menu:
    def __init__(self):
        self.title_font = pygame.font.Font(None, 64)
        self.font = pygame.font.Font(None, 36)

    def draw_menu(self, screen):
        screen.fill(DARK)
        title = self.title_font.render("INFINITE CITY DRIVE", True, YELLOW)
        screen.blit(title, title.get_rect(center=(SCREEN_SIZE[0] // 2, 260)))
        for i, text in enumerate(("ENTER — играть", "ESC — выход")):
            surf = self.font.render(text, True, WHITE)
            screen.blit(surf, surf.get_rect(
                center=(SCREEN_SIZE[0] // 2, 440 + i * 50)))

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