import pygame
from pygame.locals import QUIT

from constants import SCREEN_SIZE, TRACK_CLEANUP_INTERVAL_MS
from world.chunk_manager import ChunkManager
from entities.car import Car
from systems.collision import CollisionDetector
from systems.tracks import TrackSystem
from systems.camera import Camera
from rendering.renderer import Renderer


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode(SCREEN_SIZE)
        pygame.display.set_caption("Infinite City Drive")
        self.clock = pygame.time.Clock()

        self.chunk_manager = ChunkManager()
        self.collision = CollisionDetector(self.chunk_manager)
        self.car = Car(start_pos=(0, 200), start_angle=90)
        self.track_system = TrackSystem(self.chunk_manager)
        self.camera = Camera(SCREEN_SIZE)
        self.renderer = Renderer(self.screen, self.camera)

        self.last_cleanup = pygame.time.get_ticks()

    def run(self):
        running = True
        while running:
            for e in pygame.event.get():
                if e.type == QUIT:
                    running = False

            keys = pygame.key.get_pressed()
            self.car.handle_input(keys)
            self.car.move(self.collision)
            self.track_system.update(self.car)
            self.chunk_manager.update(self.car.pos)
            self.camera.follow(self.car.pos)

            now = pygame.time.get_ticks()
            if now - self.last_cleanup > TRACK_CLEANUP_INTERVAL_MS:
                self.track_system.cleanup()
                self.last_cleanup = now

            self.renderer.clear()
            self.renderer.draw_roads(self.chunk_manager)
            self.renderer.draw_tracks(self.track_system)
            self.renderer.draw_buildings(self.chunk_manager)
            self.renderer.draw_car(self.car)
            self.renderer.draw_hud(self.car)

            pygame.display.flip()
            self.clock.tick(60)

        pygame.quit()