class BustSystem:
    CRASH_DIST = 42
    CRASH_DELAY = 30

    def __init__(self):
        self.crashed = False
        self.busted = False
        self.crash_age = 0
        self.delay_left = 0

    def update(self, car, cops, chasing):
        if self.busted:
            return
        if self.crashed:
            self.crash_age += 1
            self.delay_left -= 1
            if self.delay_left <= 0:
                self.busted = True
            return
        if not chasing:
            return
        for cop in cops:
            if (cop.pos - car.pos).length() < self.CRASH_DIST:
                self.crashed = True
                self.delay_left = self.CRASH_DELAY
                self.crash_age = 0
                break