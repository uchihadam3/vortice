"""Ignar, o Forjador (v2): a massive obsidian smith raising his hammer over a glowing blade, sparks everywhere."""
import sys, math
sys.path.insert(0, sys.argv[1])
from sp2 import *

A = Art(seed=211)
C = hexc
L = (-1, -0.5)   # the forge is on the left
leather = dict(base=C('#5a3418'), shadow=C('#341c0c'), light=C('#86522a'), deep=C('#160a04'))
iron = dict(base=C('#3a3a46'), shadow=C('#1e1e28'), light=C('#64647a'), deep=C('#0c0c12'))
A.vgrad(['#0a0404', '#1a0806', '#2e0e08', '#4a160a', '#2a0c06', '#120604'], 0, H)
for row in range(30):
    for colm in range(12):
        x = colm * 24 + (12 if row % 2 else 0); y = row * 12
        if x > 110 or y > 220:
            A.paint(A.mask([(x, y), (x + 21, y), (x + 21, y + 9), (x, y + 9)]), C('#26120a'))
fm = A.mask(smooth([(14, 220), (10, 140), (60, 96), (110, 140), (106, 220)], n=8))
A.paint(fm, C('#2a1008'))
A.rgrad(60, 196, 70, C('#fff0b0'), C('#ff6a10'), A.mask(smooth([(22, 220), (24, 150), (60, 118), (96, 150), (98, 220)], n=8)))
for k in range(12):
    x = 26 + k * 6.4
    A.paint(A.mask(smooth([(x - 4, 160), (x + A.rnd.uniform(-3, 3), 130 - A.rnd.uniform(0, 26)), (x + 4, 160)], n=4)), C('#ffb040'))
A.glow(60, 170, 140, C('#ff6a10'), 0.55)
for k, x in enumerate((140, 164, 188, 212, 234)):
    y1 = 70 + (k % 2) * 16
    A.paint(A.line_mask([(x, 14), (x, y1)], 1.4), C('#4a3a30'))
    A.shade(A.mask([(x - 5, y1), (x + 5, y1), (x + 5, y1 + 14), (x - 5, y1 + 14)]), **iron, L=L, s=1.5, h=0.8, char=False)
# ---------------------------------------------------------------- Ignar
cx = 150
torso = A.ell(cx, 266, 74, 66)
RR = torso.copy()
A.shade(torso, **ROCK, L=L, s=12, h=4, ds=28)
for sx in (-1, 1):
    RR = np.maximum(RR, A.shade(A.ell(cx + sx * 62, 222, 30, 24), **ROCK, L=L, s=6, h=2.5))
apron = A.mask(smooth([(cx - 42, 236), (cx + 42, 236), (cx + 50, H + 4), (cx - 50, H + 4)], n=4))
A.shade(apron, **leather, L=L, s=6, h=2.5, ds=14)
RR = RR * (1 - apron)
for (a, b) in (((cx - 42, 236), (cx - 56, 212)), ((cx + 42, 236), (cx + 56, 212))):
    A.paint(A.line_mask([a, b], 3), leather['shadow'])
for k in range(4):
    A.shade(A.mask([(cx - 32 + k * 18, 300), (cx - 20 + k * 18, 300), (cx - 20 + k * 18, 312), (cx - 32 + k * 18, 312)]), **leather, L=L, s=1.5, h=0.8)
# anvil and the glowing blade
anv = A.mask(smooth([(6, 292), (92, 284), (104, 300), (76, 312), (72, H + 4), (28, H + 4), (28, 312), (2, 304)], n=3))
A.shade(anv, **iron, L=L, s=4, h=2, char=False)
A.glow(52, 282, 50, C('#ff8a20'), 0.7)
for (w, c) in ((5, LAVA[2]), (3, LAVA[3]), (1.2, LAVA[4])):
    A.paint(A.line_mask([(14, 284), (98, 276)], w, w * 0.6), c)
# arm holding the blade with tongs
RR = np.maximum(RR, A.shade(A.line_mask(smooth([(cx - 64, 238), (cx - 86, 264), (cx - 96, 280)], closed=False), 22, 18), **ROCK, L=L, s=5, h=2))
A.paint(A.line_mask([(cx - 98, 280), (64, 280)], 2.4), iron['light'])
fist(A, cx - 98, 280, ROCK, L, size=1.4, ang=1.5, thumb_side=1)
# arm raising the hammer high
RR = np.maximum(RR, A.shade(A.line_mask(smooth([(cx + 64, 230), (cx + 88, 174), (cx + 80, 120)], closed=False), 26, 20), **ROCK, L=L, s=6, h=2.5))
A.paint(A.line_mask([(cx + 78, 112), (cx + 46, 46)], 4.4), C('#5a3418'))
A.paint(A.line_mask([(cx + 79, 112), (cx + 47, 46)], 1.4), C('#9a6a3a'))
hh = A.mask(smooth([(cx + 18, 36), (cx + 68, 24), (cx + 74, 50), (cx + 24, 62)], n=3))
A.shade(hh, **iron, L=L, s=4, h=2)
fist(A, cx + 78, 116, ROCK, L, size=1.6, ang=-2.2, thumb_side=1)
# head: blocky crag, jutting brow, ember eyes, mouth of fire
head = A.mask(smooth([(cx - 30, 178), (cx - 26, 146), (cx, 134), (cx + 26, 144), (cx + 30, 176), (cx + 16, 196), (cx - 16, 196)], n=8))
A.shade(head, **ROCK, L=L, s=6, h=2.5, ds=14)
RR = np.maximum(RR, head)
A.shade(A.mask(smooth([(cx - 32, 160), (cx + 30, 156), (cx + 24, 168), (cx - 28, 172)], n=4)), ROCK['light'], ROCK['base'], C('#6e5e60'), L=L, s=2, h=1)
cracks(A, RR * (1 - apron), 70, seed=5)
ember_eyes(A, [(cx - 13, 176), (cx + 13, 175)], r=4.0)
A.paint(A.line_mask(smooth([(cx - 12, 188), (cx, 191), (cx + 12, 188)], closed=False), 3.0), LAVA[2])
A.paint(A.line_mask(smooth([(cx - 10, 188), (cx, 190), (cx + 10, 188)], closed=False), 1.2), LAVA[4])
for _ in range(90):
    a, r = A.rnd.uniform(-3.0, -0.2), A.rnd.uniform(6, 80)
    x, y = 56 + math.cos(a) * r, 280 + math.sin(a) * r * 0.9
    A.paint(A.line_mask([(x, y), (x - math.cos(a) * 3, y - math.sin(a) * 3)], 1.2, 0.4), LAVA[3] if A.rnd.random() < 0.6 else LAVA[4])
rimlight(A, -2.6, 0, '#ffa040', 0.7)
A.save(sys.argv[2], colors=110)
