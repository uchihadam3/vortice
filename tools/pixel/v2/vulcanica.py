"""Vulcânica (v2): a volcanic sorceress with a crown of fire hurling a molten orb as the volcano erupts behind her."""
import sys, math
sys.path.insert(0, sys.argv[1])
from sp2 import *

A = Art(seed=241)
C = hexc
L = (1, -0.6)
robe = dict(base=C('#e0661a'), shadow=C('#9a3808'), light=C('#ffa63a'), deep=C('#5a1a02'))
A.vgrad(['#1a0606', '#3a0a08', '#5a140a', '#7a1e0c', '#4a1008', '#1e0604'], 0, H)
A.paint(A.mask([(20, H), (100, 140), (156, 140), (248, H)]), C('#1a0a08'))
A.paint(A.mask(smooth([(100, 142), (156, 142), (146, 160), (110, 160)], n=3)), LAVA[2])
for k in range(6):
    x = 108 + k * 8
    pts = [(x, 158)]
    for _j in range(14):
        pts.append((pts[-1][0] + A.rnd.uniform(-3, 3) + (k - 2.5) * 1.6, pts[-1][1] + 14))
    A.paint(A.line_mask(pts, 2.4, 1.0), LAVA[2 + k % 2])
for _ in range(220):
    a, r = A.rnd.uniform(-2.6, -0.5), A.rnd.uniform(8, 140)
    x, y = 128 + math.cos(a) * r * 0.7, 140 + math.sin(a) * r
    rr = A.rnd.uniform(2, 6)
    A.paint(A.ell(x, y, rr, rr), A.rnd.choice([LAVA[2], LAVA[3], C('#3a2020'), C('#2a1616')]))
A.glow(128, 100, 120, C('#ff6a10'), 0.5)
cx = 112
rm = A.mask(smooth([(16, H + 6), (50, 300), (70, 264), (68, 232), (cx - 14, 212), (cx + 18, 212), (154, 232), (152, 264), (172, 300), (208, H + 6)], n=10))
A.shade(rm, **robe, L=L, s=9, h=3, ds=20)
for k in range(6):
    A.paint(A.line_mask(smooth([(70 + k * 16, 270), (62 + k * 20, 320), (56 + k * 24, H)], closed=False), 1.2), robe['shadow'])
A.paint(A.mask([(68, 262), (156, 262), (156, 270), (68, 270)]), C('#2a0a04'))
for k in range(8):
    A.paint(A.ell(74 + k * 11, 266, 1.6, 1.6), LAVA[3])
RR = np.zeros_like(A.char)
A.shade(A.mask([(cx - 14, 212), (cx + 2, 240), (cx + 18, 212)]), **ROCK, L=L, s=2, h=1)
RR = np.maximum(RR, A.shade(A.line_mask(smooth([(150, 228), (182, 206), (204, 182)], closed=False), 11, 8), **ROCK, L=L, s=2.5, h=1.2))
hand(A, 206, 178, -0.4, ROCK, L, size=1.3, grip=False)
A.glow(212, 144, 54, C('#ff8a20'), 0.85)
A.shade(A.ell(212, 144, 18, 18), LAVA[3], LAVA[1], LAVA[4], L=(-0.6, -1), s=4, h=2, char=False)
for _ in range(18):
    a = A.rnd.uniform(0, math.tau)
    A.paint(A.line_mask([(212 + math.cos(a) * 20, 144 + math.sin(a) * 20), (212 + math.cos(a) * 30, 144 + math.sin(a) * 30)], 1.6, 0.4), LAVA[3])
RR = np.maximum(RR, A.shade(A.line_mask(smooth([(72, 228), (44, 196), (40, 160)], closed=False), 11, 8), **ROCK, L=L, s=2.5, h=1.2))
hand(A, 40, 154, -2.9, ROCK, L, size=1.2, grip=False)
for k in range(4):
    A.glow(40, 140 - k * 12, 8, LAVA[2], 0.35)
A.shade(A.mask(path((cx - 8, 196), (cx + 10, 196), (cx + 12, 214), (cx - 10, 214))), **ROCK, L=L, s=2, h=1)
head = A.ell(cx + 2, 172, 24, 28)
RR = np.maximum(RR, A.shade(head, **ROCK, L=L, s=5, h=2))
for k in range(11):
    a = math.pi + 0.1 + k / 10 * (math.pi - 0.2)
    bx, by = cx + 2 + math.cos(a) * 22, 168 + math.sin(a) * 26
    tx, ty = cx + 2 + math.cos(a) * 44 + A.rnd.uniform(-3, 3), 168 + math.sin(a) * 50
    A.paint(A.mask(smooth([(bx - 5, by + 2), (tx, ty), (bx + 5, by + 2)], n=3)), LAVA[2 + k % 3])
halo = A.mask(ellipse_pts(cx + 2, 162, 56, 56)) - A.mask(ellipse_pts(cx + 2, 162, 53, 53))
A.paint(halo * (1 - A.char), LAVA[3])
A.glow(cx + 2, 162, 70, C('#ff6a10'), 0.2)
cracks(A, RR, 60, seed=11)
ember_eyes(A, [(cx - 8, 174), (cx + 12, 173)], col='#ffe050', r=3.6)
A.paint(A.line_mask(smooth([(cx - 4, 190), (cx + 3, 192), (cx + 10, 189)], closed=False), 1.8), LAVA[2])
rimlight(A, 2.4, -1.4, '#ffc060', 0.6)
A.save(sys.argv[2], colors=110)
