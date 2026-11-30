"""Escavadora: a goggled digger smashing through a tunnel wall, light and rubble bursting in."""
import sys, math, random
sys.path.insert(0, sys.argv[1])
from art import *
from sp_oss import *

C = Canvas()
rnd = random.Random(141)
rock = ramp('#140c08', '#22160e', '#342418', '#4a3624', '#644a32')
C.vgrad(0, H - 1, ramp('#1a100a', '#22160e', '#2a1c12', '#1a100a'))
# rock wall texture: chunky blocks
for k in range(90):
    x = rnd.randint(-6, 128); y = rnd.randint(-6, 178); w = rnd.randint(6, 16); h = rnd.randint(5, 12)
    c = rock[rnd.randint(1, 3)]
    shade_poly(C, [(x, y), (x + w, y + 1), (x + w - 1, y + h), (x + 1, y + h - 1)], rock, (0.5, -0.6, 0.6), 0, bulge=0.9)
# the breach: a hole to a bright cavern of glowing crystals on the right
hole = [(84, 28), (110, 20), (126, 40), (124, 90), (104, 104), (82, 92), (76, 60)]
from px import _inside
glowr = ramp('#fff4d0', '#ffd890', '#ffb860', '#e0904a')
for y in range(16, 108):
    for x in range(72, 128):
        if _inside(x + 0.5, y + 0.5, hole):
            d = math.hypot(x - 104, y - 58) / 50
            C.set(x, y, glowr[min(3, int(d * 4 + (BAYER[y % 4][x % 4] / 16)))])
# glowing crystals in the cavern beyond
for (x, y) in ((112, 84), (118, 70), (96, 90)):
    C.poly([(x - 3, y + 6), (x, y - 6), (x + 3, y + 6)], hexc('#9af0ff'))
# re-draw rock around the hole edge so the opening is jagged
for k in range(len(hole)):
    a, b = hole[k], hole[(k + 1) % len(hole)]
    for j in range(12):
        t = j / 11
        x = a[0] + (b[0] - a[0]) * t; y = a[1] + (b[1] - a[1]) * t
        C.ellipse(x + rnd.uniform(-2, 2), y + rnd.uniform(-2, 2), rnd.uniform(1.5, 3), rnd.uniform(1.5, 3), rock[rnd.randint(2, 4)])
# light rays streaming out of the hole
for k in range(7):
    a = math.radians(180 + 10 + k * 9)
    for r in range(10, 120):
        x = 102 + math.cos(a) * r; y = 60 - math.sin(a) * r * 0.25 + r * 0.45
        if 0 <= x < W and 0 <= y < H and BAYER[int(y) % 4][int(x) % 4] < 6:
            C.px[int(y)][int(x)] = mix(C.px[int(y)][int(x)], hexc('#ffd890'), 0.35 * (1 - r / 120))
C.glow(102, 60, 50, hexc('#ffc070'), 0.5)

L1 = 1
ch = chitin(0.2)
cloth = ramp('#141a12', '#223022', '#344a34', '#4a664a', '#6a886a')
cx = 50
Lk = (0.8, -0.3, 0.5)
# kneeling body, work overalls
shade_poly(C, [(20, 179), (22, 150), (32, 132), (cx - 4, 124), (cx + 12, 124), (66, 132), (72, 150), (74, 179)], cloth, Lk, L1)
C.line(cx + 4, 126, cx + 4, 179, cloth[1], L1)
C.poly([(cx - 4, 124), (cx + 4, 140), (cx + 12, 124)], cloth[3], L1)
C.rect(26, 156, 70, 160, hexc('#6a4a2a'), L1)
for k in range(3):
    ball(C, 34 + k * 14, 164, 4, 3.5, ramp('#2a1a10', '#4a3220', '#6a4a2a', '#8a6a40'), Lk, L1)
# arms swinging the pick into the wall
capsule(C, 62, 134, 80, 110, 6, 5, ch, Lk, L1)
capsule(C, 30, 134, 22, 160, 6, 5, ch, Lk, L1)
ball(C, 80, 108, 4, 4, ch, Lk, L1)
C.line(78, 112, 96, 58, hexc('#6a4a2a'), L1); C.line(79, 112, 97, 58, hexc('#9a7040'), L1)
C.poly([(84, 56), (100, 52), (112, 60), (100, 58), (92, 62)], hexc('#b8b8c8'), L1)
C.line(84, 56, 112, 60, hexc('#ffffff'), L1)
# head with big brass goggles glinting in the light
ball(C, cx + 4, 120, 7, 5, ch, Lk, L1)
bug_head(C, cx + 6, 100, 1.5, ch, L1, eye=(120, 255, 200), L=Lk, look=2)
for sx in (-1, 1):
    ex, ey = cx + 6 + sx * 10.5 + 2, 99
    C.ellipse(ex, ey, 6.5, 6.5, hexc('#8a5a1a'), L1)
    C.ellipse(ex, ey, 5, 5, hexc('#2a6a5a'), L1)
    C.ellipse(ex - 1, ey - 1, 3, 3, hexc('#7affd0'), L1)
    C.set(ex - 2, ey - 2, hexc('#ffffff'), L1); C.set(ex - 1, ey - 3, hexc('#ffffff'), L1)
C.line(cx - 6, 98, cx + 20, 98, hexc('#4a2e10'), L1)
# rubble flying out of the impact
for k in range(26):
    x = 100 + rnd.uniform(-14, 18); y = 56 + rnd.uniform(-20, 30)
    s = rnd.uniform(1, 3.2)
    shade_poly(C, [(x - s, y), (x, y - s), (x + s, y + 0.4), (x, y + s)], rock, (0.5, -0.6, 0.6), 2, bulge=0.9)
for k in range(20):
    C.set(96 + rnd.randint(-10, 24), 40 + rnd.randint(0, 50), hexc('#ffe0a0'))
finish(C, (1, 2), rim_dir=(1, 0), rim_col=hexc('#ffe0a0'), rim_k=0.7, out_dark=(10, 4, 0), out_k=0.8)
vignette(C, 0.4)
save(C, sys.argv[2])
