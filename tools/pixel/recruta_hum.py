"""Recruta Humano: a nervous young recruit holding a lantern up on a foggy night dock."""
import sys, math, random
sys.path.insert(0, sys.argv[1])
from art import *

C = Canvas()
rnd = random.Random(51)
C.vgrad(0, H - 1, ramp('#0a0e18', '#121a26', '#1c2832', '#2a3640', '#3a4448', '#2a3236'))
C.moon(28, 30, 9, hexc('#d8dce8'), hexc('#7a8298'), hexc('#ffffff'), phase=(0.5, -0.2), craters=3, seed=12)
C.glow(28, 30, 26, hexc('#5a6a80'), 0.4)
# distant cranes and masts in the fog
for x0, h in ((70, 60), (100, 70), (112, 50)):
    C.line(x0, 100 - h, x0, 100, hexc('#2a3440'))
    C.line(x0 - 10, 100 - h + 4, x0 + 12, 100 - h, hexc('#2a3440'))
    C.line(x0 + 12, 100 - h, x0 + 12, 100 - h + 14, hexc('#2a3440'))
C.rect(0, 96, W - 1, 104, hexc('#1e2830'))
for k in range(9):
    C.set(rnd.randint(0, W - 1), rnd.randint(97, 102), hexc('#ffcf80'))
# water and fog bands
C.vgrad(104, H - 1, ramp('#18222a', '#121a22', '#0c1218'))
for y in range(106, H, 3):
    for k in range(3):
        x0 = rnd.randint(0, W); C.line(x0, y, x0 + rnd.randint(3, 8), y, hexc('#2a3a44'))
def fog(y, k):
    for x in range(W):
        for yy in range(y - 5, y + 6):
            if 0 <= yy < H:
                d = abs(yy - y) / 6
                th = (BAYER[yy % 4][x % 4] + 0.5) / 16
                if (1 - d) * k * (0.6 + 0.4 * math.sin(x * 0.13 + y)) > th:
                    C.px[yy][x] = mix(C.px[yy][x], hexc('#8a98a0'), 0.25)
fog(98, 0.9); fog(120, 0.7)
# dock planks in the foreground and a mooring post with rope
C.poly([(0, 150), (W - 1, 140), (W - 1, H - 1), (0, H - 1)], hexc('#2a1e18'))
for k in range(8):
    C.line(0, 152 + k * 4, W - 1, 142 + k * 5, hexc('#1a120e'))
C.rect(104, 118, 112, 150, hexc('#3a2a20')); C.rect(104, 118, 106, 150, hexc('#5a4030'))
C.ellipse(108, 118, 5, 2, hexc('#4a3626'))
for k in range(5):
    C.line(103, 124 + k * 3, 113, 126 + k * 3, hexc('#a08060'))
crate = ramp('#2a1c12', '#4a3220', '#6a4a30')
C.rect(4, 126, 26, 150, crate[1]); C.rect(4, 126, 26, 128, crate[2]); C.line(4, 126, 26, 150, crate[0]); C.line(26, 126, 4, 150, crate[0])

# ---------- the recruit (layer 1)
L1 = 1
skin = ramp('#4a2818', '#7a4a30', '#a87250', '#c89470', '#e8b890')
olive = ramp('#1e2410', '#363e1c', '#525e2c', '#6e7a3a', '#8e9a50')
helmet = ramp('#1a2010', '#2e3a1c', '#4a5a2c', '#6a7a40', '#9aaa66')
lamp = hexc('#ffd890')
Lk = (0.65, -0.5, 0.6)
cx = 54
# body in a slightly too-big uniform
shade_poly(C, [(12, H), (18, 134), (32, 116), (cx - 8, 108), (cx + 10, 108), (80, 116), (92, 132), (96, H)], olive, Lk, L1)
C.poly([(cx - 8, 108), (cx + 1, 116), (cx + 10, 108), (cx + 10, 104), (cx - 8, 104)], olive[3], L1)
C.line(cx + 1, 116, cx + 1, H, olive[0], L1)
for by in range(128, H, 9):
    C.set(cx + 3, by, hexc('#c8b070'), L1)
