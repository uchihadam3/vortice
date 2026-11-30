"""Barão do Lodo: a fat, smug frog baron lounging on a throne of roots in his bog palace."""
import sys, math, random
sys.path.insert(0, sys.argv[1])
from art import *
from sp_mur import *

C = Canvas()
rnd = random.Random(191)
C.vgrad(0, H - 1, ramp('#060c06', '#0c180c', '#142414', '#1c301a', '#142412', '#0a140a'))
# root arches of the palace
for k in range(5):
    x0 = -10 + k * 34
    for j in range(60):
        t = j / 59
        x = x0 + t * 34; y = 60 - math.sin(t * math.pi) * 40
        C.rect(x - 2, y - 1, x + 2, y + 2, hexc('#24180e'))
        C.set(x, y - 1, hexc('#4a3420'))
    C.rect(x0 - 2, 60, x0 + 3, 179, hexc('#1e140c')); C.line(x0, 60, x0, 179, hexc('#3a2818'))
# glowing mushrooms everywhere
for k in range(16):
    x = rnd.randint(0, W - 1); y = rnd.randint(70, 175)
    c = rnd.choice([hexc('#7aff9a'), hexc('#5ad8ff'), hexc('#d0ff5a')])
    C.line(x, y, x, y + 3, hexc('#c8c0a0'))
    C.ellipse(x, y, 2.6, 1.6, c, cond=lambda X, Y, dx, dy: dy < 0.2)
    C.glow(x, y, 7, c, 0.4)
# throne of twisted roots
throne = ramp('#140c06', '#24160c', '#3a2414', '#54361e', '#6e4a2a')
shade_poly(C, [(14, 179), (8, 80), (26, 50), (64, 40), (102, 50), (120, 80), (114, 179)], throne, (0.5, -0.6, 0.6), 0, bulge=0.6)
for k in range(10):
    a = math.pi + k / 9 * math.pi
    for r in range(30, 62):
        x = 64 + math.cos(a) * r * 0.9; y = 104 + math.sin(a) * r
        C.set(x, y, throne[0])
C.vgrad(150, H - 1, ramp('#1a2a14', '#12200e', '#0a1408'))

L1 = 1
skin = frog_skin('#2e6a3a')
cape = ramp('#1a0408', '#3a0a14', '#5a1a24', '#7a2a36', '#9a4450')
gold = ramp('#5a3a0a', '#9a6a14', '#d8a02a', '#ffd860', '#fff4c0')
cx = 62
Lk = (0.55, -0.55, 0.6)
# wine-red cape draped over the throne arms
shade_poly(C, [(10, 179), (16, 112), (34, 98), (90, 98), (110, 112), (116, 179)], cape, Lk, L1)
for k in range(6):
    C.line(22 + k * 16, 110, 16 + k * 19, 179, cape[1], L1)
C.line(16, 112, 34, 98, gold[3], L1); C.line(110, 112, 90, 98, gold[3], L1)
# enormous round belly in a gold-buttoned waistcoat
ball(C, cx, 136, 30, 30, skin, Lk, L1)
ball(C, cx + 2, 140, 22, 22, [skin[3], skin[4], mix(skin[4], (255, 255, 230), 0.4)], Lk, L1, band=0.0)
shade_poly(C, [(cx - 18, 108), (cx + 20, 108), (cx + 14, 150), (cx - 12, 150)], ramp('#2a1a3a', '#3a2a5a', '#54407a', '#74609a'), Lk, L1)
for by in (116, 126, 136, 146):
    ball(C, cx + 1, by, 1.6, 1.6, gold, Lk, L1)
# white ruffled jabot
for k in range(4):
    ball(C, cx, 106 + k * 4, 7 - k, 3, ramp('#a8a8a0', '#d8d8d0', '#f4f4ec', '#ffffff'), Lk, L1)
# arms: one resting on the belly with jewelled rings, one holding the staff
capsule(C, cx - 30, 116, cx - 16, 134, 6, 5, skin, Lk, L1)
ball(C, cx - 14, 136, 5, 4, skin, Lk, L1)
C.rect(cx - 16, 134, cx - 14, 135, gold[3], L1); C.set(cx - 15, 133, hexc('#ff4a6a'), L1)
capsule(C, cx + 30, 116, cx + 40, 132, 6, 5, skin, Lk, L1)
ball(C, cx + 41, 134, 5, 4, skin, Lk, L1)
C.line(cx + 42, 179, cx + 44, 62, gold[1], L1); C.line(cx + 43, 179, cx + 45, 62, gold[3], L1)
C.glow(cx + 45, 56, 18, hexc('#7aff6a'), 0.6)
ball(C, cx + 45, 56, 5, 5, ramp('#1a6a1a', '#3ac03a', '#9aff8a', '#f0fff0'), (0.3, -0.6, 0.7), L1, band=0.0)
for a in range(0, 360, 60):
    C.line(cx + 45 + math.cos(math.radians(a)) * 5, 56 + math.sin(math.radians(a)) * 5, cx + 45 + math.cos(math.radians(a)) * 8, 56 + math.sin(math.radians(a)) * 8, gold[3], L1)
# head: wide, double chin, smug half-closed eyes
ball(C, cx, 100, 15, 5, skin, Lk, L1)                    # double chin
frog_head(C, cx, 88, 1.25, skin, L1, iris=(255, 210, 60), L=Lk, mood='sly', look=-1, seed=12)
for ex in (-1, 1):                                        # heavy lids
    x = cx + ex * 9 * 1.25; y = 78
    ball(C, x, y - 2, 6.2 * 1.25, 3.4, skin, Lk, L1, cond=lambda X, Y, dx, dy: dy < 0.4)
# bicorne hat with gold trim and a plume
shade_poly(C, [(cx - 26, 72), (cx - 8, 56), (cx + 10, 54), (cx + 28, 70), (cx, 66)], ramp('#0e0a14', '#1c1428', '#2e2240', '#463658'), Lk, L1)
C.line(cx - 26, 72, cx, 66, gold[3], L1); C.line(cx, 66, cx + 28, 70, gold[3], L1)
ball(C, cx + 2, 62, 3, 3, gold, Lk, L1)
capsule(C, cx + 4, 58, cx + 20, 40, 3, 1, ramp('#3a6a2a', '#6ab04a', '#aaf08a', '#e8ffd8'), Lk, L1)
finish(C, (1,), rim_dir=(1, -1), rim_col=hexc('#c8ff9a'), rim_k=0.5, out_dark=(2, 6, 2), out_k=0.8)
sparkles(C, 18, (0, 40, 127, 160), [hexc('#c8ff9a'), hexc('#ffffff')], seed=3, cross=0.2)
vignette(C, 0.35)
save(C, sys.argv[2])
