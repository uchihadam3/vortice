"""Operária Tok (v2): a small proud worker lifting a raw gem high in a lamp-lit mine."""
import sys, math
sys.path.insert(0, sys.argv[1])
from sp2 import *

A = Art(seed=121)
C = hexc
L = (0, -1)   # lit by the gem above
ch = chitin(0.05)
cloth = dict(base=C('#5a4632'), shadow=C('#3a2c1e'), light=C('#7e6448'), deep=C('#1e160e'))
A.vgrad(['#0c0604', '#1a0e08', '#2a180e', '#3a2414', '#24160c'], 0, H)
for (w, y0, y1, col) in ((120, 50, 300, '#3a2414'), (88, 82, 264, '#4a2e18'), (60, 108, 236, '#5a3a20')):
    c = C(col)
    for x0 in (128 - w, 128 + w - 10):
        A.shade(A.mask([(x0, y0), (x0 + 10, y0), (x0 + 10, y1), (x0, y1)]), c, c * 0.6, np.minimum(c * 1.4, 1), L=(-1, -0.3), s=3, h=1.2, char=False)
    A.shade(A.mask([(128 - w, y0), (128 + w, y0), (128 + w, y0 + 10), (128 - w, y0 + 10)]), c, c * 0.6, np.minimum(c * 1.4, 1), L=(0, -1), s=3, h=1.2, char=False)
A.paint(A.mask([(80, 128), (176, 128), (176, 232), (80, 232)]), C('#0a0604'))
for (x, y) in ((40, 84), (216, 84), (128, 136)):
    A.paint(A.line_mask([(x, y - 18), (x, y - 4)], 1.2), C('#2a1a10'))
    A.shade(A.ell(x, y, 5.5, 7), C('#ffd070'), C('#c88a30'), C('#fff8d0'), L=(0, -1), s=1.5, h=0.8, char=False)
    A.glow(x, y, 40, C('#ffa040'), 0.5)
for (x, y, col) in ((14, 200, '#5ad8ff'), (236, 170, '#ff6ad0'), (20, 262, '#9aff6a'), (232, 256, '#5ad8ff')):
    for k in range(4):
        facet(A, [(x + k * 4 - 2, y), (x + k * 4, y - 10 - k * 2), (x + k * 4 + 2, y)], C(col), alpha=0.9, char=False, edge=mixc(C(col), C('#ffffff'), 0.5), ew=0.5)
    A.glow(x + 6, y - 6, 16, C(col), 0.4)
A.vgrad(['#2a1a10', '#1e120a', '#140c06'], 280, H)
for sx in (-1, 1):
    A.paint(A.line_mask([(128 + sx * 12, 240), (128 + sx * 80, H)], 2.0), C('#9a9aa8'))
for k in range(10):
    t = (k / 9) ** 1.5; y = 244 + t * 114; w = 12 + t * 80
    A.paint(A.line_mask([(128 - w, y), (128 + w, y)], 2.2), C('#4a2e18'))
# ---------------------------------------------------------------- Tok
cx = 124
# pickaxe on her back
A.paint(A.line_mask([(48, 166), (74, 296)], 3.2), C('#9a7040'))
A.shade(A.mask(smooth([(28, 172), (66, 156), (64, 166), (34, 182)], n=4)), C('#b8b8c8'), C('#6a6a7a'), C('#ffffff'), L=L, s=1.5, h=0.8)
# stocky body in work clothes with a tool belt
body = A.mask(smooth([(56, H + 6), (60, 300), (80, 276), (124, 266), (168, 276), (188, 300), (192, H + 6)], n=8))
A.shade(body, **cloth, L=L, s=8, h=3, ds=18)
A.paint(A.mask([(60, 318), (190, 318), (190, 328), (60, 328)]), C('#5a3a1a'))
for k in range(4):
    A.shade(A.ell(80 + k * 30, 336, 8, 7), C('#6a4a2a'), C('#3a2a1a'), C('#8a6a40'), L=L, s=2, h=1)
# lower arms on hips, upper arms raising the gem
for (pts, w) in (([(80, 290), (64, 312), (72, 332)], 8), ([(170, 290), (186, 312), (178, 332)], 8),
                 ([(88, 282), (78, 230), (98, 172)], 8.5), ([(162, 282), (170, 230), (150, 172)], 8.5)):
    A.shade(A.line_mask(smooth(pts, closed=False), w, w * 0.8), **ch, L=L, s=2.5, h=1.2)
for (x, y) in ((72, 332), (178, 332)):
    A.shade(A.ell(x, y, 6, 5), **ch, L=L, s=1.5, h=0.8)
# the raw gem held high, blazing
A.glow(124, 146, 70, C('#5affc8'), 0.8)
gem = [(102, 146), (114, 124), (138, 128), (148, 150), (130, 172), (108, 166)]
facet(A, gem, C('#2ac890'), alpha=1, char=False, edge=C('#0a6a48'))
facet(A, [(114, 124), (138, 128), (126, 148)], C('#9affe0'), alpha=1, char=False)
facet(A, [(102, 146), (114, 124), (126, 148), (108, 166)], C('#5af0b8'), alpha=1, char=False)
A.paint(A.ell(120, 132, 2.4, 1.8), C('#ffffff'))
for (x, y, a) in ((100, 170, -0.6), (150, 172, 0.6)):
    fist(A, x, y, ch, L, size=1.0, ang=a + math.pi, thumb_side=1)
# head between the raised arms, beaming, helmet with a lamp
A.shade(A.ell(cx, 262, 12, 8), **ch, L=L, s=2, h=1)
bug_head(A, cx, 232, 1.45, ch, L, eye='#5ac8ff', look=0, ant=False)
helm = A.mask(smooth([(cx - 26, 214), (cx - 22, 200), (cx, 192), (cx + 22, 200), (cx + 26, 214), (cx, 210)], n=8))
A.shade(helm, C('#5a5a6a'), C('#34343e'), C('#8a8a9e'), L=L, s=2.5, h=1.2)
A.shade(A.ell(cx, 198, 5, 4.4), C('#ffd060'), C('#c88a30'), C('#ffffff'), L=L, s=1.2, h=0.6)
A.glow(cx, 198, 14, C('#ffd060'), 0.4)
for sx in (-1, 1):
    A.shade(A.line_mask(smooth([(cx + sx * 10, 200), (cx + sx * 20, 184), (cx + sx * 30, 180)], closed=False), 3, 1.6), **ch, L=L, s=1, h=0.6)
rimlight(A, 0, -2.4, '#9affe0', 0.55)
A.dots(36, (40, 80, 216, 220), ['#d0fff0', '#ffffff', '#ffe0a0'], r=(0.5, 1.1), cross=0.3)
A.save(sys.argv[2], colors=110)
