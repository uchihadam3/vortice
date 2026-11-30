"""Arquiteto de Luz (v2): a crystal engineer raising a tower out of lines of light with his staff."""
import sys, math
sys.path.insert(0, sys.argv[1])
from sp2 import *

A = Art(seed=81)
C = hexc
L = (1, -0.8)
tones = [C('#1e4a7a'), C('#4a8ac0'), C('#8ac8ec'), C('#c4ecff'), C('#f4ffff')]
cry = dict(base=tones[2], shadow=tones[1], light=tones[4], deep=tones[0])
coat = dict(base=C('#34486e'), shadow=C('#1e2c48'), light=C('#5a76a8'), deep=C('#0e1628'))
brass = dict(base=C('#c8902e'), shadow=C('#8a5a1c'), light=C('#f0c860'), deep=C('#4a2e10'))
BLUE = C('#5ad8ff')

A.vgrad(['#030814', '#06122a', '#0a1e3e', '#0e2a50', '#0a1e3a', '#061226'], 0, H)
sky_stars(A, 120, 220, ('#a0d2ff', '#ffffff'))
A.shade(A.ell(46, 46, 14, 14), C('#d8e8ff'), C('#6a7aa8'), C('#ffffff'), L=(0.4, -0.3), s=4, h=1.5, char=False)
# blueprint grid floor
for k in range(-14, 15):
    A.paint(A.line_mask([(128 + k * 8, 284), (128 + k * 34, H)], 0.8), C('#12406a'))
for y in (288, 296, 306, 320, 340):
    A.paint(A.line_mask([(0, y), (W, y)], 0.8), C('#12406a'))
# the tower of light: solid crystal at the base, wireframe above
levels = [(196, 284, 56), (198, 240, 46), (200, 200, 36), (202, 166, 28), (204, 136, 20), (206, 112, 12), (208, 92, 4)]
for i in range(len(levels) - 1):
    (x, y, w), (nx, ny, nw) = levels[i], levels[i + 1]
    quad = [(x - w / 2, y), (x + w / 2, y), (nx + nw / 2, ny), (nx - nw / 2, ny)]
    if i < 2:
        facet(A, quad, C('#3a9ad8'), alpha=0.7, char=False, edge=C('#bff4ff'), ew=1.0)
        facet(A, [quad[1], quad[2], ((quad[1][0] + quad[2][0]) / 2 - 6, (quad[1][1] + quad[2][1]) / 2)], C('#bff4ff'), alpha=0.3, char=False)
    else:
        for a, b in ((quad[0], quad[3]), (quad[1], quad[2]), (quad[0], quad[1]), (quad[0], quad[2])):
            A.paint(A.line_mask([a, b], 1.0), BLUE)
    A.glow(x, y, 14, BLUE, 0.2)
A.paint(A.line_mask([(208, 92), (208, 66)], 1.4), C('#ffffff'))
A.glow(208, 80, 30, C('#9ae8ff'), 0.45)
for k in range(10):
    x, y, r = A.rnd.uniform(150, 250), A.rnd.uniform(40, 260), A.rnd.uniform(3, 7)
    if A.rnd.random() < 0.5:
        A.paint(A.mask(ellipse_pts(x, y, r, r)) - A.mask(ellipse_pts(x, y, r - 1, r - 1)), BLUE)
    else:
        A.paint(A.line_mask([(x - r, y), (x + r, y)], 1.0), BLUE); A.paint(A.line_mask([(x, y - r), (x, y + r)], 1.0), BLUE)

# ---------------------------------------------------------------- the Architect
cx = 92
# backpack of tools behind the shoulder
pack = A.mask(smooth([(20, 196), (54, 190), (58, 270), (24, 276)], n=4))
A.shade(pack, **brass, L=L, s=4, h=2)
for gy in (214, 246):
    A.paint(A.ell(38, gy, 8, 8), brass['deep']); A.paint(A.ell(38, gy, 4, 4), brass['light'])
    for a in range(0, 360, 45):
        A.paint(A.ell(38 + math.cos(math.radians(a)) * 9.5, gy + math.sin(math.radians(a)) * 9.5, 1.6, 1.6), brass['base'])
