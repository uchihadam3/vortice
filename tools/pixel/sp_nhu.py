"""Nhul look: translucent violet jellyfish bells, glowing spots, long trailing tentacles."""
from art import *
import math, random

def bell(C, cx, cy, rx, ry, base, layer, alpha=0.75, eyes=True, seed=1, look=0, eye_col=(255, 240, 255)):
    """A translucent dome lit from inside, rim brighter, bioluminescent spots."""
    b = hexc(base) if isinstance(base, str) else base
    rnd = random.Random(seed)
    for y in range(int(cy - ry) - 1, int(cy + ry * 0.35) + 1):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            dx = (x + 0.5 - cx) / rx; dy = (y + 0.5 - cy) / ry
            d2 = dx * dx + dy * dy
            if d2 <= 1 and dy < 0.35:
                edge = d2 ** 2
                c = mix(mix(b, (20, 0, 40), 0.35), mix(b, (255, 230, 255), 0.55), 0.25 + edge * 0.75 - dy * 0.2)
                if 0 <= x < C.w and 0 <= y < C.h:
                    C.px[y][x] = mix(C.px[y][x], c, alpha + edge * 0.2)
                    C.mask[y][x] = layer
    # scalloped lower rim
    for k in range(int(rx * 2)):
        x = cx - rx + k
        y = cy + ry * 0.35 + math.sin(k * 0.9) * 1.2
        C.set(x, y, mix(b, (255, 230, 255), 0.6), layer)
    # inner glow and spots
    C.glow(cx, cy - ry * 0.2, rx * 0.9, mix(b, (255, 255, 255), 0.4), 0.35)
    for k in range(int(rx * 0.8)):
        a = rnd.uniform(math.pi * 1.05, math.pi * 1.95); r = rnd.uniform(0.3, 0.85)
        x = cx + math.cos(a) * rx * r; y = cy + math.sin(a) * ry * r
        C.set(x, y, (255, 240, 255), layer)
    if eyes:
        for ex in (-1, 1):
            x = cx + ex * rx * 0.3 + look; y = cy - ry * 0.05
            C.ellipse(x, y, 1.8, 2.2, eye_col, layer)
            C.set(x, y - 1, (255, 255, 255), layer)
            C.glow(x, y, 5, eye_col, 0.35)

def tentacles(C, cx, y0, n, length, spread, col, seed=1, phase=0.0, width=1, layer=0, sway=4.0):
    rnd = random.Random(seed)
    c = hexc(col) if isinstance(col, str) else col
    for k in range(n):
        x0 = cx + (k - (n - 1) / 2) * spread
        L = length * rnd.uniform(0.7, 1.1)
        ph = rnd.uniform(0, math.tau) + phase
        for j in range(int(L)):
            t = j / L
            x = x0 + math.sin(t * 6 + ph) * sway * t + (k - (n - 1) / 2) * t * 2
            y = y0 + j
            fade = 1 - t * 0.8
            if 0 <= int(x) < C.w and 0 <= int(y) < C.h:
                C.px[int(y)][int(x)] = mix(C.px[int(y)][int(x)], c, 0.85 * fade)
                if width > 1 and t < 0.6:
                    C.px[int(y)][int(x) + 1 if int(x) + 1 < C.w else int(x)] = mix(C.px[int(y)][int(x)], c, 0.5 * fade)
                if layer:
                    C.mask[int(y)][int(x)] = layer
            if j % 9 == 0:
                C.set(x, y, (255, 240, 255))
