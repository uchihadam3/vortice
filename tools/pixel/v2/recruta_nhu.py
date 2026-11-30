"""Recruta Nhul (v2): a small Nhul soldier in a too-big helmet holding a lantern on the glowing grid of the void."""
import sys, math
sys.path.insert(0, sys.argv[1])
from sp2 import *
A = Art(seed=301); C = hexc
steel = dict(base=C('#3a3a5a'), shadow=C('#24243a'), light=C('#5e5e86'), deep=C('#12121e'))
A.vgrad(['#04020c', '#080418', '#0e0626', '#140a34', '#0e0626', '#06030f'], 0, H)
sky_stars(A, 180, 220)
for k in range(-20, 21):
    A.paint(A.line_mask([(128 + k * 6, 220), (128 + k * 44, H)], 1.0), C('#5a2ab8'))
for j in range(11):
    t = (j / 10) ** 1.8
    A.paint(A.line_mask([(0, 220 + t * 138), (W, 220 + t * 138)], 1.0), C('#7a4ae0') if j % 2 else C('#5a2ab8'))
A.glow(128, 224, 140, C('#7a3aff'), 0.3)
for (x, y, s) in ((36, 180, 12), (208, 168, 16), (180, 200, 8)):
    A.paint(A.mask([(x, y - s), (x + s, y), (x, y + s), (x - s, y)]), C('#3a1a7a'))
    for a, b in (((x, y - s), (x + s, y)), ((x + s, y), (x, y + s))):
        A.paint(A.line_mask([a, b], 1.2), C('#a07aff'))
cx = 118
tentacles(A, cx, 214, 7, 80, 6, '#c0a0ff', sway=7, width=2.6, phase=0.6)
pts = [(cx + 34 + t * 36, 210 - math.sin(t * math.pi) * 20 - t * 36) for t in np.linspace(0, 1, 30)]
A.shade(A.line_mask(pts, 5.4, 4.2), C('#9a7ae0'), C('#6a4ab0'), C('#f0e8ff'), L=(0.6, -1), s=1.4, h=0.7)
lx, ly = pts[-1][0] + 3, pts[-1][1] + 12
A.glow(lx, ly + 8, 64, C('#ffc060'), 0.65)
A.paint(A.line_mask([(lx, ly - 10), (lx, ly - 2)], 1.4), C('#3a3a5a'))
A.paint(A.mask([(lx - 10, ly - 2), (lx + 10, ly - 2), (lx + 10, ly + 20), (lx - 10, ly + 20)]), C('#ffd870'), char=True)
A.paint(A.mask([(lx - 6, ly + 2), (lx + 6, ly + 2), (lx + 6, ly + 16), (lx - 6, ly + 16)]), C('#fff4c0'))
for x in (lx - 10, lx, lx + 10):
    A.paint(A.line_mask([(x, ly - 2), (x, ly + 20)], 1.4), C('#3a3a5a'))
A.shade(A.ell(cx - 44, 208, 16, 18), **steel, L=(0.6, -1), s=3, h=1.5)
A.paint(A.ell(cx - 44, 208, 6, 6), C('#c0a0ff'))
bell(A, cx, 184, 40, 34, '#a07ae0', alpha=0.86, look=3, eye='#ffffdc')
helm = A.mask(smooth([(cx - 36, 166), (cx - 32, 146), (cx, 134), (cx + 32, 146), (cx + 36, 166), (cx, 160)], n=8))
A.shade(helm, **steel, L=(0.6, -1), s=3, h=1.5)
A.paint(A.line_mask(smooth([(cx - 36, 166), (cx, 160), (cx + 36, 166)], closed=False), 1.8), steel['light'])
A.shade(A.mask([(cx - 5, 138), (cx + 5, 138), (cx + 5, 148), (cx - 5, 148)]), C('#ffd060'), C('#a88a30'), C('#fff4c0'), L=(0.6, -1), s=1, h=0.5)
A.paint(A.line_mask([(cx, 120), (cx, 134)], 1.6), steel['light'])
A.shade(A.ell(cx, 118, 4.4, 4.4), C('#ff6a8a'), C('#a02a4a'), C('#ffd0d8'), L=(0.6, -1), s=1.2, h=0.6)
rimlight(A, 2.0, -2.0, '#ffe0a0', 0.45)
A.dots(30, (0, 0, 256, 220), ['#ffffff', '#d0b0ff'], r=(0.5, 1.1), cross=0.3)
A.save(sys.argv[2], colors=100)
