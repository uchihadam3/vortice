"""Bruxa do Brejo: a hooded swamp witch frog conjuring a bubbling orb of poison in the misty bog."""
import sys, math, random
sys.path.insert(0, sys.argv[1])
from art import *
from sp_mur import *

C = Canvas()
rnd = random.Random(161)
C.vgrad(0, H - 1, ramp('#06100a', '#0c1c12', '#14281a', '#1c3622', '#12261a', '#08140c'))
C.moon(96, 24, 10, hexc('#d8f0c8'), hexc('#6a8a5a'), hexc('#f8fff0'), phase=(-0.5, -0.3), craters=3, seed=4)
C.glow(96, 24, 26, hexc('#5a8a4a'), 0.35)
# twisted trees
def tree(x, lean, h, col):
    pts = []
    for k in range(h):
        pts.append((x + math.sin(k * 0.08) * lean, 179 - k))
    for (px_, py_) in pts:
        C.rect(px_ - 3 + (py_ < 179 - h * 0.7) * 1, py_, px_ + 3 - (py_ < 179 - h * 0.7) * 1, py_, col)
    for b in range(4):
        by = 179 - int(h * (0.45 + b * 0.13))
        bx = x + math.sin((179 - by) * 0.08) * lean
        dirx = -1 if b % 2 else 1
        for k in range(18):
            C.rect(bx + dirx * k, by - k * 0.6 - math.sin(k * 0.3) * 3, bx + dirx * k + 1, by - k * 0.6 - math.sin(k * 0.3) * 3 + 1, col)
tree(10, 6, 150, hexc('#0a160e')); tree(118, -8, 140, hexc('#0a160e')); tree(34, -4, 90, hexc('#10201a'))
# hanging moss
for k in range(20):
    x = rnd.randint(0, W - 1); y0 = rnd.randint(20, 70)
    C.line(x, y0, x, y0 + rnd.randint(4, 16), hexc('#2a4a2a'))
# bog water with lily pads
C.vgrad(140, H - 1, ramp('#14261a', '#0e1e14', '#08140c'))
for k in range(8):
    x = rnd.randint(0, W); y = rnd.randint(146, 176)
    C.ellipse(x, y, 5, 2, hexc('#2a6a2a'), cond=lambda X, Y, dx, dy: not (dx > 0.2 and abs(dy) < 0.3))
swamp_fog(C, 136, 0.9, hexc('#8ac08a')); swamp_fog(C, 160, 0.7, hexc('#8ac08a'))

L1 = 1
skin = frog_skin('#4a9a52')
robe = ramp('#12061a', '#24102e', '#3a1a4a', '#54286a', '#74408a')
cx = 54
Lk = (0.7, -0.3, 0.6)
# robe with ragged hem
pts = [(14, 179), (18, 138), (30, 118), (cx - 8, 110), (cx + 12, 110), (78, 118), (88, 138), (92, 179)]
shade_poly(C, pts, robe, Lk, L1)
for x in range(14, 92, 5):
    C.poly([(x, 172), (x + 2, 179), (x + 4, 172)], robe[0], L1)
for k in range(4):
    C.line(cx - 16 + k * 10, 124, cx - 22 + k * 13, 176, robe[1], L1)
# necklace of tiny skulls/bones
for k in range(7):
    x = cx - 12 + k * 4
    C.ellipse(x, 118 + abs(k - 3) * -0.6 + 3, 1.6, 1.6, hexc('#e8e0c8'), L1)
    C.set(x, 121, hexc('#2a2a2a'), L1)
# left arm raised, conjuring
capsule(C, 82, 124, 96, 106, 6, 5, robe, Lk, L1)
ball(C, 98, 102, 4.5, 4, skin, Lk, L1)
for k in range(3):   # long fingers
    capsule(C, 98, 100, 96 + k * 3, 92 - k, 1.2, 0.9, skin, Lk, L1)
# the poison orb above her hand
C.glow(100, 78, 30, hexc('#7aff3a'), 0.75)
ball(C, 100, 78, 11, 11, ramp('#1a5a0a', '#3aa01a', '#7af03a', '#c8ff8a', '#f4ffe0'), (0.3, -0.6, 0.6), 0, band=0.0)
for (bx, by, br) in ((96, 74, 2.2), (104, 80, 1.6), (100, 84, 1.2), (93, 81, 1.4)):
    C.ellipse(bx, by, br, br, hexc('#2a7a1a'), cond=lambda x, y, dx, dy: dx * dx + dy * dy > 0.4)
for k in range(10):   # bubbles drifting off
    a = rnd.uniform(0, math.tau); r = rnd.uniform(14, 26)
    x = 100 + math.cos(a) * r; y = 74 + math.sin(a) * r * 0.8 - 6
    C.ellipse(x, y, 1.6, 1.6, hexc('#b8ff7a'), cond=lambda X, Y, dx, dy: dx * dx + dy * dy > 0.3)
# right hand holding a gnarled staff
capsule(C, 26, 124, 22, 150, 5.5, 5, robe, Lk, L1)
C.line(18, 179, 22, 76, hexc('#3a2a18'), L1); C.line(19, 179, 23, 76, hexc('#5a4228'), L1)
ball(C, 22, 148, 4, 4, skin, Lk, L1)
ball(C, 23, 72, 4, 4, ramp('#5a1a6a', '#9a3ac0', '#e08aff'), Lk, L1)
C.glow(23, 72, 10, hexc('#c06aff'), 0.4)
# head deep in the hood
ball(C, cx + 2, 88, 22, 22, robe, Lk, L1, cond=lambda x, y, dx, dy: dy < 0.75)
frog_head(C, cx + 3, 96, 1.0, skin, L1, iris=(200, 255, 60), L=Lk, mood='sly', look=2, seed=3)
ball(C, cx + 2, 72, 20, 10, robe, Lk, L1, cond=lambda x, y, dx, dy: dy < 0.2)    # hood brim shadows the brow
C.poly([(cx - 6, 64), (cx + 2, 44), (cx + 12, 62)], robe[2], L1)                 # pointed hood tip
finish(C, (1,), rim_dir=(1, 0), rim_col=hexc('#9aff5a'), rim_k=0.6, out_dark=(2, 6, 2), out_k=0.8)
sparkles(C, 26, (60, 40, 127, 120), [hexc('#c8ff8a'), hexc('#7aff3a')], seed=7, cross=0.2)
vignette(C, 0.35)
save(C, sys.argv[2])
