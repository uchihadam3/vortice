"""Sapo Trapaceiro: a mischievous frog mid-leap with a card between his fingers, among fireflies at night."""
import sys, math, random
sys.path.insert(0, sys.argv[1])
from art import *
from sp_mur import *

C = Canvas()
rnd = random.Random(181)
C.vgrad(0, H - 1, ramp('#040814', '#081226', '#0e1e32', '#142a34', '#0e2420', '#081a12'))
C.stars(80, 70, seed=31)
C.moon(24, 24, 8, hexc('#f0f0d0'), hexc('#8a8a6a'), hexc('#ffffff'), phase=(0.5, -0.3), craters=2, seed=6)
C.moon(108, 16, 4, hexc('#8fe8e0'), hexc('#2a7a80'), hexc('#e0fff8'), phase=(-0.5, -0.5), craters=1, seed=9)
# rolling meadow hills and tall grass
for (y0, col, amp) in ((118, '#12301e', 6), (134, '#0e2618', 5), (152, '#081a10', 4)):
    for x in range(W):
        yy = y0 + math.sin(x * 0.06 + y0) * amp
        C.line(x, yy, x, H - 1, hexc(col))
for k in range(160):
    x = rnd.randint(0, W - 1); y = rnd.randint(140, H - 1)
    C.line(x, y, x + rnd.choice((-1, 0, 1)), y - rnd.randint(4, 12), hexc('#1a3a22'))
# fireflies
for k in range(28):
    x = rnd.randint(0, W - 1); y = rnd.randint(30, 175)
    C.glow(x, y, 6, hexc('#d0ff5a'), 0.55)
    C.set(x, y, hexc('#f4ffb0'))

L1 = 1
skin = frog_skin('#6fd06a')
scarf = ramp('#6a4a08', '#a87a10', '#e0b020', '#ffd84a', '#fff0a0')
cx = 62
Lk = (0.4, -0.7, 0.6)
# leap: body stretched diagonally, legs trailing behind and down-left
capsule(C, cx - 8, 116, cx - 30, 134, 7, 5.5, skin, Lk, L1)      # thigh
capsule(C, cx - 30, 134, cx - 44, 150, 5, 3.5, skin, Lk, L1)     # shin
capsule(C, cx - 44, 150, cx - 54, 160, 3.5, 2, skin, Lk, L1)     # foot
capsule(C, cx - 2, 122, cx - 16, 146, 6, 5, skin, Lk, L1)
capsule(C, cx - 16, 146, cx - 22, 166, 4.5, 3, skin, Lk, L1)
for k in range(3):                                                 # webbed toes
    C.line(cx - 54, 160, cx - 60 + k * 2, 164 + k, skin[1], L1)
    C.line(cx - 22, 166, cx - 26 + k * 3, 172, skin[1], L1)
ball(C, cx + 4, 108, 16, 14, skin, Lk, L1)                        # round body
ball(C, cx + 6, 113, 11, 8, [skin[3], skin[4], mix(skin[4], (255, 255, 230), 0.4)], Lk, L1, band=0.0)
# arm flung up holding a card with a flourish
capsule(C, cx + 16, 102, cx + 30, 86, 4, 3.5, skin, Lk, L1)
capsule(C, cx + 30, 86, cx + 36, 70, 3.5, 3, skin, Lk, L1)
ball(C, cx + 37, 67, 3.5, 3.5, skin, Lk, L1)
card = [(cx + 36, 48), (cx + 48, 52), (cx + 44, 68), (cx + 32, 64)]
C.poly(card, hexc('#1c1230'), 2)
C.poly([(cx + 37, 50), (cx + 46, 53), (cx + 43, 66), (cx + 34, 63)], hexc('#3a2a6a'), 2)
C.ellipse(cx + 40, 58, 2.5, 3, hexc('#ffd84a'), 2)
for a in (0, 1, 2, 3):
    C.line(card[a][0], card[a][1], card[(a + 1) % 4][0], card[(a + 1) % 4][1], hexc('#ffd84a'), 2)
C.glow(cx + 40, 58, 16, hexc('#ffe06a'), 0.4)
for k in range(10):   # trail of sparkles from the trick
    t = k / 9
    C.set(cx + 40 - t * 26 + math.sin(t * 9) * 3, 58 + t * 20, hexc('#fff0a0'))
# other arm out for balance
capsule(C, cx - 8, 104, cx - 24, 96, 4, 3.5, skin, Lk, L1)
ball(C, cx - 26, 95, 3, 3, skin, Lk, L1)
# scarf streaming behind
prev = None
for j in range(24):
    t = j / 23
    x = cx - 2 - t * 46; y = 96 + math.sin(t * 8) * 4 - t * 8
    r = 3.2 - t * 1.6
    if prev:
        capsule(C, prev[0], prev[1], x, y, prev[2], r, scarf, Lk, L1)
    prev = (x, y, r)
ball(C, cx + 2, 96, 12, 4, scarf, Lk, L1)
# head tilted, cheeky grin and a wink
frog_head(C, cx + 6, 84, 0.95, skin, L1, iris=(255, 120, 60), L=Lk, mood='grin', look=1, seed=8)
C.rect(cx - 6, 75, cx + 1, 77, skin[2], L1)       # winking eye: closed lid
C.line(cx - 6, 76, cx + 1, 76, skin[0], L1)
finish(C, (1, 2), rim_dir=(1, -1), rim_col=hexc('#e8ff9a'), rim_k=0.55, out_dark=(2, 8, 4), out_k=0.8)
vignette(C, 0.35)
save(C, sys.argv[2])
