"""Recruta Ossari (v2): a young hive soldier sprinting along the mine rails with a lantern, an ore cart behind."""
import sys, math
sys.path.insert(0, sys.argv[1])
from sp2 import *

A = Art(seed=151)
C = hexc
L = (1, -0.8)
ch = chitin(0.0)
steel = dict(base=C('#5e5e48'), shadow=C('#3a3a2a'), light=C('#8a8a6a'), deep=C('#1e1e14'))
A.vgrad(['#0a0604', '#140c06', '#22140a', '#30200e', '#1c1008'], 0, H)
arch = A.mask(ellipse_pts(170, 150, 36, 50)) * (A.Y < 180)
A.paint(arch, C('#3a2410'))
A.rgrad(170, 160, 50, C('#fff0c0'), C('#ffb050'), A.mask(ellipse_pts(170, 156, 26, 38)) * (A.Y < 180))
A.glow(170, 160, 80, C('#ffb050'), 0.5)
for k in range(5):
    x = 8 + k * 16; y0 = 40 + k * 20
    for xx in (x, 248 - x):
        A.paint(A.mask([(xx, y0), (xx + 6, y0), (xx + 6, H), (xx, H)]), C('#3a2414'))
    A.paint(A.line_mask([(x, y0), (254 - x, y0 + 8)], 4), C('#3a2414'))
A.vgrad(['#2a1a0e', '#1e1208', '#140c06'], 190, H)
for sx in (-1, 1):
    A.paint(A.line_mask([(170 + sx * 8, 184), (170 + sx * 100 - 60, H)], 2.0), C('#b0b0bc'))
for k in range(12):
    t = (k / 11) ** 1.6; y = 186 + t * 172; w = 12 + t * 92; xm = 170 - t * 60
    A.paint(A.line_mask([(xm - w, y), (xm + w, y)], 2.6), C('#4a2e18'))
cart = A.mask(smooth([(168, 210), (246, 200), (238, 258), (180, 262)], n=4))
A.shade(cart, C('#4a4a58'), C('#2e2e38'), C('#6a6a7a'), L=L, s=4, h=1.5, char=False)
for (x, y, c) in ((186, 202, '#5affc8'), (202, 196, '#ffd060'), (218, 198, '#ff6ad0'), (232, 194, '#5ad8ff'), (198, 190, '#ffd060')):
    col = C(c)
    A.shade(A.ell(x, y, 8, 7), col, col * 0.55, np.minimum(col * 1.4, 1), L=L, s=2, h=1, char=False)
    A.glow(x, y, 14, col, 0.3)
for wx in (190, 228):
    A.shade(A.ell(wx, 264, 8, 8), C('#2e2e38'), C('#1a1a22'), C('#6a6a7a'), L=L, s=2, h=1, char=False)
# ---------------------------------------------------------------- the recruit, running
cx = 92
for (pts, w) in (([(cx - 8, 282), (cx - 46, 314), (cx - 30, H)], 10), ([(cx + 14, 282), (cx + 42, 306), (cx + 72, 312)], 10)):
    A.shade(A.line_mask(smooth(pts, closed=False), w, w * 0.75), **ch, L=L, s=3, h=1.4)
plates(A, cx + 4, 206, 288, 24, 16, ch, L, n=3)
A.shade(A.mask(smooth([(cx - 22, 214), (cx + 30, 210), (cx + 30, 240), (cx - 22, 244)], n=4)), **steel, L=L, s=3, h=1.5)
for (pts, w) in (([(cx - 22, 222), (cx - 52, 246), (cx - 58, 270)], 8), ([(cx - 18, 236), (cx - 46, 268)], 7),
                 ([(cx + 28, 222), (cx + 54, 204), (cx + 60, 180)], 8), ([(cx + 24, 240), (cx + 48, 252)], 7)):
    A.shade(A.line_mask(smooth(pts, closed=False), w, w * 0.8), **ch, L=L, s=2.5, h=1.2)
A.glow(cx + 62, 160, 70, C('#ffb050'), 0.7)
A.paint(A.line_mask([(cx + 62, 176), (cx + 62, 164)], 1.4), C('#3a3030'))
lant = A.mask([(cx + 50, 140), (cx + 74, 140), (cx + 74, 164), (cx + 50, 164)])
A.paint(lant, C('#ffcf70'), char=True)
A.paint(A.mask([(cx + 54, 144), (cx + 70, 144), (cx + 70, 160), (cx + 54, 160)]), C('#fff4c8'))
for x in (cx + 50, cx + 62, cx + 74):
    A.paint(A.line_mask([(x, 140), (x, 164)], 1.4), C('#4a3a2a'))
A.shade(A.mask([(cx + 48, 136), (cx + 76, 136), (cx + 76, 141), (cx + 48, 141)]), C('#5a4636'), C('#3a2a1a'), C('#7a6050'), L=L, s=1, h=0.6)
fist(A, cx + 62, 180, ch, L, size=1.0, ang=math.pi, thumb_side=1)
A.shade(A.ell(cx + 4, 198, 11, 8), **ch, L=L, s=2, h=1)
bug_head(A, cx + 6, 168, 1.55, ch, L, eye='#5ae080', look=4, ant=False)
for k in range(2):
    A.shade(A.line_mask(smooth([(cx - 2 + k * 8, 148), (cx - 18 + k * 6, 136), (cx - 40 + k * 4, 130 - k * 6)], closed=False), 3, 1.4), **ch, L=L, s=1, h=0.6)
helm = A.mask(smooth([(cx - 22, 152), (cx - 18, 136), (cx + 6, 128), (cx + 30, 136), (cx + 34, 152), (cx + 6, 148)], n=8))
A.shade(helm, **steel, L=L, s=3, h=1.5)
A.paint(A.line_mask(smooth([(cx - 22, 152), (cx + 6, 147), (cx + 34, 152)], closed=False), 1.6), steel['light'])
A.paint(A.ell(cx + 16, 136, 1.8, 1.4), steel['deep'])
for _ in range(20):
    y, x = A.rnd.uniform(140, 340), A.rnd.uniform(0, 40)
    A.paint(A.line_mask([(x, y), (x + A.rnd.uniform(8, 24), y)], 1.0), C('#5a3a1a'))
rimlight(A, 2.2, -1.6, '#ffd890', 0.6)
A.dots(30, (120, 80, 256, 240), ['#ffe0a0', '#ffffff'], r=(0.5, 1.1), cross=0.2)
A.save(sys.argv[2], colors=110)
