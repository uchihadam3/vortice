"""Gulo, o Mercador (v2): a grinning top-hatted merchant frog showing off a gem at his trinket stall."""
import sys, math
sys.path.insert(0, sys.argv[1])
from sp2 import *

A = Art(seed=171)
C = hexc
L = (1, -0.7)
sk = frog('#3f8f4a')
coat = dict(base=C('#7a4422'), shadow=C('#4a2410'), light=C('#a86a3e'), deep=C('#240e04'))
vest = dict(base=C('#5a7a2a'), shadow=C('#38501a'), light=C('#86a64a'), deep=C('#1a2a0a'))
hat = dict(base=C('#2a2428'), shadow=C('#141014'), light=C('#4a4048'), deep=C('#060406'))
gold = dict(base=C('#e0a838'), shadow=C('#a8701c'), light=C('#ffe080'), deep=C('#5a3a08'))
A.vgrad(['#1a0e08', '#2e1a0e', '#4a2a14', '#5a3418', '#3a2010', '#1e1008'], 0, H)
for sy in (78, 136, 194):
    A.shade(A.mask([(0, sy), (W, sy), (W, sy + 5), (0, sy + 5)]), C('#7a4a24'), C('#4a2a10'), C('#b07a44'), L=(0, -1), s=1.5, h=0.8, char=False)
    for k in range(11):
        x = 6 + k * 23 + A.rnd.uniform(-3, 3)
        col = C(A.rnd.choice(['#5ad8ff', '#ff6a8a', '#ffd060', '#9aff6a', '#c06aff']))
        kind = A.rnd.randint(0, 3)
        if kind == 0:
            A.shade(A.mask(smooth([(x, sy), (x, sy - 12), (x + 2, sy - 15), (x + 2, sy - 20), (x + 6, sy - 20), (x + 6, sy - 15), (x + 8, sy - 12), (x + 8, sy)], n=2)), col, col * 0.55, np.minimum(col * 1.4, 1), L=L, s=1.5, h=0.8, char=False)
        elif kind == 1:
            A.shade(A.ell(x + 4, sy - 7, 6, 6), col, col * 0.55, np.minimum(col * 1.4, 1), L=L, s=1.5, h=0.8, char=False)
            A.glow(x + 4, sy - 7, 10, col, 0.25)
        elif kind == 2:
            A.shade(A.mask([(x, sy), (x + 8, sy), (x + 7, sy - 16), (x + 1, sy - 16)]), C('#a88a5a'), C('#6a5434'), C('#d0b080'), L=L, s=1.2, h=0.6, char=False)
            A.paint(A.ell(x + 3, sy - 11, 0.9, 0.9), col); A.paint(A.ell(x + 6, sy - 11, 0.9, 0.9), col)
        else:
            A.shade(A.line_mask([(x - 2, sy - 4), (x + 12, sy - 4)], 7), C('#e8d8b0'), C('#a8986e'), C('#fff8e0'), L=L, s=1.2, h=0.6, char=False)
for x in (32, 128, 224):
    A.paint(A.line_mask([(x, 0), (x, 26)], 1.2), C('#3a2010'))
    A.shade(A.ell(x, 34, 7, 9), C('#ffb050'), C('#c86a20'), C('#fff0c0'), L=(0, -1), s=2, h=1, char=False)
    A.glow(x, 34, 46, C('#ffa040'), 0.45)
A.shade(A.mask([(0, 300), (W, 300), (W, H), (0, H)]), C('#5a3418'), C('#3a2010'), C('#8a5a30'), L=(0, -1), s=3, h=1.5, char=False)
for _ in range(10):
    x, y = A.rnd.uniform(8, 90), A.rnd.uniform(310, 350)
    A.shade(A.ell(x, y, 5, 2.4), **gold, L=L, s=1, h=0.6, char=False)
