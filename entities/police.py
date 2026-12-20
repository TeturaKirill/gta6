import math
import pygame
from pygame import Vector2
from pygame.locals import SRCALPHA
from entities.car import Car
from constants import CHUNK_SIZE, WHITE, DARK, NAVY, RED, BLUE, YELLOW


def _wrap(a):
    while a > 180:
        a -= 360
    while a < -180:
        a += 360
    return a


def _clamp(v, lo=-1.0, hi=1.0):
    return max(lo, min(hi, v))


def _snap(p):
    vx = round(p.x / CHUNK_SIZE) * CHUNK_SIZE
    hy = round(p.y / CHUNK_SIZE) * CHUNK_SIZE
    if abs(p.x - vx) <= abs(p.y - hy):
        return "v", vx, Vector2(vx, p.y)
    return "h", hy, Vector2(p.x, hy)


class PoliceCar(Car):
    def __init__(self, pos, angle):
        super().__init__(pos, angle)
        self.acceleration = 0.13
        self.reverse_acceleration = 0.08
        self.max_reverse_speed = 2.5
        self.turn_speed = 3.4
        self.base_max_speed = 5.0
        self.stuck_frames = 0
        self.reverse_timer = 0
        self.check_pos = Vector2(pos)
        self.check_timer = 0
        self.engaged = True
        self.image = self._make_image()

    def _make_image(self):
        img = pygame.Surface((56, 30), SRCALPHA)
        pygame.draw.rect(img, WHITE, (0, 0, 56, 30), border_radius=8)
        pygame.draw.rect(img, DARK, (0, 10, 14, 10))
        pygame.draw.rect(img, NAVY, (32, 4, 10, 22))
        pygame.draw.rect(img, RED, (20, 6, 6, 8))
        pygame.draw.rect(img, BLUE, (20, 16, 6, 8))
        pygame.draw.rect(img, YELLOW, (51, 3, 5, 6))
        pygame.draw.rect(img, YELLOW, (51, 21, 5, 6))
        return img

    def _pick_target(self, player, collision, dist):
        if collision.los_clear(self.pos, player.pos):
            lead = min(dist / 8.0, 40.0) * 0.6
            return player.pos + player.velocity * lead

        ck, cl, _ = _snap(self.pos)
        pk, pl, pp = _snap(player.pos)

        if ck == "v" and pk == "v":
            hy = round(player.pos.y / CHUNK_SIZE) * CHUNK_SIZE
            wp = Vector2(cl, hy)
            if (self.pos - wp).length() < 70:
                wp = Vector2(pl, hy)
            if (self.pos - wp).length() < 70:
                wp = pp
        elif ck == "h" and pk == "h":
            vx = round(player.pos.x / CHUNK_SIZE) * CHUNK_SIZE
            wp = Vector2(vx, cl)
            if (self.pos - wp).length() < 70:
                wp = Vector2(vx, pl)
            if (self.pos - wp).length() < 70:
                wp = pp
        elif ck == "v":
            wp = Vector2(cl, pl)
            if (self.pos - wp).length() < 70:
                wp = pp
        else:
            wp = Vector2(pl, cl)
            if (self.pos - wp).length() < 70:
                wp = pp
        return wp

    def update(self, player, collision, others, engaged=True):
        self.engaged = engaged
        to_player = player.pos - self.pos
        dist = to_player.length()

        if engaged:
            self.max_speed = self.base_max_speed * (1.12 if dist > 500 else 1.06)
            target = self._pick_target(player, collision, dist)
        else:
            self.max_speed = self.base_max_speed
            away = self.pos - player.pos
            if away.length() < 1:
                away = Vector2(1, 0)
            target = self.pos + away.normalize() * 900

        desired = math.degrees(math.atan2(target.y - self.pos.y,
                                          target.x - self.pos.x))
        diff = _wrap(desired - self.angle)
        steer = _clamp(diff / 6.0)

        if engaged:
            if abs(diff) > 100:
                throttle = -1.0 if self.speed > 2.0 else 0.4
            elif abs(diff) > 45:
                throttle = -1.0 if self.speed > 5.5 else 0.7
            else:
                throttle = 1.0
        else:
            throttle = 1.0

        rad = math.radians(self.angle)
        forward = Vector2(math.cos(rad), math.sin(rad))
        right = Vector2(-forward.y, forward.x)
        look = 46 + abs(self.speed) * 9
        side = 22
        c = collision.point_blocked(self.pos + forward * look)
        l = collision.point_blocked(self.pos + forward * (look * 0.75) - right * side)
        r = collision.point_blocked(self.pos + forward * (look * 0.75) + right * side)

        if c or l or r:
            if l and not r:
                steer = 1.0
            elif r and not l:
                steer = -1.0
            elif c:
                steer = 1.0 if diff >= 0 else -1.0
            if c:
                throttle = -1.0 if self.speed > 2.0 else 0.4
            else:
                throttle = min(throttle, 0.6)

        for other in others:
            if other is self:
                continue
            d = self.pos - other.pos
            dl = d.length()
            if 0 < dl < 52:
                away = math.degrees(math.atan2(d.y, d.x))
                sd = _wrap(away - self.angle)
                steer += _clamp(sd / 90.0, -0.8, 0.8)
                if dl < 30 and abs(sd) < 60:
                    throttle = min(throttle, 0.2)

        if self.reverse_timer > 0:
            self.reverse_timer -= 1
            if collision.point_blocked(self.pos - forward * 45):
                self.reverse_timer = 0
            else:
                throttle = -1.0
                steer = 1.0 if diff >= 0 else -1.0
        else:
            if abs(self.speed) < 0.35 and (throttle > 0.3 or c or l or r):
                self.stuck_frames += 1
            else:
                self.stuck_frames = 0
            if self.stuck_frames > 35:
                self.reverse_timer = 50
                self.stuck_frames = 0

        self.check_timer += 1
        if self.check_timer >= 150:
            if (self.pos - self.check_pos).length() < 70 and dist > 90:
                self.reverse_timer = 50
            self.check_pos = Vector2(self.pos)
            self.check_timer = 0

        self.drive(throttle, _clamp(steer))
        self.move(collision)