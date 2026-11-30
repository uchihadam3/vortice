"""Medusa do Vazio: a translucent violet jellyfish drifting through the void before an eclipse."""
import sys, math, random
sys.path.insert(0, sys.argv[1])
from art import *
from sp_nhu import *

C = Canvas()
rnd = random.Random(261)
C.vgrad(0, H - 1, ramp('#020106', '#06030e', '#0a0618', '#0e0820', '#08041a', '#04020c'))
C.stars(H, 140, seed=41, cols=((255, 255, 255), (200, 170, 255), (255, 200, 240)))
# an eclipse behind: dark disc with a violet corona
C.glow(78, 46, 46, hexc('#7a3aff'), 0.5)
for a in range(0, 360):
    r = 22 + math.sin(a * 0.5) * 1.5 + (2 if a % 11 == 0 else 0)
    C.set(78 + math.cos(math.radians(a)) * r, 46 + math.sin(math.radians(a)) * r, hexc('#e0c0ff'))
C.ellipse(78, 46, 21, 21, hexc('#020106'))
C.ellipse(78, 46, 23, 23, hexc('#fff0ff'), cond=lambda x, y, dx, dy: dx * dx + dy * dy > 0.9 and dx > 0.3)
# distant tiny jellies
for k in range(6):
    x = rnd.randint(6, 120); y = rnd.randint(100, 170)
    bell(C, x, y, 3, 3, '#6a4ab8', 0, alpha=0.5, eyes=False, seed=k)
    tentacles(C, x, y + 1, 3, 8, 1.2, '#6a4ab8', seed=k, sway=1.5)

L1 = 1
cx = 56
tentacles(C, cx, 92, 9, 80, 3.4, '#c89aff', seed=3, phase=0.5, width=2, sway=7)
tentacles(C, cx, 92, 4, 50, 5, '#ffb0f0', seed=7, phase=2.0, width=2, sway=5)
# frilly oral arms in the middle
for k in range(3):
    pts = []
    for j in range(40):
        t = j / 39
        pts.append((cx - 4 + k * 4 + math.sin(t * 5 + k) * 5 * t, 90 + j * 1.2))
    for a, b in zip(pts, pts[1:]):
        capsule(C, a[0], a[1], b[0], b[1], 2.2 * (1 - (a[1] - 90) / 60) + 0.6, 1.8 * (1 - (b[1] - 90) / 60) + 0.6, ramp('#5a2aa8', '#8a5ad8', '#c09aff', '#f0d8ff'), (0.3, -0.6, 0.7), L1)
bell(C, cx, 84, 26, 22, '#b685ff', L1, alpha=0.8, seed=5, look=1)
C.glow(cx, 76, 26, hexc('#d0a0ff'), 0.4)
finish(C, (1,), rim_dir=(0, -1), rim_col=hexc('#ffffff'), rim_k=0.35, out_dark=(4, 0, 14), out_k=0.6)
sparkles(C, 30, (0, 0, 127, 178), [hexc('#ffffff'), hexc('#e0c0ff')], seed=8, cross=0.3)
vignette(C, 0.3)
save(C, sys.argv[2])