# ---------------------------------------------------------------- Gulo
cx = 116
body = A.mask(smooth([(12, 302), (22, 254), (56, 224), (116, 210), (176, 224), (210, 254), (220, 302)], n=10))
A.shade(body, **coat, L=L, s=10, h=3, ds=22)
vm = A.mask(smooth([(cx - 26, 214), (cx + 26, 214), (cx + 32, 302), (cx - 30, 302)], n=4))
A.shade(vm, **vest, L=L, s=4, h=2)
for by in (230, 250, 270, 290):
    A.shade(A.ell(cx + 1, by, 2.6, 2.6), **gold, L=L, s=1, h=0.6)
A.paint(A.line_mask(smooth([(cx - 12, 244), (cx + 12, 258), (cx + 26, 250)], closed=False), 1.4), gold['base'])
A.shade(A.ell(cx + 28, 250, 5, 5), **gold, L=L, s=1.5, h=0.8)
# arm thrusting a gem towards us
A.shade(A.line_mask(smooth([(184, 238), (206, 210), (212, 186)], closed=False), 18, 14), **coat, L=L, s=4, h=2)
hand(A, 212, 180, -0.2, sk, L, size=1.35, grip=False)
A.glow(212, 146, 56, C('#ff5aa0'), 0.6)
gem = [(200, 146), (212, 128), (224, 146), (212, 166)]
facet(A, gem, C('#e0207a'), alpha=1, char=True, edge=C('#7a0a40'))
facet(A, [(200, 146), (212, 128), (212, 150)], C('#ff8ac8'), alpha=1)
facet(A, [(212, 128), (224, 146), (212, 150)], C('#ffd0ec'), alpha=1)
for a in range(0, 360, 45):
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    A.paint(A.line_mask([(212 + ca * 22, 147 + sa * 22), (212 + ca * 30, 147 + sa * 30)], 1.4, 0.3), C('#ffd0ec'))
# other hand rubbing a coin
A.shade(A.line_mask(smooth([(48, 240), (40, 272), (54, 290)], closed=False), 18, 14), **coat, L=L, s=4, h=2)
fist(A, 58, 290, sk, L, size=1.2, ang=0.3, thumb_side=1)
A.shade(A.ell(70, 284, 6, 6), **gold, L=L, s=1.5, h=0.8)
# head: big grin, monocle
frog_head(A, cx + 4, 184, 1.85, sk, L, iris='#ffbe28', look=3, mood='grin')
mono = A.mask(ellipse_pts(cx + 30, 164, 12, 12)) - A.mask(ellipse_pts(cx + 30, 164, 10, 10))
A.paint(mono, gold['base'])
A.paint(A.mask(ellipse_pts(cx + 30, 164, 10, 10)), C('#ffffff'), alpha=0.18)
A.paint(A.line_mask(smooth([(cx + 41, 168), (cx + 46, 186), (cx + 40, 206)], closed=False), 1.0), gold['base'])
# tall top hat with a band and a feather
hm = A.mask(smooth([(cx - 22, 152), (cx - 18, 80), (cx + 28, 76), (cx + 32, 152)], n=4))
A.shade(hm, **hat, L=L, s=5, h=2)
A.shade(A.mask([(cx - 22, 132), (cx + 32, 132), (cx + 32, 144), (cx - 22, 144)]), C('#9a1a20'), C('#5a0a10'), C('#d84a4a'), L=L, s=1.5, h=0.8)
A.shade(A.ell(cx + 4, 154, 44, 7), **hat, L=L, s=2, h=1)
A.shade(A.line_mask(smooth([(cx + 28, 138), (cx + 40, 108), (cx + 54, 82)], closed=False), 6, 1.4), C('#3ad0c0'), C('#1a8a8a'), C('#9affe8'), L=L, s=1.5, h=0.8)
rimlight(A, 2.4, -1.6, '#ffd890', 0.55)
A.dots(30, (150, 80, 256, 220), ['#ffd0ec', '#ffffff', '#ffd860'], r=(0.5, 1.1), cross=0.35)
A.save(sys.argv[2], colors=110)
