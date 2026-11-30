"""Murk look: frog folk with wide mouths, big glossy eyes on top, spotted moist skin and a pale belly."""
from art import *
import math, random

def frog_skin(base):
    b = hexc(base)
    return [mix(b, (6, 14, 6), 0.7), mix(b, (6, 14, 6), 0.4), b, mix(b, (230, 255, 180), 0.3), mix(b, (240, 255, 210), 0.6)]

def frog_head(C, cx, cy, s, skin, layer, iris=(255, 200, 40), L=(0.5, -0.6, 0.6), mood='smile', look=0, spots=True, seed=1):
    rnd = random.Random(seed)
    # wide flat head with a pale chin
    ball(C, cx, cy, 16 * s, 11 * s, skin, L, layer, band=0.0)
    ball(C, cx, cy + 5 * s, 13 * s, 6 * s, [skin[2], skin[3], skin[4], mix(skin[4], (255, 255, 230), 0.4)], L, layer, cond=lambda x, y, dx, dy: dy > -0.1, band=0.0)
    if spots:
        for k in range(7):
            sx = cx + rnd.uniform(-12, 12) * s; sy = cy + rnd.uniform(-8, 1) * s
            C.ellipse(sx, sy, 1.4 * s, 1.1 * s, skin[1], layer)
    # bulging eyes on top
    for ex in (-1, 1):
        x = cx + ex * 9 * s; y = cy - 8 * s
        ball(C, x, y, 6 * s, 6 * s, skin, L, layer, band=0.0)
        ball(C, x + look * 0.5, y - 0.5 * s, 4.4 * s, 4.4 * s, [mix(iris, (0, 0, 0), 0.6), iris, mix(iris, (255, 255, 255), 0.35)], L, layer, band=0.0)
        C.rect(x - 2.6 * s + look, y - 0.8 * s, x + 2.6 * s + look, y + 0.6 * s, (12, 8, 6), layer)   # slit pupil
        C.set(x - 1.5 * s + look, y - 2.4 * s, (255, 255, 255), layer)
        C.set(x - 1.5 * s + look + 1, y - 2.4 * s, (255, 255, 255), layer)
    # mouth
    if mood == 'smile':
        for k in range(int(24 * s)):
            t = k / (24 * s)
            C.set(cx - 12 * s + t * 24 * s, cy + 2 * s + math.sin(t * math.pi) * 3 * s, skin[0], layer)
    elif mood == 'grin':
        for k in range(int(26 * s)):
            t = k / (26 * s)
            y = cy + 1 * s + math.sin(t * math.pi) * 5 * s
            C.set(cx - 13 * s + t * 26 * s, y, skin[0], layer)
            if 0.15 < t < 0.85:
                C.set(cx - 13 * s + t * 26 * s, y - 1, (240, 230, 220), layer)
    elif mood == 'sly':
        C.line(cx - 12 * s, cy + 3 * s, cx + 4 * s, cy + 4 * s, skin[0], layer)
        C.line(cx + 4 * s, cy + 4 * s, cx + 12 * s, cy, skin[0], layer)
    else:
        C.line(cx - 12 * s, cy + 3 * s, cx + 12 * s, cy + 3 * s, skin[0], layer)
    C.set(cx - 3 * s, cy - 2 * s, skin[0], layer); C.set(cx + 3 * s, cy - 2 * s, skin[0], layer)   # nostrils
    # wet highlight
    C.line(cx - 6 * s, cy - 5 * s, cx - 2 * s, cy - 6 * s, skin[4], layer)

def swamp_fog(C, y, k, col=(150, 200, 150)):
    for x in range(C.w):
        for yy in range(int(y) - 5, int(y) + 6):
            if 0 <= yy < C.h:
                d = abs(yy - y) / 6
                th = (BAYER[yy % 4][x % 4] + 0.5) / 16
                if (1 - d) * k * (0.6 + 0.4 * math.sin(x * 0.11 + y)) > th:
                    C.px[yy][x] = mix(C.px[yy][x], col, 0.25)
