"""Vidente Nhul (v2): a seer jellyfish with golden adornments gazing into an orb that shows a card."""
import sys, math
sys.path.insert(0, sys.argv[1])
from sp2 import *
A = Art(seed=271); C = hexc
gold = dict(base=C('#e0a838'), shadow=C('#a8701c'), light=C('#ffe080'), deep=C('#5a3a08'))
A.vgrad(['#0a0418', '#160828', '#240c3a', '#30104a', '#1e0a34', '#0c0420'], 0, H)
for (x, y, r, col) in ((40, 80, 90, '#ff6ad0'), (210, 60, 80, '#ffb050'), (170, 250, 110, '#9a5aff'), (40, 290, 70, '#5ad0ff')):
    A.glow(x, y, r, C(col), 0.3)
n = np.sin(A.X * 0.05) + np.cos(A.Y * 0.04) + np.sin((A.X + A.Y) * 0.03)
A.img = A.img + C('#ffc8f0') * (np.clip(n - 1.2, 0, 1) * 0.25)[..., None]
sky_stars(A, 170, H)
cx = 124
tentacles(A, cx, 150, 9, 110, 6.8, '#e0b0ff', sway=9, width=2.4, phase=1.0)
for sx in (-1, 1):
    pts = [(cx + sx * (20 + math.sin(t * 3.2) * 24), 146 + t * 82) for t in np.linspace(0, 1, 30)]
    A.shade(A.line_mask(pts, 6, 4), C('#a87ae8'), C('#6a3ab0'), C('#f8e8ff'), L=(0.4, -1), s=1.5, h=0.8)
A.glow(cx, 226, 64, C('#ffe0a0'), 0.65)
A.shade(A.ell(cx, 226, 26, 26), C('#a898e0'), C('#4a3a8a'), C('#ffffff'), L=(-0.6, -1), s=6, h=3, char=False)
A.paint(A.mask([(cx - 8, 212), (cx + 8, 212), (cx + 8, 240), (cx - 8, 240)]), C('#1c1230'))
A.paint(A.mask([(cx - 6, 214), (cx + 6, 214), (cx + 6, 238), (cx - 6, 238)]), C('#ffd060'))
A.paint(A.ell(cx, 226, 3, 5), C('#ff6ad0'))
A.paint(A.ell(cx - 12, 212, 3, 2), C('#ffffff'))
A.shade(A.ell(cx, 256, 18, 5), **gold, L=(0.4, -1), s=1.5, h=0.8)
bell(A, cx, 124, 48, 40, '#d0a0ff', alpha=0.84, eye='#ffdc8c')
for k in range(13):
    a = math.pi + 0.25 + k / 12 * (math.pi - 0.5)
    A.shade(A.ell(cx + math.cos(a) * 44, 128 + math.sin(a) * 36, 1.8, 1.8), **gold, L=(0.4, -1), s=0.6, h=0.3)
A.paint(A.line_mask([(cx - 46, 132), (cx + 46, 132)], 3), gold['base'])
for k in range(7):
    x = cx - 36 + k * 12
    A.paint(A.line_mask([(x, 134), (x, 144 + (k % 2) * 5)], 1.2), gold['light'])
    A.shade(A.ell(x, 146 + (k % 2) * 5, 2.4, 2.4), C('#c03aff'), C('#6a1a8a'), C('#ffb0ff'), L=(0.4, -1), s=0.8, h=0.4)
A.shade(A.ell(cx, 88, 5, 5), C('#3ad0e0'), C('#1a6a7a'), C('#e0ffff'), L=(0.4, -1), s=1.5, h=0.8)
halo = A.mask(ellipse_pts(cx, 76, 62, 12)) - A.mask(ellipse_pts(cx, 76, 58, 9))
A.glow(cx, 76, 70, C('#ffd870'), 0.25)
A.paint(halo * (1 - A.char), gold['light'])
rimlight(A, 0, -2.2, '#fff0ff', 0.35)
A.dots(36, (0, 0, 256, 358), ['#fff4c0', '#ffd0ff'], r=(0.5, 1.1), cross=0.35)
A.save(sys.argv[2], colors=110)
