class PursuitDirector:
    CHASE = "chase"
    COOLDOWN = "cooldown"
    CHASE_FRAMES = 22 * 60
    COOLDOWN_FRAMES = 9 * 60

    def __init__(self):
        self.phase = self.CHASE
        self.total = self.CHASE_FRAMES
        self.remaining = self.CHASE_FRAMES
        self.phase_age = 0

    def update(self):
        self.phase_age += 1
        self.remaining -= 1
        if self.remaining <= 0:
            if self.phase == self.CHASE:
                self.phase = self.COOLDOWN
                self.total = self.COOLDOWN_FRAMES
            else:
                self.phase = self.CHASE
                self.total = self.CHASE_FRAMES
            self.remaining = self.total
            self.phase_age = 0

    @property
    def chasing(self):
        return self.phase == self.CHASE

    def fraction(self):
        return max(0.0, self.remaining / self.total)