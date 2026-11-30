"""Sapo Trapaceiro (v2): a mischievous frog mid-leap flicking a card, fireflies over a night meadow."""
import sys, math
sys.path.insert(0, sys.argv[1])
from sp2 import *

A = Art(seed=181)
C = hexc
L = (0.6, -1)
sk = frog('#6fd06a')
scarf = dict(base=C('#e0b020'), shadow=C('#a87a10'), light=C('#ffe060'), deep=C('#6a4a08'))
A.vgrad(['#040814', '#081226', '#0e1e32', '#142a34', '#0e2420', '#081a12'], 0, H)
sky_stars(A, 120, 200)
A.shade(A.ell(46, 48, 16, 16), C('#f0f0d0'), C('#8a8a6a'), C('#ffffff'), L=(0.5, -0.3), s=5, h=2, char=False)
A.shade(A.ell(214, 32, 8, 8), C('#8fe8e0'), C('#2a7a80'), C('#e0fff8'), L=(-0.5, -0.5), s=2.5, h=1, char=False)
for (y0, col, amp) in ((238, '#12301e', 10), (268, '#0e2618', 9), (304, '#081a10', 7)):
    yc = y0 + np.sin(A.X * 0.03 + y0) * amp
    A.paint((A.Y > yc).astype(np.float32), C(col))
for _ in range(240):
    x, y = A.rnd.uniform(0, W), A.rnd.uniform(280, H)
    A.paint(A.line_mask([(x, y), (x + A.rnd.uniform(-2, 2), y - A.rnd.uniform(8, 22))], 1.0, 0.3), C('#1a3a22'))
for _ in range(34):
    x, y = A.rnd.uniform(0, W), A.rnd.uniform(60, 350)
    A.glow(x, y, 10, C('#d0ff5a'), 0.5)
    A.paint(A.ell(x, y, 1.1, 1.1), C('#f4ffb0'))
# ---------------------------------------------------------------- the trickster, mid-leap
cx = 128
for (pts, w) in (([(cx - 14, 236), (cx - 60, 268), (cx - 90, 300), (cx - 112, 316)], 14), ([(cx - 4, 244), (cx - 30, 292), (cx - 44, 330)], 12)):
    A.shade(A.line_mask(smooth(pts, closed=False), w, w * 0.45), **sk, L=L, s=3, h=1.4)
for (fx, fy, a) in ((cx - 112, 316, 2.6), (cx - 44, 330, 2.0)):
    for k in range(3):
        ang = a + (k - 1) * 0.35
        A.shade(A.line_mask([(fx, fy), (fx + math.cos(ang) * 12, fy + math.sin(ang) * 12)], 3.2, 2.4), **sk, L=L, s=1, h=0.6)
        A.shade(A.ell(fx + math.cos(ang) * 12, fy + math.sin(ang) * 12, 2.6, 2.6), **sk, L=L, s=1, h=0.6)
body = A.ell(cx + 6, 222, 34, 30, rot=-0.4)
A.shade(body, **sk, L=L, s=6, h=2.5, ds=14)
belly = A.ell(cx + 12, 232, 22, 18, rot=-0.4)
A.shade(belly, mixc(sk['light'], C('#fff8d8'), 0.4), sk['light'], C('#fffff0'), L=L, s=2, h=1)
# scarf streaming behind
A.shade(A.ell(cx + 4, 200, 26, 8, rot=-0.2), **scarf, L=L, s=2, h=1)
sc = A.mask(stroke_pts(smooth([(cx - 18, 204), (cx - 50, 196), (cx - 80, 206), (cx - 110, 190), (cx - 126, 198)], closed=False, n=10), 13, 4))
A.shade(sc, **scarf, L=L, s=2.5, h=1.2)
# arm flung up with the card
A.shade(A.line_mask(smooth([(cx + 30, 206), (cx + 56, 176), (cx + 66, 140)], closed=False), 11, 8), **sk, L=L, s=2.5, h=1.2)
card = [(cx + 62, 92), (cx + 88, 98), (cx + 82, 130), (cx + 56, 124)]
A.glow(cx + 72, 112, 40, C('#ffe06a'), 0.45)
A.paint(A.mask(card), C('#1c1230'), char=True)
A.paint(A.mask([(cx + 64, 96), (cx + 85, 101), (cx + 80, 126), (cx + 59, 121)]), C('#3a2a6a'))
A.shade(A.ell(cx + 72, 111, 5, 6, rot=0.2), C('#ffd84a'), C('#c89a20'), C('#fff4b0'), L=L, s=1.2, h=0.6)
for i in range(4):
    A.paint(A.line_mask([card[i], card[(i + 1) % 4]], 1.6), C('#ffd84a'))
hand(A, cx + 66, 138, 0.25, sk, L, size=1.1, grip=True)
for k in range(12):
    t = k / 11
    A.paint(A.ell(cx + 72 - t * 50 + math.sin(t * 9) * 5, 112 + t * 36, 1.2, 1.2), C('#fff0a0'))
A.shade(A.line_mask(smooth([(cx - 22, 210), (cx - 46, 192), (cx - 56, 182)], closed=False), 10, 8), **sk, L=L, s=2.5, h=1.2)
hand(A, cx - 58, 178, -1.4, sk, L, size=0.95, grip=False)
# head tilted, cheeky grin and a wink
frog_head(A, cx + 10, 172, 1.55, sk, L, iris='#ff7a3a', look=2, mood='grin')
lid = A.ell(cx + 10 - 13 * 1.55, 172 - 12 * 1.55, 7.6 * 1.55, 7.6 * 1.55) * (A.Y > 0)
A.shade(lid, **sk, L=L, s=2, h=1)
A.paint(A.line_mask(smooth([(cx - 20, 154), (cx - 10, 158), (cx + 1, 154)], closed=False), 2.0), sk['deep'])
rimlight(A, 1.6, -2.2, '#e8ff9a', 0.55)
A.save(sys.argv[2], colors=110)
