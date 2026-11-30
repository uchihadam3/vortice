"""Sonhador: a sleepy Nhul in a teal scarf drifting through a pastel dreamscape of bubbles and floating cards."""
import sys, math, random
sys.path.insert(0, sys.argv[1])
from art import *
from sp_nhu import *

C = Canvas()
rnd = random.Random(281)
C.vgrad(0, H - 1, ramp('#1a1a4a', '#2a2a6a', '#4a3a8a', '#7a5aa8', '#b088c0', '#e0b0c8'))
C.stars(80, 60, seed=61, cols=((255, 255, 255), (255, 230, 250)))
# crescent moon
C.ellipse(96, 30, 12, 12, hexc('#fff4d8'))
C.ellipse(101, 26, 11, 11, hexc('#2a2a6a'))
C.glow(92, 32, 22, hexc('#fff0c0'), 0.3)
# soft cloud bank below
for k in range(26):
    x = rnd.randint(-10, 138); y = rnd.randint(140, 185)
    C.ellipse(x, y, rnd.randint(8, 16), rnd.randint(5, 9), mix(hexc('#f0d0e8'), hexc('#b090c8'), rnd.random() * 0.6))
# dream bubbles with tiny memories inside
for k in range(9):
    x = rnd.randint(8, 120); y = rnd.randint(14, 130); r = rnd.uniform(4, 9)
    if 30 < x < 96 and 40 < y < 120:
        continue
    C.ellipse(x, y, r, r, hexc('#ffffff'), cond=lambda X, Y, dx, dy: dx * dx + dy * dy > 0.78)
    C.set(x - r * 0.4, y - r * 0.5, hexc('#ffffff'))
    inner = rnd.choice(['#ffd060', '#5ad8ff', '#ff8ac8', '#9aff8a'])
    C.ellipse(x, y + r * 0.2, r * 0.35, r * 0.35, hexc(inner))
# drifting cards
for k in range(6):
    x = rnd.randint(6, 120); y = rnd.randint(20, 150); a = rnd.uniform(-0.6, 0.6)
    w, h = 5, 7
    pts = [(x + math.cos(a) * -w - math.sin(a) * -h, y + math.sin(a) * -w + math.cos(a) * -h),
           (x + math.cos(a) * w - math.sin(a) * -h, y + math.sin(a) * w + math.cos(a) * -h),
           (x + math.cos(a) * w - math.sin(a) * h, y + math.sin(a) * w + math.cos(a) * h),
           (x + math.cos(a) * -w - math.sin(a) * h, y + math.sin(a) * -w + math.cos(a) * h)]
    if 34 < x < 94 and 50 < y < 120:
        continue
    C.poly(pts, hexc('#2a1a4a'))
    C.poly([(p[0] * 0.8 + x * 0.2, p[1] * 0.8 + y * 0.2) for p in pts], hexc('#8a6ad8'))
    C.set(x, y, hexc('#ffd060'))

L1 = 1
teal = ramp('#0a2a34', '#14485a', '#226a80', '#3a90a8', '#6ac0d0')
cx = 62
# lying on its side, tentacles trailing lazily to the left
tentacles(C, cx - 4, 100, 7, 44, 2.6, '#a890ff', seed=13, phase=0.3, width=2, sway=9)
bell(C, cx, 86, 22, 19, '#8f6cff', L1, alpha=0.82, eyes=False, seed=15)
# closed sleepy eyes and a tiny smile
for ex in (-1, 1):
    x = cx + ex * 7
    C.line(x - 2, 86, x + 2, 86, hexc('#3a1a6a'), L1)
    C.set(x - 2, 85, hexc('#3a1a6a'), L1); C.set(x + 2, 85, hexc('#3a1a6a'), L1)
C.line(cx - 2, 91, cx + 2, 91, hexc('#3a1a6a'), L1)
C.set(cx - 9, 89, hexc('#ff9ad0'), L1); C.set(cx + 9, 89, hexc('#ff9ad0'), L1)
# cosy teal scarf wrapped around the rim, one end floating
ball(C, cx, 96, 22, 4, teal, (0.4, -0.6, 0.6), L1)
for k in range(5):
    C.line(cx - 18 + k * 9, 93, cx - 16 + k * 9, 99, teal[1], L1)
prev = None
for j in range(18):
    t = j / 17
    x = cx + 18 + t * 26 + math.sin(t * 6) * 3; y = 96 - t * 18 + math.sin(t * 5) * 3
    r = 3 - t * 1.2
    if prev:
        capsule(C, prev[0], prev[1], x, y, prev[2], r, teal, (0.4, -0.6, 0.6), L1)
    prev = (x, y, r)
# a tiny nightcap
C.poly([(cx - 10, 70), (cx + 10, 69), (cx + 24, 60), (cx + 4, 64)], hexc('#3a90a8'), L1)
C.ellipse(cx + 25, 59, 2.5, 2.5, hexc('#ffffff'), L1)
finish(C, (1,), rim_dir=(0, -1), rim_col=hexc('#ffffff'), rim_k=0.35, out_dark=(16, 6, 40), out_k=0.55)
sparkles(C, 30, (0, 0, 127, 178), [hexc('#ffffff'), hexc('#ffe0f8')], seed=14, cross=0.35)
vignette(C, 0.25)
save(C, sys.argv[2])
