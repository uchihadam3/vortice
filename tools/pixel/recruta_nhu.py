"""Recruta Nhul: a small Nhul soldier in a little helmet, lantern held in a tentacle, on the glowing grid of the void."""
import sys, math, random
sys.path.insert(0, sys.argv[1])
from art import *
from sp_nhu import *

C = Canvas()
rnd = random.Random(301)
C.vgrad(0, H - 1, ramp('#04020c', '#080418', '#0e0626', '#140a34', '#0e0626', '#06030f'))
C.stars(110, 120, seed=81)
# glowing grid floor in perspective
for k in range(-16, 17):
    C.line(64 + k * 3, 110, 64 + k * 22, H, hexc('#5a2ab8'))
for j in range(10):
    t = (j / 9) ** 1.8
    y = 110 + t * 69
    C.line(0, y, W - 1, y, hexc('#7a4ae0') if j % 2 else hexc('#5a2ab8'))
C.glow(64, 112, 70, hexc('#7a3aff'), 0.3)
# floating geometric shapes on the horizon
for (x, y, s) in ((18, 90, 6), (104, 84, 8), (90, 100, 4)):
    C.poly([(x, y - s), (x + s, y), (x, y + s), (x - s, y)], hexc('#3a1a7a'))
    C.line(x, y - s, x + s, y, hexc('#a07aff')); C.line(x + s, y, x, y + s, hexc('#a07aff'))

L1 = 1
cx = 60
steel = ramp('#14141e', '#24243a', '#3a3a5a', '#5a5a80', '#8a8ab0')
tentacles(C, cx, 108, 6, 40, 3.2, '#c0a0ff', seed=31, phase=0.6, width=2, sway=4)
# a tentacle holding up the lantern
pts = []
for j in range(24):
    t = j / 23
    pts.append((cx + 16 + t * 18, 106 - math.sin(t * math.pi) * 10 - t * 18))
for a, b in zip(pts, pts[1:]):
    capsule(C, a[0], a[1], b[0], b[1], 2.4, 2.2, ramp('#6a4ab0', '#9a7ae0', '#c8b0ff', '#f0e8ff'), (0.3, -0.6, 0.7), L1)
lx, ly = pts[-1][0] + 2, pts[-1][1] + 6
C.line(lx, ly - 6, lx, ly - 2, hexc('#3a3a5a'), 2)
C.rect(lx - 5, ly - 2, lx + 5, ly + 10, hexc('#ffd870'), 2)
C.rect(lx - 3, ly, lx + 3, ly + 8, hexc('#fff4c0'), 2)
C.rect(lx - 6, ly - 3, lx + 6, ly - 2, hexc('#3a3a5a'), 2); C.rect(lx - 6, ly + 10, lx + 6, ly + 11, hexc('#3a3a5a'), 2)
C.glow(lx, ly + 4, 30, hexc('#ffc060'), 0.65)
# a little round shield strapped to its side
ball(C, cx - 22, 104, 8, 9, steel, (0.4, -0.6, 0.6), 2)
C.ellipse(cx - 22, 104, 3, 3, hexc('#c0a0ff'), 2)
# the small bell, eager eyes
bell(C, cx, 92, 20, 17, '#a07ae0', L1, alpha=0.85, seed=33, look=2, eye_col=(255, 255, 220))
# the oversized little helmet
ball(C, cx, 78, 17, 9, steel, (0.4, -0.6, 0.6), L1, cond=lambda x, y, dx, dy: dy < 0.5)
C.line(cx - 17, 82, cx + 17, 82, steel[4], L1)
C.rect(cx - 2, 70, cx + 2, 74, hexc('#ffd060'), L1)
C.line(cx, 64, cx, 69, steel[3], L1)
C.ellipse(cx, 63, 2, 2, hexc('#ff6a8a'), L1)   # a plume ball
finish(C, (1, 2), rim_dir=(1, -1), rim_col=hexc('#ffe0a0'), rim_k=0.45, out_dark=(6, 0, 16), out_k=0.6)
sparkles(C, 24, (0, 0, 127, 120), [hexc('#ffffff'), hexc('#d0b0ff')], seed=34, cross=0.3)
vignette(C, 0.3)
save(C, sys.argv[2])
