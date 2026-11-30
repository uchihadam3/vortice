"""Brasa Apagada: a tiny, almost-extinguished ember in a hood, cradling a dim lantern among grey ash dunes."""
import sys, math, random
sys.path.insert(0, sys.argv[1])
from art import *
from sp_pyr import *

C = Canvas()
rnd = random.Random(221)
C.vgrad(0, H - 1, ramp('#1a1818', '#262222', '#363030', '#4a4242', '#3a3434', '#2a2626'))
# a pale sun behind thick ash haze
C.ellipse(90, 40, 14, 14, hexc('#8a7a70'))
C.glow(90, 40, 34, hexc('#6a5a50'), 0.35)
# ash dunes
for (y0, col, amp, ph) in ((110, '#4a4444', 10, 0), (128, '#3c3636', 8, 2), (148, '#2e2a2a', 6, 4)):
    for x in range(W):
        yy = y0 + math.sin(x * 0.045 + ph) * amp
        C.line(x, yy, x, H - 1, hexc(col))
        C.set(x, yy, mix(hexc(col), hexc('#8a8080'), 0.4))
# dead trees, charred
for x0 in (14, 112):
    C.line(x0, 120, x0 + 2, 70, hexc('#141010'))
    C.line(x0 + 1, 90, x0 + 10, 78, hexc('#141010')); C.line(x0 + 1, 100, x0 - 8, 88, hexc('#141010'))
# falling ash flakes
for k in range(90):
    C.set(rnd.randint(0, W - 1), rnd.randint(0, H - 1), rnd.choice([hexc('#9a9090'), hexc('#6a6060'), hexc('#c8c0b8')]))

L1 = 1
cloak = ramp('#141214', '#221e22', '#322c30', '#463e42', '#5c5256')
cx = 62
Lk = (0.3, -0.5, 0.7)
# small hunched body under a ragged cloak, sitting on the ash
shade_poly(C, [(cx - 22, 158), (cx - 18, 128), (cx - 8, 112), (cx + 10, 110), (cx + 20, 126), (cx + 24, 158)], cloak, Lk, L1)
for x in range(cx - 22, cx + 24, 4):
    C.poly([(x, 155), (x + 2, 162), (x + 4, 155)], cloak[0], L1)
# the hood, drooping
ball(C, cx, 106, 16, 15, cloak, Lk, L1, cond=lambda x, y, dx, dy: dy < 0.7)
C.poly([(cx - 4, 92), (cx + 18, 84), (cx + 8, 98)], cloak[2], L1)
# inside the hood: a dim ember face, cracks barely glowing
ball(C, cx + 1, 110, 10, 9, ROCK[:4], Lk, L1)
for k in range(5):
    x = cx - 5 + rnd.randint(0, 12); y = 106 + rnd.randint(0, 9)
    C.set(x, y, hexc('#8a2a10'), L1); C.set(x + 1, y + 1, hexc('#6a1a08'), L1)
for ex in (cx - 3, cx + 5):   # tired eyes, barely lit
    C.rect(ex - 1, 109, ex + 1, 109, hexc('#c8501a'), L1)
    C.set(ex, 110, hexc('#ff8a3a'), L1)
# tiny hands of cooled rock holding the lantern in its lap
capsule(C, cx - 12, 130, cx - 4, 140, 3.5, 3, ROCK, Lk, L1)
capsule(C, cx + 14, 130, cx + 6, 140, 3.5, 3, ROCK, Lk, L1)
C.rect(cx - 5, 134, cx + 7, 150, hexc('#3a3030'), 2)
C.rect(cx - 3, 136, cx + 5, 148, hexc('#5a2a14'), 2)
C.ellipse(cx + 1, 143, 2.5, 3.5, hexc('#ff6a20'), 2)
C.set(cx + 1, 142, hexc('#ffd080'), 2)
C.rect(cx - 6, 132, cx + 8, 134, hexc('#2a2424'), 2)
C.glow(cx + 1, 142, 24, hexc('#ff6a20'), 0.6)
# one last spark floating up
C.set(cx + 4, 120, hexc('#ffb060')); C.glow(cx + 4, 120, 4, hexc('#ff6a20'), 0.5)
C.set(cx + 8, 100, hexc('#ff8a40'))
finish(C, (1, 2), rim_dir=(0, 1), rim_col=hexc('#ff7a30'), rim_k=0.35, out_dark=(6, 4, 4), out_k=0.7)
vignette(C, 0.4)
save(C, sys.argv[2])
