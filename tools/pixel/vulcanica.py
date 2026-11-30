"""Vulcânica: a volcanic sorceress with a ring of fire, hurling a molten orb as the volcano erupts behind her."""
import sys, math, random
sys.path.insert(0, sys.argv[1])
from art import *
from sp_pyr import *

C = Canvas()
rnd = random.Random(241)
C.vgrad(0, H - 1, ramp('#1a0606', '#3a0a08', '#5a140a', '#7a1e0c', '#4a1008', '#1e0604'))
# the volcano erupting
C.poly([(10, 179), (50, 70), (78, 70), (124, 179)], hexc('#1a0a08'))
C.poly([(50, 70), (78, 70), (72, 80), (56, 80)], LAVA[2])
for k in range(5):   # lava rivulets down the slope
    x = 54 + k * 5
    pts = [(x, 78)]
    for j in range(14):
        pts.append((pts[-1][0] + rnd.randint(-2, 2) + (k - 2) * 0.6, pts[-1][1] + 7))
    for a, b in zip(pts, pts[1:]):
        C.line(a[0], a[1], b[0], b[1], LAVA[2 + (k % 2)])
# plume of fire and ash
for k in range(140):
    a = rnd.uniform(-2.6, -0.5); r = rnd.uniform(4, 70)
    x = 64 + math.cos(a) * r * 0.7; y = 70 + math.sin(a) * r
    C.ellipse(x, y, rnd.uniform(1, 3), rnd.uniform(1, 3), rnd.choice([LAVA[2], LAVA[3], hexc('#3a2020'), hexc('#2a1616')]))
C.glow(64, 50, 60, hexc('#ff6a10'), 0.55)
# flying lava bombs
for k in range(10):
    x = rnd.randint(4, 124); y = rnd.randint(4, 60)
    C.ellipse(x, y, 1.6, 1.6, LAVA[3]); C.line(x, y, x + rnd.randint(-4, 4), y + 5, LAVA[1])

L1 = 1
robe = ramp('#5a1a02', '#a03a06', '#e0660e', '#ff9a2a', '#ffd070')
cx = 56
Lk = (0.6, -0.4, 0.6)
# flowing robes
pts = [(8, 179), (26, 150), (36, 132), (34, 116), (cx - 8, 106), (cx + 10, 106), (78, 116), (76, 132), (86, 150), (104, 179)]
shade_poly(C, pts, robe, Lk, L1)
for k in range(6):
    C.line(cx - 22 + k * 9, 122, cx - 30 + k * 12, 179, robe[1], L1)
C.rect(36, 130, 76, 134, hexc('#2a0a04'), L1)
for k in range(7):
    C.set(38 + k * 6, 132, LAVA[3], L1)
C.poly([(cx - 8, 106), (cx + 1, 124), (cx + 10, 106)], ROCK[2], L1)
# arm thrust out to the right hurling the molten orb
capsule(C, 76, 114, 96, 104, 5, 4, ROCK, Lk, L1)
capsule(C, 98, 106, 108, 92, 4, 3.5, ROCK, Lk, L1)
ball(C, 109, 89, 4, 4, ROCK, Lk, L1)
C.glow(108, 74, 28, hexc('#ff8a20'), 0.8)
ball(C, 108, 74, 9, 9, [LAVA[1], LAVA[2], LAVA[3], LAVA[4], hexc('#ffffff')], (0.3, -0.6, 0.7), 0, band=0.0)
for k in range(14):
    a = rnd.uniform(0, math.tau)
    C.line(108 + math.cos(a) * 10, 74 + math.sin(a) * 10, 108 + math.cos(a) * 15, 74 + math.sin(a) * 15, LAVA[3])
# other arm raised in a spell gesture
capsule(C, 36, 114, 22, 104, 5, 4, ROCK, Lk, L1)
capsule(C, 22, 104, 18, 84, 4, 3.5, ROCK, Lk, L1)
ball(C, 18, 81, 3.6, 3.6, ROCK, Lk, L1)
for k in range(4):
    C.glow(18, 76 - k * 6, 4, LAVA[2], 0.35)
# head with hair of flowing flame and a halo ring of fire
ball(C, cx + 2, 88, 14, 16, ROCK, Lk, L1)
for k in range(9):
    a = math.pi + k / 8 * math.pi
    x = cx + 2 + math.cos(a) * 12; y = 84 + math.sin(a) * 13
    C.poly([(x - 3, y + 2), (x + math.cos(a) * 9 + rnd.randint(-2, 2), y + math.sin(a) * 9 - 4), (x + 3, y + 2)], LAVA[2 + k % 3], L1)
for a in range(0, 360, 3):
    x = cx + 2 + math.cos(math.radians(a)) * 22; y = 82 + math.sin(math.radians(a)) * 22
    if not C.mask[int(y)][int(x)] if 0 <= x < W and 0 <= y < H else False:
        C.set(x, y, LAVA[3])
C.glow(cx + 2, 82, 30, hexc('#ff6a10'), 0.25)
ember_eyes(C, cx - 3, cx + 7, 88, L1, col=(255, 220, 80))
C.line(cx - 1, 96, cx + 5, 95, LAVA[2], L1)
cracks(C, L1, 40, 11)
finish(C, (1,), rim_dir=(1, -1), rim_col=hexc('#ffc060'), rim_k=0.65, out_dark=(6, 0, 0), out_k=0.85)
vignette(C, 0.35)
save(C, sys.argv[2])
