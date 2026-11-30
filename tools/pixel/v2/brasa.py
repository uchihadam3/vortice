"""Brasa Apagada (v2): a tiny, almost-extinguished ember in a hood, cradling a dim lantern among grey ash dunes."""
import sys, math
sys.path.insert(0, sys.argv[1])
from sp2 import *

A = Art(seed=221)
C = hexc
L = (0, 1)   # the only light is the lantern in its lap
cloak = dict(base=C('#3a3236'), shadow=C('#221e22'), light=C('#5a5054'), deep=C('#141214'))
A.vgrad(['#1a1818', '#262222', '#363030', '#4a4242', '#3a3434', '#2a2626'], 0, H)
A.paint(A.ell(180, 80, 28, 28), C('#8a7a70'))
A.glow(180, 80, 70, C('#6a5a50'), 0.3)
for (y0, col, amp, ph) in ((220, '#4a4444', 16, 0), (256, '#3c3636', 14, 2), (296, '#2e2a2a', 10, 4)):
    yc = y0 + np.sin(A.X * 0.022 + ph) * amp
    A.paint((A.Y > yc).astype(np.float32), C(col))
    A.paint(((A.Y > yc) & (A.Y < yc + 1.5)).astype(np.float32), mixc(C(col), C('#8a8080'), 0.4))
for x0 in (28, 224):
    A.paint(A.line_mask(smooth([(x0, 240), (x0 + 4, 180), (x0 + 2, 140)], closed=False), 4, 2), C('#141010'))
    A.paint(A.line_mask(smooth([(x0 + 3, 180), (x0 + 22, 158)], closed=False), 2.4, 1), C('#141010'))
    A.paint(A.line_mask(smooth([(x0 + 2, 200), (x0 - 16, 176)], closed=False), 2.4, 1), C('#141010'))
for _ in range(150):
    A.paint(A.ell(A.rnd.uniform(0, W), A.rnd.uniform(0, H), 0.9, 0.9), C(A.rnd.choice(['#9a9090', '#6a6060', '#c8c0b8'])))
cx = 128
body = A.mask(smooth([(cx - 46, 318), (cx - 38, 258), (cx - 18, 228), (cx + 18, 226), (cx + 40, 254), (cx + 48, 318)], n=8))
A.shade(body, **cloak, L=L, s=6, h=2.5)
for x in np.arange(cx - 46, cx + 48, 8):
    A.paint(A.mask([(x, 312), (x + 4, 326), (x + 8, 312)]), cloak['deep'])
hood = A.mask(smooth([(cx - 34, 240), (cx - 32, 198), (cx - 10, 176), (cx + 30, 160), (cx + 18, 186), (cx + 34, 204), (cx + 34, 240)], n=8))
A.shade(hood, **cloak, L=(0.3, -1), s=5, h=2)
face = A.ell(cx + 2, 220, 20, 18)
A.shade(face, **ROCK, L=L, s=4, h=1.5)
for _ in range(7):
    x, y = cx - 10 + A.rnd.uniform(0, 24), 210 + A.rnd.uniform(0, 18)
    A.paint(A.line_mask([(x, y), (x + 2.4, y + 2)], 1.0), C('#8a2a10'))
for ex in (cx - 6, cx + 10):
    A.paint(A.line_mask([(ex - 3.5, 218), (ex + 3.5, 218)], 2.2), C('#c8501a'))
    A.paint(A.ell(ex, 219.5, 1.2, 0.8), C('#ff8a3a'))
for sx in (-1, 1):
    A.shade(A.line_mask(smooth([(cx + sx * 24, 258), (cx + sx * 14, 280), (cx + sx * 8, 286)], closed=False), 7, 6), **ROCK, L=L, s=2, h=1)
A.glow(cx + 1, 286, 50, C('#ff6a20'), 0.6)
A.shade(A.mask([(cx - 12, 270), (cx + 14, 270), (cx + 14, 302), (cx - 12, 302)]), C('#4a3a3a'), C('#2a2020'), C('#6a5a5a'), L=(0, -1), s=1.5, h=0.8, char=False)
A.paint(A.mask([(cx - 8, 274), (cx + 10, 274), (cx + 10, 298), (cx - 8, 298)]), C('#5a2a14'))
A.paint(A.ell(cx + 1, 288, 5, 7), C('#ff6a20'))
A.paint(A.ell(cx + 1, 286, 2, 3), C('#ffd080'))
for sx in (-1, 1):
    fist(A, cx + sx * 8, 288, ROCK, L, size=0.85, ang=sx * 1.6, thumb_side=-sx)
A.paint(A.ell(cx + 8, 240, 1.4, 1.4), C('#ffb060')); A.glow(cx + 8, 240, 8, C('#ff6a20'), 0.5)
A.paint(A.ell(cx + 16, 198, 1, 1), C('#ff8a40'))
rimlight(A, 0, 2.0, '#ff7a30', 0.4)
A.save(sys.argv[2], colors=96)
