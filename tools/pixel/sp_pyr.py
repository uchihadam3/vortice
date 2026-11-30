"""Pyrr look: obsidian/basalt bodies split by glowing lava cracks, ember eyes."""
from art import *
import math, random

ROCK = ramp('#06040a', '#120c10', '#221a1e', '#342a2c', '#4a3e3c')
LAVA = [hexc('#6a1004'), hexc('#c8300a'), hexc('#ff6a10'), hexc('#ffb040'), hexc('#fff0a0')]

def cracks(C, layer, n, seed, area=None, glow=0.35, width=1):
    """Random-walk lava cracks across the pixels of a layer."""
    rnd = random.Random(seed)
    rock = set(ROCK)
    pix = [(x, y) for y in range(C.h) for x in range(C.w) if C.mask[y][x] == layer and C.px[y][x] in rock and (area is None or (area[0] <= x <= area[2] and area[1] <= y <= area[3]))]
    if not pix:
        return
    for _ in range(n):
        x, y = rnd.choice(pix)
        a = rnd.uniform(0, math.tau)
        ln = rnd.randint(8, 22)
        for j in range(ln):
            a += rnd.uniform(-0.6, 0.6)
            x += math.cos(a); y += math.sin(a)
            xi, yi = int(x), int(y)
            if not (0 <= xi < C.w and 0 <= yi < C.h) or C.mask[yi][xi] != layer or not (C.px[yi][xi] in rock or C.px[yi][xi] in LAVA):
                break
            hot = 1 - j / ln
            C.px[yi][xi] = LAVA[2 + (1 if hot > 0.6 else 0)]
            if width > 1 and xi + 1 < C.w and C.mask[yi][xi + 1] == layer:
                C.px[yi][xi + 1] = LAVA[1]
            if j % 4 == 0 and glow:
                C.glow(xi, yi, 3, LAVA[2], glow * 0.4)

def ember_eyes(C, x0, x1, y, layer, col=(255, 170, 40)):
    for x in (x0, x1):
        C.rect(x - 2, y, x + 2, y + 1, col, layer)
        C.set(x - 1, y, (255, 250, 210), layer)
        C.glow(x, y, 6, col, 0.5)

def heat_shimmer(C, area, seed=1):
    rnd = random.Random(seed)
    x0, y0, x1, y1 = area
    for k in range(40):
        x = rnd.randint(x0, x1); y = rnd.randint(y0, y1)
        if 0 <= x < C.w and 0 <= y < C.h and not C.mask[y][x]:
            C.px[y][x] = mix(C.px[y][x], hexc('#ffb060'), 0.35)
