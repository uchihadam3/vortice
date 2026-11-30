"""Barão do Lodo (v2): a fat, smug frog baron lounging on a throne of roots in his glowing bog palace."""
import sys, math
sys.path.insert(0, sys.argv[1])
from sp2 import *

A = Art(seed=191)
C = hexc
L = (1, -0.8)
sk = frog('#2e6a3a')
cape = dict(base=C('#6a1a2a'), shadow=C('#3a0a14'), light=C('#9a3a4a'), deep=C('#1a0408'))
vest = dict(base=C('#3e2a5a'), shadow=C('#24183a'), light=C('#5e4a86'), deep=C('#100a1c'))
gold = dict(base=C('#d8a02a'), shadow=C('#9a6a14'), light=C('#ffd860'), deep=C('#5a3a0a'))
A.vgrad(['#060c06', '#0c180c', '#142414', '#1c301a', '#142412', '#0a140a'], 0, H)
for k in range(5):
    x0 = -20 + k * 66
    pts = [(x0 + t * 66, 120 - math.sin(t * math.pi) * 80) for t in np.linspace(0, 1, 30)]
    A.paint(A.line_mask(pts, 6), C('#24180e'))
    A.paint(A.line_mask(pts, 1.4), C('#4a3420'))
    A.paint(A.mask([(x0 - 4, 120), (x0 + 6, 120), (x0 + 6, H), (x0 - 4, H)]), C('#1e140c'))
for _ in range(22):
    x, y = A.rnd.uniform(0, W), A.rnd.uniform(140, 350)
    col = C(A.rnd.choice(['#7aff9a', '#5ad8ff', '#d0ff5a']))
    A.paint(A.line_mask([(x, y), (x, y + 6)], 1.6), C('#c8c0a0'))
    A.paint(A.ell(x, y, 5, 3) * (A.Y < y + 0.5), col)
    A.glow(x, y, 14, col, 0.4)
thr = A.mask(smooth([(28, H), (16, 160), (52, 100), (128, 80), (204, 100), (240, 160), (228, H)], n=10))
A.shade(thr, C('#3a2414'), C('#24160c'), C('#54361e'), L=L, s=10, h=3, char=False, deep=C('#140c06'), ds=24)
for k in range(11):
    a = math.pi + 0.15 + k / 10 * (math.pi - 0.3)
    A.paint(A.line_mask(smooth([(128, 260), (128 + math.cos(a) * 60, 260 + math.sin(a) * 100), (128 + math.cos(a) * 110, 260 + math.sin(a) * 180)], closed=False), 3, 1.4), C('#1a0e06'))
A.vgrad(['#1a2a14', '#12200e', '#0a1408'], 304, H)
# ---------------------------------------------------------------- the baron
cx = 124
cm = A.mask(smooth([(20, H + 8), (30, 226), (68, 200), (180, 200), (218, 226), (232, H + 8)], n=10))
A.shade(cm, **cape, L=L, s=10, h=3, ds=22)
for k in range(7):
    A.paint(A.line_mask(smooth([(44 + k * 28, 220), (38 + k * 30, 290), (34 + k * 32, H)], closed=False), 1.2), cape['shadow'])
A.paint(A.line_mask(smooth([(30, 226), (68, 200), (180, 200), (218, 226)], closed=False), 3), gold['base'])
belly = A.ell(cx, 282, 64, 62)
A.shade(belly, **sk, L=L, s=8, h=3, ds=18)
A.shade(A.ell(cx + 6, 290, 44, 44), mixc(sk['light'], C('#fff8d8'), 0.4), sk['light'], C('#fffff0'), L=L, s=4, h=2)
vm = A.mask(smooth([(cx - 38, 212), (cx + 40, 212), (cx + 30, 300), (cx - 26, 300)], n=6))
A.shade(vm, **vest, L=L, s=4, h=2)
for by in (230, 250, 270, 290):
    A.shade(A.ell(cx + 2, by, 3.2, 3.2), **gold, L=L, s=1.2, h=0.6)
for k in range(4):
    A.shade(A.ell(cx, 206 + k * 8, 14 - k * 2, 6), C('#e8e8e0'), C('#aaa8a0'), C('#ffffff'), L=L, s=2, h=1)
# arm on the belly with a jewelled ring, the other holding the staff
A.shade(A.line_mask(smooth([(cx - 62, 230), (cx - 54, 262), (cx - 30, 276)], closed=False), 16, 13), **sk, L=L, s=4, h=2)
hand(A, cx - 24, 278, 1.3, sk, L, size=1.3, grip=True)
A.shade(A.ell(cx - 22, 268, 3, 3), C('#ff4a6a'), C('#8a0a20'), C('#ffd0d8'), L=L, s=1, h=0.5)
A.paint(A.line_mask([(cx + 86, H), (cx + 92, 110)], 3.6), gold['shadow'])
A.paint(A.line_mask([(cx + 87, H), (cx + 93, 110)], 1.2), gold['light'])
A.glow(cx + 93, 100, 34, C('#7aff6a'), 0.6)
A.shade(A.ell(cx + 93, 100, 11, 11), C('#3ac03a'), C('#1a6a1a'), C('#d8ffd0'), L=L, s=3, h=1.5)
for a in range(0, 360, 60):
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    A.paint(A.line_mask([(cx + 93 + ca * 11, 100 + sa * 11), (cx + 93 + ca * 17, 100 + sa * 17)], 2.0, 0.6), gold['base'])
A.shade(A.line_mask(smooth([(cx + 62, 230), (cx + 80, 254), (cx + 86, 262)], closed=False), 16, 13), **sk, L=L, s=4, h=2)
fist(A, cx + 88, 262, sk, L, size=1.25, ang=-1.5, thumb_side=-1)
# head: double chin, smug heavy-lidded eyes
A.shade(A.ell(cx, 206, 30, 10), **sk, L=L, s=3, h=1.5)
frog_head(A, cx, 180, 2.0, sk, L, iris='#ffd23c', look=-2, mood='sly', lids=0.5)
# bicorne with gold trim and a plume
bic = A.mask(smooth([(cx - 52, 148), (cx - 16, 118), (cx + 20, 114), (cx + 56, 144), (cx, 134)], n=8))
A.shade(bic, C('#2a2238'), C('#140e20'), C('#4a3e60'), L=L, s=4, h=2)
A.paint(A.line_mask(smooth([(cx - 52, 148), (cx, 134), (cx + 56, 144)], closed=False), 2.2), gold['base'])
A.shade(A.ell(cx + 4, 128, 5, 5), **gold, L=L, s=1.5, h=0.8)
A.shade(A.line_mask(smooth([(cx + 8, 122), (cx + 28, 96), (cx + 44, 74)], closed=False), 7, 1.4), C('#6ab04a'), C('#3a6a2a'), C('#d8ffc0'), L=L, s=1.5, h=0.8)
rimlight(A, 2.4, -2.0, '#c8ff9a', 0.5)
A.dots(26, (0, 80, 256, 300), ['#c8ff9a', '#ffffff'], r=(0.5, 1.1), cross=0.2)
A.save(sys.argv[2], colors=110)
