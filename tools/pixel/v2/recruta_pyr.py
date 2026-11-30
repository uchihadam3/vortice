"""Recruta Pyrr (v2): a stoic rock soldier on guard among hexagonal basalt columns, helmet and tower shield."""
import sys, math
sys.path.insert(0, sys.argv[1])
from sp2 import *

A = Art(seed=251)
C = hexc
L = (-0.6, -1)
steel = dict(base=C('#52525e'), shadow=C('#2c2c36'), light=C('#86869a'), deep=C('#121218'))
A.vgrad(['#0e0808', '#1c100c', '#2e1810', '#3e2014', '#24140e', '#120a08'], 0, H)
A.shade(A.ell(206, 46, 18, 18), C('#f0c8b0'), C('#8a5a4a'), C('#fff0e0'), L=(-0.5, -0.3), s=5, h=2, char=False)
A.glow(206, 46, 48, C('#8a3a20'), 0.3)
for k in range(14):
    x = k * 20 - 8; h = A.rnd.uniform(80, 220); top = H - h
    A.shade(A.mask([(x, H), (x, top + 6), (x + 9, top), (x + 18, top + 6), (x + 18, H)]), C('#2a1e1a'), C('#140c0a'), C('#3e2e28'), L=(-1, 0), s=5, h=2, char=False)
    A.paint(A.mask([(x, top + 6), (x + 9, top), (x + 18, top + 6), (x + 9, top + 10)]), C('#4a3a32'))
    if A.rnd.random() < 0.4:
        A.paint(A.line_mask([(x + 18, top + A.rnd.uniform(20, 70)), (x + 18, H)], 1.6), LAVA[1])
A.glow(128, H, 120, C('#ff5a10'), 0.35)
cx = 128
RR = A.shade(A.ell(cx, 268, 52, 58), **ROCK, L=L, s=8, h=3)
plate = A.shade(A.mask(smooth([(cx - 44, 228), (cx + 44, 228), (cx + 40, 288), (cx - 40, 288)], n=4)), **steel, L=L, s=4, h=2)
for y in (248, 268):
    A.paint(A.line_mask([(cx - 40, y), (cx + 40, y)], 1.6), steel['deep'])
for sx in (-1, 1):
    A.shade(A.ell(cx + sx * 52, 230, 20, 15), **steel, L=L, s=3, h=1.5)
A.paint(A.line_mask([(cx + 70, H), (cx + 70, 60)], 3.6), C('#3a2a20'))
A.paint(A.line_mask([(cx + 71, H), (cx + 71, 60)], 1.2), C('#6a4a34'))
A.shade(A.mask(smooth([(cx + 70, 60), (cx + 98, 72), (cx + 94, 104), (cx + 70, 96)], n=3)), **steel, L=L, s=3, h=1.5)
A.shade(A.mask([(cx + 66, 62), (cx + 70, 34), (cx + 74, 62)]), **steel, L=L, s=1.5, h=0.8)
RR = np.maximum(RR, A.shade(A.line_mask(smooth([(cx + 52, 246), (cx + 66, 274), (cx + 70, 282)], closed=False), 13, 11), **ROCK, L=L, s=3, h=1.4))
fist(A, cx + 71, 284, ROCK, L, size=1.25, ang=-1.57, thumb_side=-1)
shp = [(cx - 104, 236), (cx - 48, 228), (cx - 44, 340), (cx - 100, 348)]
A.shade(A.mask(shp), **steel, L=L, s=6, h=2.5, ds=14)
for i in range(4):
    A.paint(A.line_mask([shp[i], shp[(i + 1) % 4]], 2.0), steel['light'])
A.glow(cx - 74, 288, 30, C('#ff8a20'), 0.45)
A.paint(A.mask([(cx - 74, 256), (cx - 60, 288), (cx - 74, 320), (cx - 88, 288)]), LAVA[2])
A.paint(A.mask([(cx - 74, 272), (cx - 66, 288), (cx - 74, 304), (cx - 82, 288)]), LAVA[4])
head = A.ell(cx, 190, 28, 28)
RR = np.maximum(RR, A.shade(head, **ROCK, L=L, s=5, h=2))
helm = A.mask(smooth([(cx - 32, 196), (cx - 30, 166), (cx, 150), (cx + 30, 166), (cx + 32, 196), (cx, 190)], n=8))
A.shade(helm, **steel, L=L, s=4, h=2)
A.paint(A.mask([(cx - 30, 184), (cx + 30, 184), (cx + 30, 192), (cx - 30, 192)]), steel['deep'])
A.paint(A.line_mask([(cx - 30, 183), (cx + 30, 183)], 1.4), steel['light'])
ember_eyes(A, [(cx - 11, 188), (cx + 11, 188)], r=3.0)
A.shade(A.mask([(cx - 4, 152), (cx, 128), (cx + 4, 152)]), **steel, L=L, s=1.5, h=0.8)
cracks(A, RR * (1 - helm) * (1 - plate), 60, seed=13)
rimlight(A, 0, 2.2, '#ff8a40', 0.5)
rimlight(A, -2.0, -2.0, '#f0c8b0', 0.3)
A.dots(30, (0, 120, 256, 358), [LAVA[2], LAVA[3]], r=(0.5, 1.1), cross=0.1)
A.save(sys.argv[2], colors=110)
