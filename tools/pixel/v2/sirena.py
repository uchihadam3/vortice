"""Sirena Vael (v2): a crystal dancer mid-twirl, silk ribbons flowing, mirror shards reflecting her."""
import sys, math
sys.path.insert(0, sys.argv[1])
from sp2 import *

A = Art(seed=71)
C = hexc
L = (0.8, -1)
tones = [C('#1e4a86'), C('#3e8ad0'), C('#72c8f4'), C('#b0e8ff'), C('#eefcff')]
cry = dict(base=tones[2], shadow=tones[1], light=tones[4], deep=tones[0])
silk = dict(base=C('#f06aac'), shadow=C('#a8326e'), light=C('#ffb4dc'), deep=C('#6a1440'))

A.vgrad(['#180828', '#2a0e44', '#3e1a62', '#2c2a72', '#1a2a5e', '#0e183a'], 0, H)
A.glow(128, 180, 130, C('#ff6ad0'), 0.22)
A.glow(128, 180, 90, C('#5ad8ff'), 0.18)
# crystal clusters of the cavern
def cluster(x, y, n, col, h):
    for k in range(n):
        ox = x + A.rnd.uniform(-18, 18); hh = A.rnd.uniform(h * 0.5, h); w = A.rnd.uniform(6, 12)
        lean = A.rnd.uniform(-0.35, 0.35)
        c = C(col)
        facet(A, [(ox - w, y), (ox + lean * hh, y - hh), (ox + w, y)], c, alpha=0.55, char=False, edge=mixc(c, C('#ffffff'), 0.5), ew=0.8)
        facet(A, [(ox + lean * hh, y - hh), (ox + w, y), (ox + 1, y)], mixc(c, C('#ffffff'), 0.4), alpha=0.35, char=False)
cluster(20, H, 7, '#ff7ad8', 120); cluster(236, H, 7, '#5ad8ff', 140)
cluster(60, H, 5, '#9a7aff', 60); cluster(196, H, 5, '#ff9ad8', 70)
for x in range(0, W, 16):
    hh = A.rnd.uniform(12, 44)
    facet(A, [(x, 0), (x + 8, hh), (x + 16, 0)], C('#6a4aaa'), alpha=0.5, char=False)
sky_stars(A, 40, 200, ('#ffe0f8', '#c8f0ff'))

# ---------------------------------------------------------------- Sirena
cx = 124
# silk ribbons sweeping around her in long arcs
def ribbon(pts, w0, w1):
    m = A.mask(stroke_pts(smooth(pts, closed=False, n=12), w0, w1))
    A.shade(m, **silk, L=L, s=3, h=1.5, ds=7)
    return m
ribbon([(cx - 6, 196), (cx + 40, 186), (cx + 86, 196), (cx + 100, 236), (cx + 70, 270), (cx + 30, 262)], 10, 3)
ribbon([(cx + 4, 200), (cx - 40, 214), (cx - 92, 240), (cx - 96, 290), (cx - 60, 320)], 14, 2)
ribbon([(cx, 210), (cx + 30, 250), (cx + 60, 300), (cx + 100, 330)], 9, 2)
# slender body and a skirt of crystal petals
torso = A.mask(smooth([(cx - 16, 196), (cx + 16, 196), (cx + 10, 222), (cx + 14, 244), (cx - 14, 244), (cx - 10, 222)], n=6))
A.shade(torso, **cry, L=L, s=4, h=2)
facet(A, [(cx - 16, 196), (cx, 214), (cx - 12, 244)], tones[1], alpha=0.5)
for k in range(9):
    a = -1.0 + k * 0.25
    p0 = (cx, 240)
    p1 = (cx + math.sin(a) * 62, 240 + math.cos(a) * 66)
    p2 = (cx + math.sin(a + 0.2) * 52, 240 + math.cos(a + 0.2) * 56)
    facet(A, [p0, p1, p2], tones[1 + k % 4], alpha=0.8, edge=tones[4], ew=0.7)
# legs in a dancer's pose under the petals
A.shade(A.line_mask(smooth([(cx - 6, 300), (cx - 12, 330), (cx - 8, H)], closed=False), 7, 4), **cry, L=L, s=2, h=1)
# arms: one arched above the head, one reaching out
upper = A.line_mask(smooth([(cx - 14, 200), (cx - 32, 170), (cx - 24, 132), (cx - 4, 112)], closed=False), 8, 5)
A.shade(upper, **cry, L=L, s=2.5, h=1.2)
out = A.line_mask(smooth([(cx + 14, 202), (cx + 46, 196), (cx + 78, 178), (cx + 96, 166)], closed=False), 8, 5)
A.shade(out, **cry, L=L, s=2.5, h=1.2)
hand(A, cx + 2, 112, -2.4, cry, L, size=0.8, grip=False)
hand(A, cx + 100, 164, 1.0, cry, L, size=0.8, grip=False)
# neck and head tilted back gracefully, a tiara of pink crystal
A.shade(A.line_mask([(cx, 176), (cx + 2, 198)], 9, 11), **cry, L=L, s=2, h=1)
for k in range(5):
    x = cx - 8 + k * 5
    facet(A, [(x - 3, 140), (x, 124 - (8 if k == 2 else (4 if k in (1, 3) else 0))), (x + 3, 140)], silk['light'], alpha=0.95, edge=silk['deep'], ew=0.7)
crystal_head(A, cx + 2, 160, 1.15, tones, eye='#ffe0f6', look=1.0, tilt=0.15)
# mirror shards around her, each holding a tiny reflection
for k in range(10):
    a = k / 10 * math.tau + 0.3
    x, y = cx + math.cos(a) * 96, 196 + math.sin(a) * 110
    if not (8 < x < 248 and 10 < y < 300):
        continue
    s = A.rnd.uniform(7, 11)
    pts = [(x, y - s * 1.5), (x + s, y - s * 0.2), (x + s * 0.4, y + s * 1.3), (x - s * 0.8, y + s * 0.4)]
    A.glow(x, y, s * 2.2, C('#ffc8f0'), 0.25)
    facet(A, pts, C('#d8ecff'), alpha=0.8, char=False, edge=C('#ffffff'), ew=0.9)
    A.paint(A.line_mask([(x - 1.5, y - 3), (x + 1.5, y + 3)], 1.6), C('#ff8ac8'))
    A.paint(A.ell(x, y - 4, 1.4, 1.4), C('#7fd8ff'))
rimlight(A, 1.6, -2.2, '#ffd8f4', 0.45)
A.dots(50, (0, 0, 256, 320), ['#ffffff', '#ffc8f0', '#bff4ff'], r=(0.5, 1.2), cross=0.35)
A.save(sys.argv[2], colors=110)
