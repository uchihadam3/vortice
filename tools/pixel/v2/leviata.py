"""Leviatã Nhul (v2): a colossal crowned jellyfish rising from the abyss with a staff of starlight."""
import sys, math
sys.path.insert(0, sys.argv[1])
from sp2 import *
A = Art(seed=291); C = hexc
gold = dict(base=C('#e0a838'), shadow=C('#a8701c'), light=C('#ffe080'), deep=C('#5a3a08'))
A.vgrad(['#06021a', '#0a0428', '#120838', '#0a0428', '#040214', '#020108'], 0, H)
for k in range(5):
    x0 = 20 + k * 52
    A.paint(A.mask([(x0, 0), (x0 + 10, 0), (x0 + 90, H), (x0 + 80, H)]), C('#5a3aa8'), alpha=0.14)
sky_stars(A, 140, H, ('#c8aaff', '#ffffff'))
for k in range(26):
    x, y = 14 + k * 4.5 + A.rnd.uniform(-2, 2), 300 + math.sin(k * 0.6) * 8
    A.paint(A.ell(x, y, 2, 1), C('#5ad8ff'))
for (x, y) in ((214, 300), (232, 320)):
    bell(A, x, y, 6, 6, '#a07ae0', alpha=0.6, eyes=False, spots=2)
    tentacles(A, x, y + 2, 3, 14, 2.4, '#a07ae0', sway=2, width=1.0, alpha=0.6)
A.char[:] = 0
cx = 128
tentacles(A, cx, 186, 16, 180, 8.6, '#7a4ae0', sway=18, width=3.2, phase=0.2)
tentacles(A, cx, 186, 7, 180, 15, '#c06aff', sway=12, width=3.0, phase=1.4)
bell(A, cx, 150, 104, 82, '#5a2bb8', alpha=0.86, eye='#ffc878')
for k in range(3):
    x, y = cx - 36 + k * 36, 138 + (k % 2) * 12
    A.glow(x, y, 20, C('#ff8ad8'), 0.4)
    pts = [(x + math.cos(j * 0.7) * j * 0.9, y + math.sin(j * 0.7) * j * 0.55) for j in range(22)]
    A.paint(A.line_mask(pts, 1.0), C('#ffd0f0'))
for k in range(11):
    x = cx - 70 + k * 14
    h = 22 + (24 if k == 5 else (14 if k in (4, 6) else (6 if k in (3, 7) else 0)))
    y = 80 + abs(k - 5) * 4.6
    A.shade(A.mask([(x - 5, y + 4), (x, y - h), (x + 5, y + 4)]), **gold, L=(0.4, -1), s=1.5, h=0.8)
    A.glow(x, y - h, 9, C('#ffe0a0'), 0.35)
    A.paint(A.ell(x, y - h - 3, 1.4, 1.4), C('#ffffff'))
arc = [(cx + math.cos(a) * 92, 152 + math.sin(a) * 70) for a in np.linspace(math.pi + 0.35, 2 * math.pi - 0.35, 40)]
A.paint(A.line_mask(arc, 2.0), gold['base'])
pts = [(cx + 66 + t * 20, 186 + t * 40) for t in np.linspace(0, 1, 12)]
A.shade(A.line_mask(pts, 6, 5), C('#7a5ad0'), C('#4a2a9a'), C('#e8deff'), L=(0.4, -1), s=1.5, h=0.8)
A.paint(A.line_mask([(cx + 88, H), (cx + 100, 80)], 2.4), C('#d8c8ff'))
A.glow(cx + 101, 72, 44, C('#ffffff'), 0.6)
for a in range(0, 360, 45):
    r = 16 if a % 90 else 26
    A.paint(A.line_mask([(cx + 101, 72), (cx + 101 + math.cos(math.radians(a)) * r, 72 + math.sin(math.radians(a)) * r)], 1.6, 0.4), C('#ffffff'))
rimlight(A, 0, -2.2, '#e8d0ff', 0.4)
A.dots(50, (0, 0, 256, 358), ['#ffffff', '#d0b0ff'], r=(0.5, 1.1), cross=0.3)
A.save(sys.argv[2], colors=110)
