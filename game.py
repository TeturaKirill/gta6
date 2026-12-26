import pygame
from pygame.locals import QUIT, KEYDOWN, K_RETURN, K_ESCAPE, K_r, K_m
from constants import SCREEN_SIZE
from systems.session import GameSession
from rendering.renderer import Renderer
from ui.menu import Menu
from ui.hub import Hud

class Game:
    MENU = "menu"
    PLAYING = "playing"
    PAUSED = "paused"
    GAMEOVER = "gameover"

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode(SCREEN_SIZE)
        pygame.display.set_caption("Бесконечный город: Драйв")
        self.clock = pygame.time.Clock()
        self.session = GameSession()
        self.renderer = Renderer(self.screen)
        self.menu = Menu()
        self.hud = Hud()
        self.state = self.MENU
        self.running = True

    def run(self):
        while self.running:
            self._handle_events(pygame.event.get())
            if self.state == self.PLAYING:
                self.session.update(pygame.key.get_pressed())
                if self.session.bust.busted:
                    self.state = self.GAMEOVER
            self._render()
            pygame.display.flip()
            self.clock.tick(60)
        pygame.quit()

    def _handle_events(self, events):
        for e in events:
            if e.type == QUIT:
                self.running = False
            elif e.type == KEYDOWN:
                self._on_key(e.key)

    def _on_key(self, key):
        if self.state == self.MENU:
            if key == K_RETURN:
                self.session.reset()
                self.state = self.PLAYING
            elif key == K_ESCAPE:
                self.running = False
        elif self.state == self.PLAYING:
            if key == K_ESCAPE:
                self.state = self.PAUSED
            elif key == K_r:
                self.session.reset()
        elif self.state == self.PAUSED:
            if key in (K_ESCAPE, K_RETURN):
                self.state = self.PLAYING
            elif key == K_r:
                self.session.reset()
                self.state = self.PLAYING
            elif key == K_m:
                self.state = self.MENU
        elif self.state == self.GAMEOVER:
            if key in (K_RETURN, K_r):
                self.session.reset()
                self.state = self.PLAYING
            elif key == K_m:
                self.state = self.MENU
            elif key == K_ESCAPE:
                self.running = False

    def _render(self):
        if self.state == self.MENU:
            self.menu.draw_menu(self.screen)
        else:
            self.renderer.draw(self.session)
            self.hud.draw(self.screen, self.session)
            if self.state == self.PAUSED:
                self.menu.draw_pause(self.screen)
            elif self.state == self.GAMEOVER:
                self.menu.draw_game_over(self.screen, self.session, self.hud)