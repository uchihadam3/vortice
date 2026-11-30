"""Vidente Nhul: a seer jellyfish with golden adornments gazing into an orb that shows a card, in a nebula."""
import sys, math, random
sys.path.insert(0, sys.argv[1])
from art import *
from sp_nhu import *

C = Canvas()
rnd = random.Random(271)
C.vgrad(0, H - 1, ramp('#0a0418', '#160828', '#240c3a', '#30104a', '#1e0a34', '#0c0420'))
# nebula clouds in pink and gold
for (x, y, r, col) in ((24, 40, 40, '#ff6ad0'), (100, 30, 36, '#ffb050'), (80, 120, 50, '#9a5aff'), (20, 140, 30, '#5ad0ff')):
    C.glow(x, y, r, hexc(col), 0.35)
for k in range(400):
    x = rnd.randint(0, W - 1); y = rnd.randint(0, H - 1)
    n = math.sin(x * 0.08) + math.cos(y * 0.06) + math.sin((x + y) * 0.05)
    if n > 1.3:
        C.px[y][x] = mix(C.px[y][x], hexc('#ffc8f0'), 0.25)
C.stars(H, 110, seed=51)

L1 = 1
gold = ramp('#6a4410', '#a8701c', '#e0a838', '#ffd870', '#fff4c0')
cx = 62
tentacles(C, cx, 74, 8, 60, 3.6, '#e0b0ff', seed=9, phase=1.0, width=2, sway=5)
# two tentacle arms curling around the orb below
for sx in (-1, 1):
    pts = []
    for j in range(30):
        t = j / 29
        pts.append((cx + sx * (10 + math.sin(t * 3.2) * 12), 72 + t * 40))
    for a, b in zip(pts, pts[1:]):
        capsule(C, a[0], a[1], b[0], b[1], 2.4, 2.2, ramp('#7a4ac0', '#a87ae8', '#d8b8ff', '#f8e8ff'), (0.3, -0.6, 0.7), L1)
# the orb showing a card
C.glow(cx, 112, 30, hexc('#ffe0a0'), 0.65)
ball(C, cx, 112, 13, 13, ramp('#3a2a6a', '#6a5aa8', '#a898e0', '#e0d8ff', '#ffffff'), (0.3, -0.6, 0.7), 2, band=0.0)
C.poly([(cx - 4, 106), (cx + 4, 106), (cx + 4, 118), (cx - 4, 118)], hexc('#1c1230'), 2)
C.poly([(cx - 3, 107), (cx + 3, 107), (cx + 3, 117), (cx - 3, 117)], hexc('#ffd060'), 2)
C.ellipse(cx, 112, 1.6, 2.4, hexc('#ff6ad0'), 2)
C.set(cx - 6, 104, hexc('#ffffff'), 2); C.set(cx - 5, 104, hexc('#ffffff'), 2)
ball(C, cx, 128, 9, 3, gold, (0.3, -0.6, 0.7), 2)   # orb stand
# the bell with a golden diadem and hanging chains
bell(C, cx, 62, 24, 20, '#d0a0ff', L1, alpha=0.82, seed=11, look=0, eye_col=(255, 220, 140))
for k in range(9):
    a = math.pi + 0.25 + k / 8 * (math.pi - 0.5)
    x = cx + math.cos(a) * 22; y = 62 + math.sin(a) * 18 + 6
    C.set(x, y, gold[3], L1)
C.line(cx - 22, 66, cx + 22, 66, gold[2], L1)
C.line(cx - 22, 67, cx + 22, 67, gold[1], L1)
for k in range(5):
    x = cx - 16 + k * 8
    C.line(x, 68, x, 74 + (k % 2) * 3, gold[3], L1)
    ball(C, x, 75 + (k % 2) * 3, 1.4, 1.4, ramp('#5a1a6a', '#c03aff', '#ff9aff'), (0.3, -0.6, 0.7), L1)
ball(C, cx, 46, 3, 3, ramp('#1a5a6a', '#3ad0e0', '#c0ffff', '#ffffff'), (0.3, -0.6, 0.7), L1)   # third eye gem
# halo
for a in range(0, 360, 2):
    x = cx + math.cos(math.radians(a)) * 30; y = 40 + math.sin(math.radians(a)) * 6
    if not (math.sin(math.radians(a)) > 0.1 and abs(x - cx) < 24):
        C.set(x, y, gold[3])
C.glow(cx, 40, 30, hexc('#ffd870'), 0.25)
finish(C, (1, 2), rim_dir=(0, -1), rim_col=hexc('#fff0ff'), rim_k=0.35, out_dark=(10, 0, 20), out_k=0.6)
sparkles(C, 26, (0, 0, 127, 178), [hexc('#fff4c0'), hexc('#ffd0ff')], seed=12, cross=0.35)
vignette(C, 0.3)
save(C, sys.argv[2])
