class WantedSystem:
    MAX_STARS = 5.0
    STAR_STEP = 0.5

    def __init__(self):
        self.stars = 0.0

    def on_chase_escaped(self):
        self.stars = min(self.MAX_STARS, self.stars + self.STAR_STEP)

    def fill(self, index):
        return max(0.0, min(1.0, self.stars - index))