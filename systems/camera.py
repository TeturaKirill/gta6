import math
from pygame import Vector2


class Camera:
    def __init__(self, screen_size):
        self.screen_size = screen_size
        self.center = Vector2(0, 0)
        self.angle = 0.0
        size = int(math.hypot(screen_size[0], screen_size[1])) + 80
        self.canvas_size = size
        self.canvas_center = Vector2(size / 2, size / 2)
        self.screen_center = (screen_size[0] // 2, screen_size[1] // 2)

    def follow(self, pos, angle):
        self.center.update(pos)
        self.angle = float(angle)

    def world_to_canvas(self, world_pos):
        return (world_pos[0] - self.center.x + self.canvas_center.x,
                world_pos[1] - self.center.y + self.canvas_center.y)

    def rotation(self):
        return self.angle + 90.0