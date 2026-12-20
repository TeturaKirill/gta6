import random
import pygame
from constants import (CHUNK_SIZE, BUILDING_PALETTE, PARK_GREEN, TREE_DARK,
                       TREE_LIGHT, WATER, LOT, PLAZA, LINE)


class ChunkGenerator:
    def generate(self, cx, cy):
        rng = random.Random(self._seed(cx, cy))
        bx = cx * CHUNK_SIZE + 80
        by = cy * CHUNK_SIZE + 80
        kind = rng.choices(("tower", "houses", "park", "lot", "plaza"),
                           weights=(30, 25, 20, 15, 10))[0]
        shapes, solids = [], []

        if kind == "tower":
            rect = pygame.Rect(bx, by, 240, 240)
            shapes.append(("building", rect, rng.choice(BUILDING_PALETTE)))
            solids.append(rect)
        elif kind == "houses":
            for ix in range(2):
                for iy in range(2):
                    hx, hy = bx + ix * 120, by + iy * 120
                    if rng.random() < 0.72:
                        rect = pygame.Rect(hx + 14, hy + 14, 92, 92)
                        shapes.append(("building", rect, rng.choice(BUILDING_PALETTE)))
                        solids.append(rect)
                    else:
                        self._tree(shapes, solids, hx + 60, hy + 60, rng)
        elif kind == "park":
            shapes.append(("ground", pygame.Rect(bx, by, 240, 240), PARK_GREEN))
            if rng.random() < 0.5:
                pond = pygame.Rect(bx + rng.randint(30, 120),
                                   by + rng.randint(30, 140), 90, 60)
                shapes.append(("pond", pond, WATER))
                solids.append(pond)
            for _ in range(rng.randint(5, 8)):
                self._tree(shapes, solids, bx + rng.randint(20, 220),
                           by + rng.randint(20, 220), rng)
        elif kind == "lot":
            shapes.append(("ground", pygame.Rect(bx, by, 240, 240), LOT))
            for row in range(2):
                ly = by + 30 + row * 110
                shapes.append(("line", pygame.Rect(bx + 10, ly + 52, 220, 4), LINE))
                for i in range(4):
                    lx = bx + 18 + i * 56
                    if rng.random() < 0.6:
                        rect = pygame.Rect(lx, ly, 44, 24)
                        shapes.append(("parked", rect, rng.choice(BUILDING_PALETTE)))
                        solids.append(rect)
        else:
            shapes.append(("ground", pygame.Rect(bx, by, 240, 240), PLAZA))
            fountain = pygame.Rect(bx + 85, by + 85, 70, 70)
            shapes.append(("fountain", fountain, WATER))
            solids.append(fountain)
            for fx, fy in ((30, 30), (210, 30), (30, 210), (210, 210)):
                self._tree(shapes, solids, bx + fx, by + fy, rng)

        return {"shapes": shapes, "solids": solids}

    def _tree(self, shapes, solids, x, y, rng):
        r = rng.randint(13, 20)
        shapes.append(("tree", (x, y, r), rng.choice((TREE_DARK, TREE_LIGHT))))
        solids.append(pygame.Rect(x - 7, y - 7, 14, 14))

    @staticmethod
    def _seed(cx, cy):
        return (cx * 73856093) ^ (cy * 19349663)