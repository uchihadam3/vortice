"""Recruta Murk: a frog soldier pushing forward behind his shield in the pouring rain."""
import sys, math, random
sys.path.insert(0, sys.argv[1])
from art import *
from sp_mur import *

C = Canvas()
rnd = random.Random(201)
C.vgrad(0, H - 1, ramp('#0c1420', '#142030', '#1c2c40', '#24384c', '#1a2a38', '#101c26'))
# lightning in the distance
pts = [(96, 0)]
for k in range(8):
    pts.append((pts[-1][0] + rnd.randint(-6, 6), pts[-1][1] + rnd.randint(6, 10)))
for a, b in zip(pts, pts[1:]):
    C.line(a[0], a[1], b[0], b[1], hexc('#e0f0ff'))
C.glow(96, 30, 40, hexc('#8ab0e0'), 0.35)
# palisade wall and mud field
for x in range(0, W, 7):
    h = rnd.randint(20, 30)
    C.rect(x, 100 - h, x + 5, 108, hexc('#1a1610')); C.poly([(x, 100 - h), (x + 2.5, 94 - h), (x + 5, 100 - h)], hexc('#1a1610'))
C.vgrad(108, H - 1, ramp('#2a2418', '#1e1a12', '#14120c'))
for k in range(30):   # puddles
    x = rnd.randint(0, W); y = rnd.randint(112, 176)
    C.ellipse(x, y, rnd.randint(3, 8), 1.2, hexc('#4a5a6a'))
    C.set(x - 1, y, hexc('#8aa0b8'))

L1 = 1
skin = frog_skin('#5aa060')
slate = ramp('#121820', '#1e2834', '#2e3c4c', '#46586c', '#6a7e94')
cx = 58
Lk = (-0.5, -0.6, 0.6)
# legs braced, leaning into the shield
capsule(C, cx - 4, 140, cx - 22, 172, 7, 5, skin, Lk, L1)
capsule(C, cx + 10, 140, cx + 18, 174, 7, 5, skin, Lk, L1)
for k in range(3):
    C.line(cx - 22, 172, cx - 28 + k * 4, 177, skin[1], L1)
    C.line(cx + 18, 174, cx + 14 + k * 4, 178, skin[1], L1)
# armoured body
ball(C, cx + 2, 124, 20, 20, slate, Lk, L1)
for y in (116, 126, 136):
    C.line(cx - 16, y, cx + 20, y, slate[0], L1)
    C.line(cx - 16, y + 1, cx + 20, y + 1, slate[4], L1)
# spear over the shoulder
C.line(cx + 22, 150, cx + 46, 30, hexc('#5a4228'), L1); C.line(cx + 23, 150, cx + 47, 30, hexc('#8a6a40'), L1)
C.poly([(cx + 44, 30), (cx + 48, 18), (cx + 50, 32)], hexc('#b8c8d8'), L1)
capsule(C, cx + 18, 116, cx + 30, 104, 5, 4, skin, Lk, L1)
# big round shield up front, rain splashing off it
shield_r = ramp('#14202c', '#223446', '#344c64', '#4a6a88', '#7a9ab8')
ball(C, cx - 16, 122, 22, 24, shield_r, Lk, 2)
C.ellipse(cx - 16, 122, 22, 24, hexc('#c8d8e8'), 2, cond=lambda x, y, dx, dy: dx * dx + dy * dy > 0.88)
ball(C, cx - 16, 122, 6, 6, slate, Lk, 2)
for k in range(8):   # painted lily emblem
    a = k / 8 * math.tau
    C.line(cx - 16 + math.cos(a) * 8, 122 + math.sin(a) * 8, cx - 16 + math.cos(a) * 14, 122 + math.sin(a) * 14, hexc('#5aa060'), 2)
for k in range(16):   # splashes
    a = rnd.uniform(-2.6, -0.5); r = 24
    x = cx - 16 + math.cos(a) * r; y = 122 + math.sin(a) * r
    C.line(x, y, x + math.cos(a) * 3, y + math.sin(a) * 3, hexc('#c8e0ff'))
# head peeking over the shield, helmet dripping, determined
frog_head(C, cx + 6, 92, 1.0, skin, L1, iris=(255, 220, 80), L=Lk, mood='flat', look=-2, seed=14)
ball(C, cx + 6, 80, 15, 7, slate, Lk, L1, cond=lambda x, y, dx, dy: dy < 0.4)
C.line(cx - 9, 82, cx + 21, 82, slate[4], L1)
for k in range(4):
    C.line(cx - 6 + k * 8, 83, cx - 6 + k * 8, 86, hexc('#9ab8d8'), L1)
for ex in (-1, 1):   # brows furrowed
    C.line(cx + 6 + ex * 9 - 3, 83 + (1 if ex < 0 else 0), cx + 6 + ex * 9 + 3, 83 + (0 if ex < 0 else 1), skin[0], L1)
# pouring rain
for k in range(240):
    x = rnd.randint(-20, W); y = rnd.randint(0, H)
    for j in range(rnd.randint(4, 8)):
        xx, yy = x + j // 2, y + j
        if 0 <= xx < W and 0 <= yy < H:
            C.px[yy][xx] = mix(C.px[yy][xx], hexc('#a8c0e0'), 0.4)
finish(C, (1, 2), rim_dir=(-1, -1), rim_col=hexc('#c8e0ff'), rim_k=0.5, out_dark=(2, 4, 8), out_k=0.8)
vignette(C, 0.35)
save(C, sys.argv[2])
