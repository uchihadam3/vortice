"""Eco Cristalino (v2): a small crystal creature hugging a dim gem in a dark cave, an eclipse at the cave mouth."""
import sys, math
sys.path.insert(0, sys.argv[1])
from sp2 import *

A = Art(seed=91)
C = hexc
L = (0, -1)
tones = [C('#123a66'), C('#2a72aa'), C('#58b8e2'), C('#98dcf6'), C('#dcf8ff')]
cry = dict(base=tones[2], shadow=tones[1], light=tones[4], deep=tones[0])
A.vgrad(['#02040a', '#050a16', '#081224', '#0a1830', '#06101e', '#030812'], 0, H)
# eclipse in the cave mouth
A.glow(128, 92, 90, C('#3a7aff'), 0.45)
ring = A.mask(ellipse_pts(128, 92, 40, 40)) - A.mask(ellipse_pts(128, 92, 34, 34))
A.paint(ring, C('#e0faff'))
for a in range(0, 360, 6):
    r0 = 40 + (6 if a % 18 == 0 else 2)
    A.paint(A.line_mask([(128 + math.cos(math.radians(a)) * 40, 92 + math.sin(math.radians(a)) * 40), (128 + math.cos(math.radians(a)) * r0, 92 + math.sin(math.radians(a)) * r0)], 0.8), C('#bff0ff'))
A.paint(A.ell(128, 92, 34, 34), C('#02040a'))
# cave walls framing the scene
rock = dict(base=C('#121a2a'), shadow=C('#0a0e1a'), light=C('#1e2a42'), deep=C('#05070e'))
for pts in ([(0, 0), (84, 0), (62, 60), (54, 140), (70, 220), (42, H), (0, H)], [(256, 0), (172, 0), (196, 60), (204, 140), (188, 220), (220, H), (256, H)]):
    A.shade(A.mask(smooth(pts, n=6)), **rock, L=(0.5, -1), s=6, h=2, char=False)
for (x, y, col) in ((20, 80, '#3ab8e8'), (36, 180, '#3ab8e8'), (220, 120, '#9a7aff'), (232, 240, '#3ab8e8'), (12, 280, '#5ad8ff')):
    for k in range(3):
        facet(A, [(x + k * 5 - 3, y), (x + k * 5, y - 12 - k * 3), (x + k * 5 + 3, y)], C(col), alpha=0.85, char=False, edge=C('#bff4ff'), ew=0.6)
    A.glow(x + 5, y - 6, 16, C(col), 0.35)
A.shade(A.mask(smooth([(0, 300), (80, 282), (176, 286), (256, 300), (256, H), (0, H)], n=6)), **rock, L=(0, -1), s=4, h=2, char=False)
# ---------------------------------------------------------------- the creature
cx = 128
# crystal spines on its back like a tiny hedgehog
for k in range(7):
    a = -2.7 + k * 0.32
    p0 = (cx + math.cos(a) * 26, 214 + math.sin(a) * 20)
    p1 = (cx + math.cos(a) * 52, 214 + math.sin(a) * 46)
    p2 = (cx + math.cos(a + 0.18) * 28, 214 + math.sin(a + 0.18) * 20)
    facet(A, [p0, p1, p2], tones[3 if k % 2 else 4], alpha=0.85, edge=tones[0], ew=0.7)
# round body, knees up
body = A.mask(smooth([(cx - 44, 300), (cx - 36, 238), (cx, 218), (cx + 36, 238), (cx + 44, 300)], n=8))
A.shade(body, **cry, L=L, s=6, h=2.5, ds=14)
for sx in (-1, 1):
    knee = A.ell(cx + sx * 26, 272, 15, 19)
    A.shade(knee, **cry, L=(sx * 0.5, -1), s=4, h=2)
# the gem it protects
A.glow(cx, 256, 46, C('#5ae0ff'), 0.75)
facet(A, [(cx, 238), (cx + 13, 256), (cx, 274), (cx - 13, 256)], C('#9af0ff'), alpha=0.95, char=False, edge=C('#ffffff'))
facet(A, [(cx, 238), (cx + 13, 256), (cx, 256)], C('#e8ffff'), alpha=0.9, char=False)
for sx in (-1, 1):
    A.shade(A.line_mask(smooth([(cx + sx * 34, 238), (cx + sx * 22, 252), (cx + sx * 12, 262)], closed=False), 8, 6), **cry, L=L, s=2, h=1)
    hand(A, cx + sx * 11, 264, sx * 1.9, cry, L, size=0.75, grip=True)
# big head peeking over the gem, huge glowing eyes
crystal_head(A, cx, 196, 1.35, tones, eye='#7af0ff')
for sx in (-1, 1):
    A.glow(cx + sx * 10, 198, 18, C('#7af0ff'), 0.4)
    A.paint(A.ell(cx + sx * 10, 198, 6, 5), C('#9af8ff'))
    A.paint(A.ell(cx + sx * 10, 199, 3, 3), C('#ffffff'))
rimlight(A, 0, -2.2, '#bff0ff', 0.5)
A.dots(30, (40, 120, 216, 300), ['#9af0ff', '#ffffff'], r=(0.5, 1.1), cross=0.25)
A.save(sys.argv[2], colors=100)
