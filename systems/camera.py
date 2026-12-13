from pygame import Vector2


class Camera:
    def __init__(self, screen_size):
        self.screen_size = screen_size
        self.offset = Vector2(0, 0)

    def follow(self, target):
        self.offset = target - Vector2(self.screen_size[0] / 2,
                                       self.screen_size[1] / 2)

    def world_to_screen(self, world_pos):
        return (world_pos[0] - self.offset.x, world_pos[1] - self.offset.y)