from pygame import Vector2


class HeatSystem:
    MAX_LEVEL = 5

    def __init__(self):
        self.level = 1
        self.progress = 0.0
        self.distance = 0.0
        self._last_pos = None

    def update(self, car):
        if self._last_pos is None:
            self._last_pos = Vector2(car.pos)
        moved = (car.pos - self._last_pos).length()
        self._last_pos.update(car.pos)
        self.distance += moved
        self.progress += moved * 0.0006 + 0.0004
        while self.progress >= 1.0 and self.level < self.MAX_LEVEL:
            self.progress -= 1.0
            self.level += 1
        if self.level >= self.MAX_LEVEL:
            self.progress = min(self.progress, 1.0)

    @property
    def cop_count(self):
        return min(1 + self.level, 6)

    @property
    def score(self):
        return int(self.distance / 10)