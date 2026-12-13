import math
import pygame
from pygame import Vector2
from pygame.locals import SRCALPHA, K_w, K_s, K_a, K_d
from constants import NAVY, YELLOW, RED


class Car:
    def __init__(self, start_pos, start_angle=90):
        self.pos = Vector2(start_pos)
        self.angle = float(start_angle)
        self.speed = 0.0
        self.image = self._make_image()

        # Параметры физики
        self.acceleration = 0.3
        self.brake_factor = 0.95   # плавное торможение (множитель за кадр)
        self.max_speed = 8.0
        self.friction = 0.96       # естественное трение при отпускании газа
        self.turn_speed = 4.0

    def _make_image(self):
        img = pygame.Surface((56, 30), SRCALPHA)
        pygame.draw.rect(img, RED, (0, 0, 56, 30), border_radius=8)
        pygame.draw.rect(img, NAVY, (32, 4, 10, 22))
        pygame.draw.rect(img, YELLOW, (51, 3, 5, 6))
        pygame.draw.rect(img, YELLOW, (51, 21, 5, 6))
        return img

    def handle_input(self, keys):
        # W — газ вперёд (в направлении носа модельки)
        if keys[K_w]:
            self.speed = min(self.speed + self.acceleration, self.max_speed)
        # S — плавное торможение (без заднего хода)
        elif keys[K_s]:
            self.speed *= self.brake_factor
            if self.speed < 0.05:
                self.speed = 0.0
        # Отпущены обе — естественное трение
        else:
            self.speed *= self.friction
            if self.speed < 0.05:
                self.speed = 0.0

        # A/D — поворот влево/вправо
        if self.speed > 0.1:
            if keys[K_a]:
                self.angle -= self.turn_speed
            if keys[K_d]:
                self.angle += self.turn_speed

    def move(self, collision_detector):
        # Движение строго в направлении носа модельки
        rad = math.radians(self.angle)
        new_pos = self.pos + Vector2(math.cos(rad), -math.sin(rad)) * self.speed
        if not collision_detector.is_blocked(new_pos):
            self.pos = new_pos
        else:
            self.speed *= -0.4

    def rear_wheels_positions(self):
        rad = math.radians(self.angle)
        cos_a, sin_a = math.cos(rad), math.sin(rad)
        positions = []
        for side in (-12, 12):
            lx = -20 * cos_a - side * (-sin_a)
            ly = -20 * sin_a + side * cos_a
            positions.append(Vector2(self.pos.x + lx, self.pos.y + ly))
        return positions