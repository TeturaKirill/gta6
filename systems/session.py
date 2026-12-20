import pygame
from constants import SCREEN_SIZE, TRACK_CLEANUP_INTERVAL_MS
from entities.car import Car
from world.chunk_manager import ChunkManager
from systems.collision import CollisionDetector
from systems.tracks import TrackSystem
from systems.camera import Camera
from systems.police_manager import PoliceManager
from systems.contacts import ContactResolver
from systems.roadblocks import RoadblockManager
from systems.pursuit import PursuitDirector


class GameSession:
    def __init__(self):
        self.reset()

    def reset(self):
        self.chunk_manager = ChunkManager()
        self.roadblocks = RoadblockManager()
        self.collision = CollisionDetector(self.chunk_manager, self.roadblocks)
        self.car = Car(start_pos=(0, 200), start_angle=90)
        self.track_system = TrackSystem(self.chunk_manager)
        self.camera = Camera(SCREEN_SIZE)
        self.police = PoliceManager(self.collision)
        self.contacts = ContactResolver(self.collision)
        self.pursuit = PursuitDirector()
        self.last_cleanup = pygame.time.get_ticks()
        self.chunk_manager.update(self.car.pos)
        self.camera.follow(self.car.pos, self.car.angle)

    def update(self, keys):
        self.car.handle_input(keys)
        self.car.move(self.collision)
        self.chunk_manager.update(self.car.pos)
        self.roadblocks.update(self.car)
        self.pursuit.update()
        self.police.update(self.car, self.pursuit)
        self.contacts.resolve(self.car, self.police.cops)
        self.track_system.update(self.car)
        self.camera.follow(self.car.pos, self.car.angle)
        now = pygame.time.get_ticks()
        if now - self.last_cleanup > TRACK_CLEANUP_INTERVAL_MS:
            self.track_system.cleanup()
            self.last_cleanup = now