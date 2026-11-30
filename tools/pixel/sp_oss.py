"""Ossari look: amber chitin, compound eyes, mandibles, antennae, segmented plates."""
from art import *
import math

def chitin(k=0):
    """Amber chitin ramp; k darkens it for older or soldier castes."""
    base = ['#2a0e04', '#6a2a08', '#b05a10', '#e8881a', '#ffc040', '#fff0a0']
    return [mix(hexc(h), (20, 6, 0), k) for h in base]

def bug_head(C, cx, cy, s, ch, layer, eye=(60, 220, 140), L=(0.5, -0.6, 0.6), mand=True, antennae=True, look=0):
    # antennae first so the head covers their roots
    if antennae:
        for sx in (-1, 1):
            pts = [(cx + sx * 5 * s, cy - 9 * s), (cx + sx * 10 * s, cy - 20 * s), (cx + sx * 18 * s, cy - 26 * s)]
            capsule(C, pts[0][0], pts[0][1], pts[1][0], pts[1][1], 1.4 * s, 1.0 * s, ch[1:5], L, layer)
            capsule(C, pts[1][0], pts[1][1], pts[2][0], pts[2][1], 1.0 * s, 0.8 * s, ch[1:5], L, layer)
            ball(C, pts[2][0], pts[2][1], 1.8 * s, 1.8 * s, ch[2:6], L, layer)
    # head capsule: wide at the eyes, narrowing to the jaw
    ball(C, cx, cy, 12 * s, 11 * s, ch, L, layer, band=0.0)
    ball(C, cx, cy + 7 * s, 8 * s, 7 * s, ch, L, layer, band=0.0)
    # forehead plate line
    C.line(cx - 6 * s, cy - 6 * s, cx + 6 * s, cy - 6 * s, ch[1], layer)
    C.line(cx, cy - 10 * s, cx, cy - 6 * s, ch[1], layer)
    # compound eyes with facet sparkle
    for sx in (-1, 1):
        ex, ey = cx + sx * 7 * s + look, cy - 1 * s
        ball(C, ex, ey, 4.6 * s, 5.4 * s, [mix(eye, (0, 0, 0), 0.75), mix(eye, (0, 0, 0), 0.45), eye, mix(eye, (255, 255, 255), 0.45)], (0.4, -0.6, 0.7), layer, band=0.0)
        for fy in range(int(ey - 4 * s), int(ey + 5 * s), 2):
            for fx in range(int(ex - 4 * s), int(ex + 5 * s), 2):
                if ((fx - ex) / (4.6 * s)) ** 2 + ((fy - ey) / (5.4 * s)) ** 2 < 0.8 and (fx + fy) % 4 == 0:
                    C.set(fx, fy, mix(C.get(fx, fy), (0, 0, 0), 0.35), layer)
        C.set(ex - sx * 1 * s - 1, ey - 2 * s, (255, 255, 255), layer)
        C.set(ex - sx * 1 * s, ey - 2 * s, (255, 255, 255), layer)
    # mandibles
    if mand:
        for sx in (-1, 1):
            p0 = (cx + sx * 4 * s, cy + 11 * s)
            p1 = (cx + sx * 7 * s, cy + 16 * s)
            p2 = (cx + sx * 2 * s, cy + 19 * s)
            capsule(C, p0[0], p0[1], p1[0], p1[1], 2.2 * s, 1.6 * s, ch[:5], L, layer)
            capsule(C, p1[0], p1[1], p2[0], p2[1], 1.6 * s, 0.7 * s, ch[:5], L, layer)

def plates(C, cx, y0, y1, w0, w1, ch, layer, n=4, L=(0.5, -0.6, 0.6)):
    """Segmented chitin plates down a torso or abdomen."""
    for i in range(n):
        t0 = i / n; t1 = (i + 1) / n
        ya = y0 + (y1 - y0) * t0; yb = y0 + (y1 - y0) * t1
        wa = w0 + (w1 - w0) * t0; wb = w0 + (w1 - w0) * t1
        shade_poly(C, [(cx - wa, ya), (cx + wa, ya), (cx + wb, yb), (cx - wb, yb)], ch, L, layer, bulge=0.8)
        C.line(cx - wb, yb, cx + wb, yb, ch[0], layer)
        C.line(cx - wa + 1, ya + 1, cx + wa - 1, ya + 1, ch[4], layer)
