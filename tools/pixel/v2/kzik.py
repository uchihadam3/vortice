"""Soldado Kz'ik (v2): a dark-chitin hive warrior lunging with a crescent blade, backlit by the hive's glowing core."""
import sys, math
sys.path.insert(0, sys.argv[1])
from sp2 import *

A = Art(seed=131)
C = hexc
L = (-0.6, -1)
ch = chitin(0.7)
A.rgrad(128, 120, 220, C('#ffd070'), C('#5a1e04'))
for k in range(7):
    r = 150 - k * 20
    col = mixc(C('#2a0e04'), C('#ffb040'), k / 8)
    arch = A.mask(ellipse_pts(128, 190, r * 0.9, r)) - A.mask(ellipse_pts(128, 190, r * 0.9 - 6, r - 6))
    A.paint(arch * (A.Y < 190), col)
    A.paint(A.mask([(128 - r * 0.9, 190), (128 - r * 0.9 + 6, 190), (128 - r * 0.9 + 6, H), (128 - r * 0.9, H)]), col)
    A.paint(A.mask([(128 + r * 0.9 - 6, 190), (128 + r * 0.9, 190), (128 + r * 0.9, H), (128 + r * 0.9 - 6, H)]), col)
A.glow(128, 130, 50, C('#fff0b0'), 0.6)
for _ in range(18):
    x, y = A.rnd.uniform(8, 248), A.rnd.uniform(10, 120); ln = A.rnd.uniform(8, 24)
    A.paint(A.line_mask([(x, y), (x, y + ln)], 1.6, 0.6), C('#c86a14'))
    A.paint(A.ell(x, y + ln + 1.5, 1.4, 1.8), C('#ffb040'))
# ---------------------------------------------------------------- the warrior
cx = 112
for (pts, w) in (([(cx - 10, 292), (cx - 44, 320), (cx - 60, H)], 11), ([(cx + 18, 292), (cx + 52, 310), (cx + 82, 344)], 11)):
    A.shade(A.line_mask(smooth(pts, closed=False), w, w * 0.75), **ch, L=L, s=3, h=1.4)
plates(A, cx + 4, 212, 300, 28, 18, ch, L, n=4)
armor = A.mask(smooth([(cx - 30, 210), (cx + 38, 206), (cx + 40, 246), (cx - 26, 252)], n=6))
A.shade(armor, C('#4a3020'), C('#2a1a10'), C('#7a5a3e'), L=L, s=3, h=1.5)
for k in range(5):
    A.paint(A.ell(cx - 18 + k * 13, 222, 1.6, 1.6), C('#e8c890'))
# rear arms holding a resin buckler
A.shade(A.line_mask(smooth([(cx - 28, 226), (cx - 54, 254), (cx - 64, 270)], closed=False), 9, 8), **ch, L=L, s=2.5, h=1.2)
buck = A.ell(cx - 70, 270, 24, 26)
A.shade(buck, C('#c8661a'), C('#7a3408'), C('#ffb850'), L=L, s=5, h=2, deep=C('#3a1404'), ds=12)
A.shade(A.ell(cx - 70, 270, 8, 8), C('#ffd070'), C('#c8861a'), C('#fff4c0'), L=L, s=2, h=1)
# front arms swinging a crescent blade overhead
for (pts, w) in (([(cx + 34, 214), (cx + 64, 192), (cx + 84, 156)], 9), ([(cx + 30, 232), (cx + 58, 214), (cx + 78, 170)], 8)):
    A.shade(A.line_mask(smooth(pts, closed=False), w, w * 0.8), **ch, L=L, s=2.5, h=1.2)
blade_out = [(cx + 84 + math.cos(a) * 86 - 40, 160 + math.sin(a) * 86 + 40) for a in np.linspace(-2.3, -0.45, 30)]
blade_in = [(cx + 84 + math.cos(a) * 70 - 34, 160 + math.sin(a) * 70 + 36) for a in np.linspace(-0.6, -2.15, 30)]
bm = A.mask(blade_out + blade_in)
A.shade(bm, C('#e8e2d4'), C('#9a9284'), C('#ffffff'), L=L, s=3, h=1.5, deep=C('#5a5248'), ds=7)
A.glow(cx + 70, 90, 60, C('#fff0c0'), 0.2)
fist(A, cx + 82, 162, ch, L, size=1.05, ang=-0.8, thumb_side=1)
# head: fierce, mandibles wide, crested helmet
A.shade(A.ell(cx + 6, 200, 12, 9), **ch, L=L, s=2, h=1)
bug_head(A, cx + 8, 166, 1.6, ch, L, eye='#ff8a1e', look=3)
crest = A.mask([(cx - 12, 148), (cx + 8, 112), (cx + 28, 148)])
A.shade(crest, C('#6a4a30'), C('#3a2414'), C('#9a7a58'), L=L, s=2, h=1)
A.paint(A.line_mask([(cx + 8, 112), (cx + 8, 146)], 1.2), C('#c8a880'))
for _ in range(18):
    y = A.rnd.uniform(140, 340); x = A.rnd.uniform(0, 26)
    A.paint(A.line_mask([(x, y), (x + A.rnd.uniform(10, 26), y)], 1.0), C('#5a2a0e'))
rimlight(A, -2.2, -2.2, '#ffe0a0', 0.75)
rimlight(A, 2.0, 0, '#ff9a40', 0.4)
A.dots(30, (0, 0, 256, 300), ['#ffc060', '#ff8a30'], r=(0.5, 1.1), cross=0.2)
A.save(sys.argv[2], colors=110)
