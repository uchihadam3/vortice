"""Escavadora (v2): a goggled digger smashing through a tunnel wall into a glowing crystal cavern."""
import sys, math
sys.path.insert(0, sys.argv[1])
from sp2 import *

A = Art(seed=141)
C = hexc
L = (1, -0.6)
ch = chitin(0.2)
over = dict(base=C('#3e5e46'), shadow=C('#24382a'), light=C('#5e866a'), deep=C('#122016'))
rock = dict(base=C('#3a2a1c'), shadow=C('#241810'), light=C('#5a4430'), deep=C('#140c06'))
A.vgrad(['#1a100a', '#22160e', '#2a1c12', '#1a100a'], 0, H)
for _ in range(110):
    x, y, w, h = A.rnd.uniform(-10, 256), A.rnd.uniform(-10, H), A.rnd.uniform(14, 30), A.rnd.uniform(10, 22)
    A.shade(A.mask(smooth([(x, y), (x + w, y + 2), (x + w - 2, y + h), (x + 2, y + h - 2)], n=3)), **rock, L=(0.5, -1), s=2.5, h=1.2, char=False)
# the breach
hole = smooth([(168, 52), (220, 40), (252, 80), (250, 180), (208, 206), (164, 186), (152, 120)], n=8)
hm = A.mask(hole)
A.rgrad(206, 116, 90, C('#fff4d0'), C('#e08a3a'), hm)
for (x, y) in ((224, 168), (236, 140), (192, 180), (230, 100)):
    facet(A, [(x - 5, y + 10), (x, y - 12), (x + 5, y + 10)], C('#9af0ff'), alpha=0.9, char=False, edge=C('#ffffff'), ew=0.6)
for i in range(len(hole)):
    p = hole[i]
    A.shade(A.ell(p[0] + A.rnd.uniform(-3, 3), p[1] + A.rnd.uniform(-3, 3), A.rnd.uniform(4, 7), A.rnd.uniform(3, 6)), **rock, L=(0.5, -1), s=1.5, h=0.8, char=False)
for k in range(9):
    a = math.radians(170 + k * 6)
    beam = A.mask([(204, 116), (204 + math.cos(a) * 260, 116 - math.sin(a) * 60 + 120), (204 + math.cos(a + 0.05) * 260, 116 - math.sin(a + 0.05) * 60 + 126)])
    A.paint(beam, C('#ffd890'), alpha=0.12)
A.glow(204, 116, 110, C('#ffc070'), 0.45)
# ---------------------------------------------------------------- the digger
cx = 100
body = A.mask(smooth([(40, H + 6), (44, 300), (64, 266), (100, 252), (136, 262), (150, 296), (152, H + 6)], n=8))
A.shade(body, **over, L=L, s=8, h=3, ds=18)
A.paint(A.line_mask(smooth([(70, 262), (100, 300), (130, 262)], closed=False), 3), over['deep'])
A.paint(A.mask([(48, 318), (150, 318), (150, 328), (48, 328)]), C('#6a4a2a'))
for k in range(3):
    A.shade(A.ell(66 + k * 30, 336, 9, 7), C('#6a4a2a'), C('#3a2a1a'), C('#8a6a40'), L=L, s=2, h=1)
# arms driving the pick into the wall
for (pts, w) in (([(136, 270), (162, 238), (168, 222)], 11), ([(124, 276), (150, 248), (160, 232)], 10), ([(60, 272), (46, 304), (56, 324)], 10)):
    A.shade(A.line_mask(smooth(pts, closed=False), w, w * 0.8), **ch, L=L, s=3, h=1.4)
A.paint(A.line_mask([(160, 236), (196, 118)], 4.4), C('#7a5230'))
A.paint(A.line_mask([(161, 236), (197, 118)], 1.4), C('#b88a58'))
pick = A.mask(smooth([(166, 116), (200, 104), (234, 118), (204, 114), (186, 122)], n=5))
A.shade(pick, C('#c8c8d8'), C('#6a6a7a'), C('#ffffff'), L=L, s=2, h=1)
fist(A, 166, 226, ch, L, size=1.15, ang=-0.4, thumb_side=1)
# head with big brass goggles glinting
A.shade(A.ell(cx + 6, 246, 12, 8), **ch, L=L, s=2, h=1)
bug_head(A, cx + 8, 210, 1.75, ch, L, eye='#7affc8', look=3)
for sx in (-1, 1):
    ex, ey = cx + 8 + sx * 17.5 + 5, 208
    A.shade(A.ell(ex, ey, 13, 13), C('#a8782a'), C('#6a4410'), C('#f0c060'), L=L, s=3, h=1.5)
    A.shade(A.ell(ex, ey, 9.5, 9.5), C('#2a8a74'), C('#145a48'), C('#7affd0'), L=(-1, -1), s=3, h=2)
    A.paint(A.line_mask([(ex - 5, ey - 3), (ex - 1, ey - 7)], 2.2), C('#ffffff'), alpha=0.9)
A.paint(A.line_mask(smooth([(cx - 22, 206), (cx + 8, 202), (cx + 40, 206)], closed=False), 3), C('#4a2e10'))
for _ in range(40):
    x, y, s = 196 + A.rnd.uniform(-34, 40), 112 + A.rnd.uniform(-46, 60), A.rnd.uniform(2, 5.5)
    A.shade(A.mask([(x - s, y), (x, y - s), (x + s, y + 0.6), (x, y + s)]), **rock, L=(0.5, -1), s=1, h=0.6)
rimlight(A, 2.4, -0.6, '#ffe0a0', 0.65)
A.dots(30, (150, 40, 256, 220), ['#ffe0a0', '#ffffff'], r=(0.5, 1.2), cross=0.2)
A.save(sys.argv[2], colors=110)