for k in range(3):
    A.paint(A.line_mask([(26 + k * 10, 178 - k * 6), (26 + k * 10, 196)], 1.6), C('#8a9ab0'))
    A.glow(26 + k * 10, 176 - k * 6, 6, BLUE, 0.4)
# coat
body = A.mask(smooth([(22, H + 6), (30, 272), (52, 236), (80, 222), (110, 222), (138, 232), (152, 260), (156, H + 6)], n=8))
A.shade(body, **coat, L=L, s=9, h=3, ds=20)
A.paint(A.line_mask([(96, 226), (100, H)], 1.6), coat['deep'])
for by in range(246, H, 18):
    A.shade(A.ell(103, by, 2.4, 2.4), **brass, L=L, s=1, h=0.6)
for sx, x0 in ((-1, 80), (1, 110)):
    A.shade(A.mask([(x0, 222), (x0 + sx * 14, 214), (x0 + sx * 4, 252)]), coat['light'], coat['base'], None, L=L, s=2)
# arm raising the staff toward the tower, the other hugging a rolled blueprint
upper = A.line_mask([(138, 246), (160, 214)], 18, 15)
A.shade(upper, **coat, L=L, s=4, h=2)
fore = A.line_mask([(160, 214), (168, 186)], 15, 12)
A.shade(fore, **coat, L=L, s=3, h=1.5)
A.shade(A.ell(160, 214, 8.5, 8.5), **coat, L=L, s=3, h=1.5)
A.paint(A.line_mask([(156, 236), (196, 74)], 3.6), brass['base'])
A.paint(A.line_mask([(157, 236), (197, 74)], 1.2), brass['light'])
gem = [(197, 58), (205, 70), (197, 82), (189, 70)]
A.glow(197, 70, 30, C('#9ae8ff'), 0.7)
facet(A, gem, C('#bff4ff'), alpha=0.95, edge=C('#ffffff'))
A.paint(A.line_mask([(197, 70), (208, 80)], 1.4), C('#ffffff'))
fist(A, 170, 182, cry, L, size=1.0, ang=-0.3, thumb_side=1)
roll = A.line_mask([(46, 286), (96, 280)], 12)
A.shade(roll, C('#7ab8e8'), C('#3a6a9a'), C('#d8f2ff'), L=L, s=2.5, h=1.2)
A.paint(A.mask(ellipse_pts(96, 280, 4, 6)), C('#2a5a8a'))
A.shade(A.line_mask(smooth([(56, 240), (54, 268), (70, 280)], closed=False), 16, 13), **coat, L=L, s=4, h=2)
fist(A, 76, 284, cry, L, size=0.95, ang=0.1, thumb_side=-1)
# neck and head looking up at his work
facet(A, [(cx - 8, 186), (cx + 10, 186), (cx + 12, 222), (cx - 10, 222)], tones[2], edge=tones[0])
crystal_head(A, cx + 2, 168, 1.5, tones, eye='#a0f0ff', look=2.5, tilt=0.12)
# goggles band across the brow
A.paint(A.line_mask(smooth([(cx - 22, 152), (cx, 147), (cx + 26, 150)], closed=False), 3.6), brass['base'])
A.shade(A.ell(cx + 10, 148, 7, 6), C('#3a8ac8'), C('#1a3a5a'), C('#bff4ff'), L=(-1, -1), s=2, h=1)
A.paint(A.ell(cx + 8, 146, 1.6, 1.2), C('#ffffff'))
rimlight(A, 2.4, -1.6, '#9ae8ff', 0.55)
A.dots(40, (120, 0, 256, 300), ['#ffffff', '#9ae8ff'], r=(0.5, 1.1), cross=0.3)
A.save(sys.argv[2], colors=110)