C.rect(cx - 22, 134, cx - 10, 142, olive[1], L1); C.line(cx - 22, 134, cx - 10, 134, olive[3], L1)   # pocket
C.rect(30, 130, 40, 132, hexc('#c83a3a'), L1)   # shoulder patch
# belt with pouches
C.rect(14, 164, 94, 168, hexc('#3a2a18'), L1)
C.rect(cx - 2, 164, cx + 4, 168, hexc('#c8a050'), L1)
# arm raising the lantern on the right
capsule(C, 84, 130, 96, 110, 7.5, 6.5, olive, Lk, L1)
capsule(C, 96, 110, 100, 92, 6, 5.5, olive, Lk, L1)
ball(C, 100, 88, 5, 5, skin, Lk, L1)
# lantern hanging from the hand
C.line(100, 84, 100, 76, hexc('#3a3030'), 2)
C.rect(94, 60, 106, 62, hexc('#4a3a2a'), 2); C.rect(95, 74, 105, 76, hexc('#4a3a2a'), 2)
C.rect(95, 62, 105, 74, hexc('#ffcf70'), 2)
C.rect(97, 64, 103, 72, hexc('#fff4c0'), 2)
C.line(95, 62, 95, 74, hexc('#4a3a2a'), 2); C.line(105, 62, 105, 74, hexc('#4a3a2a'), 2)
C.line(100, 56, 100, 60, hexc('#4a3a2a'), 2)
C.glow(100, 68, 44, hexc('#ffb050'), 0.75)
# neck
C.rect(cx - 6, 100, cx + 8, 106, skin[1], L1)
C.rect(cx + 2, 100, cx + 8, 105, skin[2], L1)
# young face
ball(C, cx + 1, 88, 15, 16, skin, (0.5, -0.4, 0.75), L1, band=0.0)
C.ellipse(cx - 13, 90, 2.5, 4, skin[2], L1)   # ear
# helmet, a bit too large, with a strap
ball(C, cx + 1, 74, 18, 12, helmet, Lk, L1, cond=lambda x, y, dx, dy: dy < 0.35)
C.line(cx - 17, 78, cx + 19, 78, helmet[0], L1)
C.line(cx - 16, 77, cx + 18, 77, helmet[3], L1)
C.line(cx - 12, 80, cx - 10, 100, hexc('#3a2a18'), L1)
C.line(cx + 14, 80, cx + 12, 100, hexc('#3a2a18'), L1)
C.rect(cx - 2, 68, cx + 3, 71, hexc('#c8a050'), L1)   # badge
# wide nervous eyes glancing at the fog
for ex in (cx - 5, cx + 7):
    C.rect(ex - 2, 87, ex + 2, 89, hexc('#f4ece4'), L1)
    C.rect(ex - 1, 87, ex, 88, hexc('#3a6a8a'), L1)
    C.set(ex - 1, 87, hexc('#0a0a14'), L1)
    C.set(ex, 87, hexc('#bfe0ff'), L1)
    C.line(ex - 2, 83, ex + 2, 82, hexc('#4a2e1a'), L1)
C.line(cx + 2, 91, cx + 3, 95, skin[1], L1)
C.ellipse(cx + 2, 100, 2, 1.4, hexc('#6a2a20'), L1)   # small open mouth
C.set(cx - 7, 94, hexc('#e08a7a'), L1); C.set(cx + 10, 94, hexc('#e08a7a'), L1)
C.set(cx + 14, 84, hexc('#bfe8ff'), L1); C.set(cx + 14, 85, hexc('#bfe8ff'), L1)   # a drop of sweat
finish(C, (1, 2), rim_dir=(1, -1), rim_col=lamp, rim_k=0.55)
fog(150, 0.6)
sparkles(C, 18, (70, 40, 127, 110), [hexc('#ffe0a0'), hexc('#fff4d0')], seed=3, cross=0.1)
vignette(C, 0.35)
save(C, sys.argv[2])
