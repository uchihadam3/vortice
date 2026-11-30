"""Medusa do Vazio (v2): a translucent violet jellyfish drifting through the void before an eclipse."""
import sys, math
sys.path.insert(0, sys.argv[1])
from sp2 import *
A = Art(seed=261); C = hexc
A.vgrad(['#020106', '#06030e', '#0a0618', '#0e0820', '#08041a', '#04020c'], 0, H)
sky_stars(A, 220, H, ('#ffffff', '#c8aaff', '#ffc8f0'))
A.glow(160, 92, 100, C('#7a3aff'), 0.5)
ring = A.mask(ellipse_pts(160, 92, 46, 46)) - A.mask(ellipse_pts(160, 92, 41, 41))
A.paint(ring, C('#e0c0ff'))
A.paint(A.ell(160, 92, 41, 41), C('#020106'))
A.paint(ring * (A.X > 186), C('#fff0ff'))
for _ in range(7):
    x, y = A.rnd.uniform(12, 244), A.rnd.uniform(200, 340)
    bell(A, x, y, 6, 6, '#6a4ab8', alpha=0.5, eyes=False, spots=2)
    tentacles(A, x, y + 2, 3, 16, 2.4, '#6a4ab8', sway=2, width=1.0, alpha=0.6)
A.char[:] = 0
cx = 112
tentacles(A, cx, 186, 11, 160, 6.6, '#c89aff', sway=14, width=2.6, phase=0.5)
tentacles(A, cx, 186, 5, 110, 10, '#ffb0f0', sway=10, width=2.4, phase=2.0)
for k in range(3):
    pts = [(cx - 8 + k * 8 + math.sin(t * 5 + k) * 10 * t, 182 + t * 90) for t in np.linspace(0, 1, 30)]
    A.shade(A.line_mask(pts, 7, 1.5), C('#9a6ae0'), C('#5a2aa8'), C('#f0d8ff'), L=(0.6, -1), s=1.5, h=0.8)
bell(A, cx, 168, 54, 46, '#b685ff', alpha=0.82, look=2)
A.glow(cx, 150, 56, C('#d0a0ff'), 0.4)
rimlight(A, 0, -2.2, '#ffffff', 0.35)
A.dots(40, (0, 0, 256, 358), ['#ffffff', '#e0c0ff'], r=(0.5, 1.1), cross=0.3)
A.save(sys.argv[2], colors=100)
