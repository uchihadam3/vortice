"""Oráculo de Prisma (v2): a towering crystal oracle with a halo, cradling an orb of light in a temple of prisms."""
import sys, math
sys.path.insert(0, sys.argv[1])
from sp2 import *

A = Art(seed=61)
C = hexc
L = (0.6, -1)
tones = [C('#1e4e7e'), C('#4a96c8'), C('#80c8ec'), C('#b8e8fa'), C('#ecfcff')]
cry = dict(base=tones[2], shadow=tones[1], light=tones[4], deep=tones[0])

A.vgrad(['#060a1e', '#0c1634', '#16224c', '#1e2e60', '#16224c', '#0a1232'], 0, H)
# rainbow light falling from a high window
for i, col in enumerate(('#ff5a7a', '#ffa84a', '#fff05a', '#5aff9a', '#5ad8ff', '#9a7aff')):
    band = A.mask([(30 + i * 9, 0), (39 + i * 9, 0), (120 + i * 9, H), (111 + i * 9, H)])
    A.paint(band, C(col), alpha=0.16)
# crystal columns
for (x0, w, hh) in ((4, 26, 320), (226, 26, 300), (40, 14, 240), (202, 14, 250)):
    pts = [(x0, H), (x0, H - hh), (x0 + w / 2, H - hh - 20), (x0 + w, H - hh), (x0 + w, H)]
    facet(A, pts, C('#3aa8e0'), alpha=0.3, char=False, edge=C('#bff4ff'), ew=1.0)
    facet(A, [(x0 + w / 2, H - hh - 20), (x0 + w, H - hh), (x0 + w, H), (x0 + w / 2, H)], C('#bff4ff'), alpha=0.18, char=False)
# floating prism shards
for k in range(14):
    x, y, s = A.rnd.uniform(8, 248), A.rnd.uniform(16, 240), A.rnd.uniform(3, 7)
    if 70 < x < 186 and y < 170:
        continue
    col = C(A.rnd.choice(['#bff4ff', '#ffc0f0', '#fff0a0']))
    facet(A, [(x, y - s * 1.7), (x + s, y), (x, y + s * 1.7), (x - s, y)], col, alpha=0.6, char=False, edge=C('#ffffff'), ew=0.7)
sky_stars(A, 70, 200, ('#c8f0ff', '#ffffff'))
A.vgrad(['#1a3a6a', '#12284a', '#0a1830'], 300, H)
for x in range(0, W + 1, 12):
    A.paint(A.line_mask([(x, 300), (128 + (x - 128) * 1.8, H)], 0.8), C('#2a5a8a'))

# ---------------------------------------------------------------- the Oracle
cx = 128
robe = [C('#4a7a9a'), C('#8abcd8'), C('#c4e6f6'), C('#eafaff'), C('#ffffff')]
# a long robe of light, flaring out
facet(A, [(cx - 70, H), (cx - 44, 240), (cx - 18, 216), (cx + 18, 216), (cx + 44, 240), (cx + 70, H)], robe[1], alpha=0.92)
facet(A, [(cx - 44, 240), (cx - 18, 216), (cx - 6, 300), (cx - 52, H)], robe[0], alpha=0.65)
facet(A, [(cx + 44, 240), (cx + 18, 216), (cx + 10, 300), (cx + 58, H)], robe[3], alpha=0.65)
for k in range(5):
    x0 = cx - 50 + k * 25
    A.paint(A.line_mask([(x0 + (k - 2) * 4, 250), (x0 + (k - 2) * 12, H)], 1.0), robe[0], alpha=0.7)
# pointed crystal pauldrons
for sx in (-1, 1):
    facet(A, [(cx + sx * 70, 226), (cx + sx * 28, 206), (cx + sx * 24, 238), (cx + sx * 60, 252)], tones[3 if sx > 0 else 2], edge=tones[0])
    facet(A, [(cx + sx * 82, 212), (cx + sx * 70, 226), (cx + sx * 60, 252)], tones[4 if sx > 0 else 1], edge=tones[0])
# arms forward cupping the orb
for sx in (-1, 1):
    arm = A.line_mask(smooth([(cx + sx * 50, 244), (cx + sx * 40, 270), (cx + sx * 18, 284)], closed=False), 11, 8)
    A.shade(arm, **cry, L=L, s=3, h=1.5)
# the orb of light and the hands around it
A.glow(cx, 272, 70, C('#9ae8ff'), 0.85)
orb = A.ell(cx, 272, 18, 18)
A.shade(orb, C('#c8f6ff'), C('#5ad8ff'), C('#ffffff'), L=(-0.6, -1), s=4, h=2, char=False)
A.paint(A.ell(cx - 6, 264, 4, 3), C('#ffffff'))
for a in range(0, 360, 30):
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    A.paint(A.line_mask([(cx + ca * 22, 272 + sa * 22), (cx + ca * 32, 272 + sa * 32)], 1.4, 0.3), C('#e0fcff'))
for sx in (-1, 1):
    hand(A, cx + sx * 16, 292, -sx * 2.2, cry, L, size=1.05, grip=False)
# neck and head
facet(A, [(cx - 9, 178), (cx + 9, 178), (cx + 12, 214), (cx - 12, 214)], tones[2], edge=tones[0])
facet(A, [(cx, 178), (cx + 9, 178), (cx + 12, 214), (cx + 2, 214)], tones[4], alpha=0.6)
for k in range(7):   # a crown of crystal spires behind the head
    a = math.pi + 0.35 + k / 6 * (math.pi - 0.7)
    bx, by = cx + math.cos(a) * 20, 150 + math.sin(a) * 26
    tx, ty = cx + math.cos(a) * 44, 150 + math.sin(a) * 58
    facet(A, [(bx - 4, by), (tx, ty), (bx + 4, by)], tones[3 if k % 2 else 4], alpha=0.8, edge=tones[0], ew=0.8)
crystal_head(A, cx, 160, 1.55, tones, eye='#e8ffff')
A.shade(A.mask([(cx, 124), (cx + 5, 132), (cx, 140), (cx - 5, 132)]), C('#ff8ad8'), C('#a02a8a'), C('#ffe0f8'), L=L, s=1.5, h=0.8)
# a halo hovering behind the head
halo = A.mask(ellipse_pts(cx, 108, 44, 11)) - A.mask(ellipse_pts(cx, 108, 39, 8))
halo = halo * (1 - A.char)
A.glow(cx, 108, 60, C('#fff0a0'), 0.35)
A.paint(halo, C('#ffe27a'))
A.paint(halo * (A.Y < 106), C('#fff8d0'))
rimlight(A, 0, -2.2, '#ffffff', 0.45)
A.dots(46, (0, 0, 256, 300), ['#ffffff', '#bff4ff', '#ffe0f8'], r=(0.5, 1.2), cross=0.35)
A.save(sys.argv[2], colors=110)
