"""Rainha Kherra (v2): the immense Ossari queen, crowned, sceptre raised, on her throne in a golden hive hall."""
import sys, math
sys.path.insert(0, sys.argv[1])
from sp2 import *

A = Art(seed=111)
C = hexc
L = (0.7, -1)
ch = chitin(0.15)
red = dict(base=C('#8a1a14'), shadow=C('#4e0a08'), light=C('#c83a26'), deep=C('#260404'))
gold = dict(base=C('#e0a42a'), shadow=C('#9a6414'), light=C('#ffe07a'), deep=C('#5a3608'))
A.vgrad(['#1a0a02', '#2e1404', '#4a2208', '#6a340c', '#3a1a06', '#1e0c02'], 0, H)
# honeycomb walls
for row in range(-1, 26):
    for colm in range(-1, 12):
        x = colm * 24 + (12 if row % 2 else 0); y = row * 15
        pts = [(x + math.cos(math.radians(60 * k + 30)) * 13.4, y + math.sin(math.radians(60 * k + 30)) * 13.4) for k in range(6)]
        lit = A.rnd.random()
        fill = mixc(C('#ffb040'), C('#5a2a08'), 0.3 + lit * 0.6) if lit < 0.45 else C('#3a1a06')
        A.paint(A.mask(pts), fill)
        for k in range(6):
            A.paint(A.line_mask([pts[k], pts[(k + 1) % 6]], 1.4), C('#200c02'))
        if lit < 0.15:
            A.glow(x, y, 16, C('#ffb040'), 0.35)
# the throne: a dark amber shell fanning behind her
thr = A.mask(smooth([(28, H), (18, 140), (56, 60), (128, 36), (200, 60), (238, 140), (228, H)], n=10))
A.shade(thr, C('#3a1c0c'), C('#1e0e06'), C('#6a3a14'), L=L, s=10, h=3, char=False, deep=C('#100602'), ds=24)
for k in range(11):
    a = math.pi + 0.15 + k / 10 * (math.pi - 0.3)
    A.paint(A.line_mask([(128, 240), (128 + math.cos(a) * 112, 240 + math.sin(a) * 196)], 1.4), C('#1a0a04'))
A.glow(128, 160, 140, C('#ffb040'), 0.12)
# ---------------------------------------------------------------- the queen
cx = 128
mantle = A.mask(smooth([(12, H + 8), (26, 260), (66, 224), (128, 212), (190, 224), (230, 260), (244, H + 8)], n=10))
A.shade(mantle, **red, L=L, s=12, h=3, ds=26)
for k in range(8):
    A.paint(A.line_mask(smooth([(44 + k * 24, 250), (36 + k * 26, 300), (32 + k * 28, H)], closed=False), 1.2), red['shadow'])
A.paint(A.line_mask(smooth([(26, 260), (66, 224), (128, 212), (190, 224), (230, 260)], closed=False), 3), gold['base'])
plates(A, cx, 210, 300, 30, 20, ch, L, n=4)
gorget = A.mask(smooth([(cx - 32, 208), (cx, 200), (cx + 32, 208), (cx + 26, 226), (cx, 232), (cx - 26, 226)], n=8))
A.shade(gorget, **gold, L=L, s=3, h=1.5)
for k in range(5):
    A.shade(A.ell(cx - 20 + k * 10, 218, 3.2, 3.2), C('#2ac080'), C('#0a6a40'), C('#c0ffe0'), L=L, s=1.2, h=0.6)
# four arms: two raise the sceptre, two rest folded
for (pts, w) in (([(cx + 30, 216), (cx + 60, 236), (cx + 72, 196)], 9), ([(cx - 30, 216), (cx - 56, 250), (cx - 24, 276)], 9),
                 ([(cx - 26, 240), (cx - 44, 290), (cx - 14, 300)], 8), ([(cx + 26, 240), (cx + 40, 296), (cx + 12, 304)], 8)):
    A.shade(A.line_mask(smooth(pts, closed=False), w, w * 0.8), **ch, L=L, s=2.5, h=1.2)
A.paint(A.line_mask([(cx + 76, H), (cx + 82, 104)], 4), gold['shadow'])
A.paint(A.line_mask([(cx + 77, H), (cx + 83, 104)], 1.4), gold['light'])
A.glow(cx + 82, 94, 34, C('#ffc060'), 0.6)
hexg = [(cx + 82 + math.cos(math.radians(60 * k)) * 12, 94 + math.sin(math.radians(60 * k)) * 12) for k in range(6)]
facet(A, hexg, C('#ffd070'), alpha=1, edge=gold['deep'])
facet(A, [((p[0] + cx + 82) / 2, (p[1] + 94) / 2) for p in hexg], C('#fff4c0'), alpha=1)
for (x, y) in ((cx + 72, 198), (cx - 24, 278), (cx - 14, 300), (cx + 12, 304)):
    A.shade(A.ell(x, y, 5, 4.5), **ch, L=L, s=1.5, h=0.8)
# spiked pauldrons
for sx in (-1, 1):
    A.shade(A.ell(cx + sx * 44, 214, 22, 13, rot=sx * 0.2), **ch, L=L, s=4, h=2)
    for k in range(3):
        x0 = cx + sx * (32 + k * 12)
        A.shade(A.mask([(x0 - 4, 208), (x0 + sx * 8, 182 - k * 4), (x0 + 4, 208)]), **ch, L=L, s=1.5, h=0.8)
A.shade(A.ell(cx, 196, 13, 10), **ch, L=L, s=3, h=1.5)
bug_head(A, cx, 160, 1.9, ch, L, eye='#ff3a30', look=0)
# crown of gold spikes with a gem
for k in range(9):
    x = cx - 24 + k * 6
    h = 14 + (10 if k == 4 else (5 if k in (3, 5) else 0))
    A.shade(A.mask([(x - 3, 130), (x, 130 - h), (x + 3, 130)]), **gold, L=L, s=1.2, h=0.6)
A.shade(A.mask(path((cx - 28, 128), (cx + 28, 128), (cx + 26, 136), (cx - 26, 136))), **gold, L=L, s=1.5, h=0.8)
A.shade(A.ell(cx, 112, 4.4, 4.4), C('#ff4ab0'), C('#8a0a5a'), C('#ffd0ec'), L=L, s=1.5, h=0.8)
rimlight(A, 2.0, -2.0, '#ffd890', 0.5)
A.dots(40, (0, 0, 256, 300), ['#ffe0a0', '#fff4d0'], r=(0.5, 1.1), cross=0.2)
A.save(sys.argv[2], colors=110)
