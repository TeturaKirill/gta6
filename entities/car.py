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
        self.velocity = Vector2(0, 0)
        self.image = self._make_image()

        self.acceleration = 0.11
        self.reverse_acceleration = 0.05
        self.brake_factor = 0.92
        self.max_speed = 5.0
        self.max_reverse_speed = 2.0
        self.friction = 0.97
        self.turn_speed = 3.0
        self.turn_speed_factor = 0.5
        self.grip = 0.95

    def _make_image(self):
        img = pygame.Surface((56, 30), SRCALPHA)
        pygame.draw.rect(img, RED, (0, 0, 56, 30), border_radius=8)
        pygame.draw.rect(img, NAVY, (32, 4, 10, 22))
        pygame.draw.rect(img, YELLOW, (51, 3, 5, 6))
        pygame.draw.rect(img, YELLOW, (51, 21, 5, 6))
        return img

    def drive(self, throttle, steer):
        if throttle > 0:
            self.speed = min(self.speed + self.acceleration * throttle, self.max_speed)
        elif throttle < 0:
            if self.speed > 0.1:
                self.speed *= self.brake_factor
            else:
                self.speed = max(self.speed + self.reverse_acceleration * throttle,
                                 -self.max_reverse_speed)
        else:
            self.speed *= self.friction
            if abs(self.speed) < 0.05:
                self.speed = 0.0

        if abs(self.speed) > 0.1 and steer:
            turn_modifier = min(abs(self.speed) * self.turn_speed_factor, 1.0)
            turn_direction = 1 if self.speed > 0 else -1
            self.angle += self.turn_speed * turn_modifier * steer * turn_direction

    def handle_input(self, keys):
        throttle = 0.0
        if keys[K_w]:
            throttle = 1.0
        elif keys[K_s]:
            throttle = -1.0
        steer = 0.0
        if keys[K_a]:
            steer -= 1.0
        if keys[K_d]:
            steer += 1.0
        self.drive(throttle, steer)

    def move(self, collision_detector):
        rad = math.radians(self.angle)
        forward = Vector2(math.cos(rad), math.sin(rad))
        right = Vector2(-forward.y, forward.x)

        lateral_speed = self.velocity.dot(right)
        lateral_speed *= (1.0 - self.grip)

        self.velocity = forward * self.speed + right * lateral_speed

        new_pos = self.pos + self.velocity

        if not collision_detector.is_blocked(new_pos):
            self.pos = new_pos
        else:
            self.speed *= -0.3
            self.velocity *= 0.5

    def rear_wheels_positions(self):
        rad = math.radians(self.angle)
        cos_a, sin_a = math.cos(rad), math.sin(rad)
        positions = []
        for side in (-12, 12):
            lx = -20 * cos_a - side * sin_a
            ly = -20 * sin_a + side * cos_a
            positions.append(Vector2(self.pos.x + lx, self.pos.y + ly))
        return positions