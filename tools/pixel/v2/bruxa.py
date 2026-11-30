"""Bruxa do Brejo (v2): a hooded swamp-witch frog conjuring a bubbling poison orb in the misty bog."""
import sys, math
sys.path.insert(0, sys.argv[1])
from sp2 import *

A = Art(seed=161)
C = hexc
L = (1, -0.4)   # lit by the poison orb on the right
sk = frog('#4a9a52')
robe = dict(base=C('#3e1c52'), shadow=C('#24102e'), light=C('#6a3a86'), deep=C('#12061a'))
A.vgrad(['#06100a', '#0c1c12', '#14281a', '#1c3622', '#12261a', '#08140c'], 0, H)
A.shade(A.ell(196, 52, 22, 22), C('#d8f0c8'), C('#7a9a6a'), C('#f8fff0'), L=(-0.6, -0.3), s=6, h=2, char=False)
A.glow(196, 52, 54, C('#5a8a4a'), 0.3)
def tree(x, lean, top, col):
    pts = [(x + math.sin(t * 2.2) * lean, H - t * (H - top)) for t in np.linspace(0, 1, 12)]
    A.paint(A.line_mask(pts, 14, 5), col)
    for k in range(4):
        b = pts[4 + k * 2]
        d = -1 if k % 2 else 1
        A.paint(A.line_mask(smooth([b, (b[0] + d * 22, b[1] - 10), (b[0] + d * 40, b[1] - 6)], closed=False), 4, 1), col)
tree(20, 10, 30, C('#0a160e')); tree(238, -14, 40, C('#0a160e')); tree(70, -8, 150, C('#10201a'))
for _ in range(28):
    x, y0 = A.rnd.uniform(0, W), A.rnd.uniform(40, 140)
    A.paint(A.line_mask(smooth([(x, y0), (x + 1, y0 + 12), (x - 1, y0 + A.rnd.uniform(18, 34))], closed=False), 1.2, 0.4), C('#2a4a2a'))
A.vgrad(['#14261a', '#0e1e14', '#08140c'], 286, H)
for _ in range(10):
    x, y = A.rnd.uniform(0, W), A.rnd.uniform(296, 350)
    A.shade(A.ell(x, y, 10, 4), C('#2a6a2a'), C('#174a17'), C('#4a9a4a'), L=(0, -1), s=1.5, h=0.8, char=False)
def fog(y, k):
    m = np.clip(1 - np.abs(A.Y - y) / 16, 0, 1) * (0.6 + 0.4 * np.sin(A.X * 0.05 + y))
    A.img = A.img * (1 - m[..., None] * k) + C('#8ac08a') * (m[..., None] * k)
fog(270, 0.35)
# ---------------------------------------------------------------- the witch
cx = 108
robe_m = A.mask(smooth([(28, H + 6), (36, 286), (58, 240), (108, 222), (156, 240), (178, 286), (184, H + 6)], n=8))
A.shade(robe_m, **robe, L=L, s=10, h=3, ds=22)
for k in range(5):
    A.paint(A.line_mask(smooth([(60 + k * 26, 250), (52 + k * 30, 300), (48 + k * 34, H)], closed=False), 1.2), robe['shadow'])
for k in range(9):   # necklace of tiny bones
    x = cx - 24 + k * 6; y = 236 + abs(k - 4) * 1.2
    A.shade(A.ell(x, y, 2.6, 3.2), C('#e8e0c8'), C('#a89a80'), C('#ffffff'), L=L, s=1, h=0.5)
# staff with a violet crystal
A.paint(A.line_mask(smooth([(40, H), (46, 260), (40, 200), (46, 140)], closed=False), 4.4, 3.4), C('#4a3420'))
A.glow(46, 132, 22, C('#c06aff'), 0.5)
A.shade(A.ell(46, 132, 8, 8), C('#9a3ac0'), C('#5a1a6a'), C('#f0b0ff'), L=L, s=2, h=1)
A.shade(A.line_mask(smooth([(56, 252), (44, 276), (46, 284)], closed=False), 14, 11), **robe, L=L, s=3, h=1.5)
fist(A, 46, 282, sk, L, size=1.1, ang=-1.57, thumb_side=1)
# arm raised to the right, long fingers spread under the orb
A.shade(A.line_mask(smooth([(160, 252), (186, 226), (194, 206)], closed=False), 16, 12), **robe, L=L, s=4, h=2)
hand(A, 196, 200, -0.3, sk, L, size=1.35, grip=False)
A.glow(200, 152, 70, C('#7aff3a'), 0.8)
orb = A.ell(200, 152, 22, 22)
A.shade(orb, C('#5ad02a'), C('#2a7a12'), C('#d8ffa0'), L=(-0.6, -1), s=5, h=2.5, char=False)
for (bx, by, br) in ((192, 144, 4.5), (208, 158, 3.2), (198, 166, 2.4), (186, 160, 2.8)):
    A.paint(A.mask(ellipse_pts(bx, by, br, br)) - A.mask(ellipse_pts(bx, by, br - 1.2, br - 1.2)), C('#2a8a1a'))
for _ in range(14):
    a, r = A.rnd.uniform(0, math.tau), A.rnd.uniform(28, 48)
    x, y = 200 + math.cos(a) * r, 140 + math.sin(a) * r * 0.8
    rr = A.rnd.uniform(1.6, 3.6)
    A.paint(A.mask(ellipse_pts(x, y, rr, rr)) - A.mask(ellipse_pts(x, y, rr - 0.9, rr - 0.9)), C('#b8ff7a'))
# head deep in the hood
hood = A.mask(smooth([(cx - 50, 236), (cx - 46, 184), (cx - 28, 148), (cx + 4, 106), (cx + 22, 140), (cx + 46, 180), (cx + 52, 236), (cx, 244)], n=10))
A.shade(hood, **robe, L=L, s=6, h=2.5, ds=14)
A.paint(A.ell(cx + 2, 200, 36, 30), robe['deep'])
frog_head(A, cx + 4, 204, 1.4, sk, L, iris='#c8ff3a', look=3, mood='sly', lids=0.35)
A.paint(A.mask(smooth([(cx - 40, 178), (cx + 4, 166), (cx + 44, 178), (cx + 4, 172)], n=6)), robe['base'])
rimlight(A, 2.4, 0, '#9aff5a', 0.6)
A.dots(36, (130, 80, 256, 230), ['#c8ff8a', '#7aff3a'], r=(0.5, 1.1), cross=0.2)
A.save(sys.argv[2], colors=110)
