"""Sonhador (v2): a sleepy Nhul in a nightcap and teal scarf drifting through a pastel dreamscape of bubbles and cards."""
import sys, math
sys.path.insert(0, sys.argv[1])
from sp2 import *
A = Art(seed=281); C = hexc
teal = dict(base=C('#2a90a8'), shadow=C('#14586a'), light=C('#6ac8dc'), deep=C('#0a2a34'))
A.vgrad(['#1a1a4a', '#2a2a6a', '#4a3a8a', '#7a5aa8', '#b088c0', '#e0b0c8'], 0, H)
sky_stars(A, 90, 160, ('#ffffff', '#ffe6fa'))
A.paint(A.ell(196, 60, 24, 24), C('#fff4d8'))
A.paint(A.ell(206, 52, 22, 22), C('#2c2c6c'))
A.glow(188, 64, 44, C('#fff0c0'), 0.3)
for _ in range(34):
    x, y = A.rnd.uniform(-20, 276), A.rnd.uniform(280, 380)
    A.paint(A.ell(x, y, A.rnd.uniform(16, 32), A.rnd.uniform(10, 18)), mixc(C('#f0d0e8'), C('#b090c8'), A.rnd.random() * 0.6))
for _ in range(12):
    x, y, r = A.rnd.uniform(16, 240), A.rnd.uniform(24, 260), A.rnd.uniform(8, 16)
    if 60 < x < 200 and 90 < y < 250:
        continue
    A.paint(A.mask(ellipse_pts(x, y, r, r)) - A.mask(ellipse_pts(x, y, r - 1.4, r - 1.4)), C('#ffffff'))
    A.paint(A.ell(x - r * 0.4, y - r * 0.5, 1.6, 1.6), C('#ffffff'))
    A.paint(A.ell(x, y + r * 0.2, r * 0.35, r * 0.35), C(A.rnd.choice(['#ffd060', '#5ad8ff', '#ff8ac8', '#9aff8a'])))
for _ in range(8):
    x, y, a = A.rnd.uniform(12, 244), A.rnd.uniform(30, 290), A.rnd.uniform(-0.7, 0.7)
    if 60 < x < 200 and 90 < y < 250:
        continue
    pts = [(x + math.cos(a) * u - math.sin(a) * v, y + math.sin(a) * u + math.cos(a) * v) for (u, v) in ((-9, -13), (9, -13), (9, 13), (-9, 13))]
    A.paint(A.mask(pts), C('#2a1a4a'))
    A.paint(A.mask([((p[0] - x) * 0.78 + x, (p[1] - y) * 0.78 + y) for p in pts]), C('#8a6ad8'))
    A.paint(A.ell(x, y, 2.4, 2.4), C('#ffd060'))
A.char[:] = 0
cx = 124
tentacles(A, cx - 6, 196, 7, 90, 5.2, '#a890ff', sway=18, width=2.4, phase=0.3)
bell(A, cx, 172, 44, 38, '#8f6cff', alpha=0.85, lid=True)
for (bx, by) in ((cx - 22, 178), (cx + 22, 178)):
    A.paint(A.ell(bx, by, 6, 3), C('#ff9ad0'), alpha=0.6)
A.paint(A.line_mask(smooth([(cx - 4, 186), (cx, 189), (cx + 4, 186)], closed=False), 1.4), C('#3a1a6a'))
A.shade(A.ell(cx, 192, 44, 8), **teal, L=(0.4, -1), s=2, h=1)
for k in range(6):
    A.paint(A.line_mask([(cx - 36 + k * 14, 186), (cx - 34 + k * 14, 198)], 1.2), teal['shadow'])
sc = A.mask(stroke_pts(smooth([(cx + 36, 194), (cx + 64, 186), (cx + 84, 168), (cx + 104, 160)], closed=False, n=10), 10, 4))
A.shade(sc, **teal, L=(0.4, -1), s=2, h=1)
cap = A.mask(smooth([(cx - 22, 140), (cx + 22, 138), (cx + 56, 118), (cx + 10, 126)], n=6))
A.shade(cap, **teal, L=(0.4, -1), s=2.5, h=1.2)
A.shade(A.ell(cx + 58, 116, 6, 6), C('#ffffff'), C('#c8c8e0'), C('#ffffff'), L=(0.4, -1), s=1.5, h=0.8)
rimlight(A, 0, -2.2, '#ffffff', 0.35)
A.dots(40, (0, 0, 256, 358), ['#ffffff', '#ffe0f8'], r=(0.5, 1.1), cross=0.35)
A.save(sys.argv[2], colors=110)
