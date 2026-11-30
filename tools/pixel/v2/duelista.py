"""Duelista de Magma (v2): an agile rock fencer leaping over a lava river, rapier of magma thrust high."""
import sys, math
sys.path.insert(0, sys.argv[1])
from sp2 import *

A = Art(seed=231)
C = hexc
L = (0, 1)   # lit from the lava below
cape = dict(base=C('#a8261a'), shadow=C('#5a0a08'), light=C('#e05a30'), deep=C('#2a0404'))
A.vgrad(['#120404', '#2a0806', '#4a0e08', '#6a1a0a', '#3a0a06', '#1a0404'], 0, H)
for pts in ([(0, 60), (40, 110), (30, 170), (60, 220), (44, H), (0, H)], [(256, 50), (220, 100), (236, 160), (200, 220), (220, H), (256, H)]):
    A.paint(A.mask(smooth(pts, n=6)), C('#140808'))
for _ in range(30):
    x = A.rnd.choice([A.rnd.uniform(0, 36), A.rnd.uniform(216, 256)]); y = A.rnd.uniform(90, 350)
    A.paint(A.line_mask([(x, y), (x + 8, y + A.rnd.uniform(-3, 3))], 1.2), LAVA[1])
A.vgrad([LAVA[1], LAVA[2], LAVA[3], LAVA[2], LAVA[1]], 260, H)
for _ in range(90):
    x, y = A.rnd.uniform(0, W), A.rnd.uniform(264, H)
    A.paint(A.line_mask([(x, y), (x + A.rnd.uniform(6, 20), y)], 1.2), A.rnd.choice([LAVA[3], LAVA[4], LAVA[1]]))
A.glow(128, 320, 140, C('#ff6a10'), 0.45)
for _ in range(70):
    A.paint(A.ell(A.rnd.uniform(0, W), A.rnd.uniform(0, 260), 0.9, 0.9), A.rnd.choice(LAVA[2:]))
cx = 112
cm = A.mask(smooth([(cx - 6, 168), (cx + 14, 164), (cx - 10, 190), (cx - 60, 214), (cx - 110, 210), (cx - 90, 226), (cx - 40, 240), (cx - 8, 224)], n=8))
A.shade(cm, **cape, L=L, s=5, h=2, ds=10)
RR = np.zeros_like(A.char)
for (pts, w) in (([(cx - 4, 228), (cx - 44, 256), (cx - 66, 292)], 11), ([(cx + 12, 228), (cx + 52, 240), (cx + 80, 266)], 11)):
    RR = np.maximum(RR, A.shade(A.line_mask(smooth(pts, closed=False), w, w * 0.7), **ROCK, L=L, s=3, h=1.4))
torso = A.mask(smooth([(cx - 18, 172), (cx + 20, 168), (cx + 16, 214), (cx + 6, 232), (cx - 8, 232), (cx - 16, 212)], n=6))
RR = np.maximum(RR, A.shade(torso, **ROCK, L=L, s=4, h=1.8))
A.shade(A.mask(smooth([(cx - 16, 184), (cx + 20, 180), (cx + 18, 198), (cx - 14, 202)], n=4)), **cape, L=L, s=2, h=1)
for (pts, w) in (([(cx - 16, 176), (cx - 40, 160), (cx - 54, 150)], 8), ([(cx + 18, 176), (cx + 44, 152), (cx + 56, 140)], 8)):
    RR = np.maximum(RR, A.shade(A.line_mask(smooth(pts, closed=False), w, w * 0.8), **ROCK, L=L, s=2.5, h=1.2))
A.paint(A.mask(ellipse_pts(cx + 60, 136, 7, 7)) - A.mask(ellipse_pts(cx + 60, 136, 5, 5)), C('#b88a50'))
for (w, c) in ((5, LAVA[2]), (3, LAVA[3]), (1.2, LAVA[4])):
    A.paint(A.line_mask([(cx + 62, 132), (cx + 136, 30)], w, w * 0.4), c)
A.glow(cx + 100, 80, 50, LAVA[2], 0.3)
fist(A, cx + 58, 138, ROCK, L, size=1.0, ang=-0.9, thumb_side=1)
head = A.ell(cx + 4, 144, 18, 20)
RR = np.maximum(RR, A.shade(head, **ROCK, L=L, s=4, h=1.8))
for k in range(8):
    A.paint(A.mask(smooth([(cx - 8 + k * 4, 128), (cx - 14 + k * 3, 96 - k * 2 - A.rnd.uniform(0, 8)), (cx - 4 + k * 4, 128)], n=4)), LAVA[2 + k % 3])
cracks(A, RR, 50, seed=9)
ember_eyes(A, [(cx - 2, 144), (cx + 12, 143)], col='#ffd040', r=3.2)
A.paint(A.line_mask([(cx, 154), (cx + 12, 152)], 1.6), LAVA[2])
rimlight(A, 0, 2.4, '#ffa040', 0.75)
rimlight(A, 2.0, 0, '#ffd070', 0.35)
A.save(sys.argv[2], colors=100)
