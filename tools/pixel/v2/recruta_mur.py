"""Recruta Murk (v2): a frog soldier pushing forward behind his shield in a thunderstorm."""
import sys, math
sys.path.insert(0, sys.argv[1])
from sp2 import *

A = Art(seed=201)
C = hexc
L = (-0.8, -1)
sk = frog('#5aa060')
slate = dict(base=C('#3a4c60'), shadow=C('#222e3c'), light=C('#62788e'), deep=C('#0e141c'))
A.vgrad(['#0c1420', '#142030', '#1c2c40', '#24384c', '#1a2a38', '#101c26'], 0, H)
pts = [(190, 0)]
for _ in range(9):
    pts.append((pts[-1][0] + A.rnd.uniform(-12, 12), pts[-1][1] + A.rnd.uniform(12, 20)))
A.glow(190, 60, 90, C('#8ab0e0'), 0.35)
A.paint(A.line_mask(pts, 2.4, 0.8), C('#e0f0ff'))
for x in range(0, W, 14):
    h = A.rnd.uniform(40, 60)
    A.paint(A.mask([(x, 210 - h), (x + 6, 200 - h), (x + 12, 210 - h), (x + 12, 220), (x, 220)]), C('#1a1610'))
A.vgrad(['#2a2418', '#1e1a12', '#14120c'], 220, H)
for _ in range(36):
    x, y = A.rnd.uniform(0, W), A.rnd.uniform(226, H)
    A.paint(A.ell(x, y, A.rnd.uniform(6, 16), 2.2), C('#4a5a6a'))
    A.paint(A.ell(x - 2, y - 0.6, 2.4, 0.8), C('#8aa0b8'))
# ---------------------------------------------------------------- the soldier
cx = 120
for (pts_, w) in (([(cx - 8, 282), (cx - 40, 320), (cx - 50, 350)], 14), ([(cx + 20, 282), (cx + 36, 320), (cx + 34, 352)], 14)):
    A.shade(A.line_mask(smooth(pts_, closed=False), w, w * 0.8), **sk, L=L, s=3, h=1.4)
body = A.ell(cx + 6, 248, 40, 40)
A.shade(body, **slate, L=L, s=7, h=3, ds=16)
for y in (232, 252, 272):
    A.paint(A.line_mask(smooth([(cx - 30, y), (cx + 6, y + 4), (cx + 42, y)], closed=False), 1.6), slate['deep'])
A.paint(A.line_mask([(cx + 44, 300), (cx + 92, 56)], 3.4), C('#5a4228'))
A.paint(A.line_mask([(cx + 45, 300), (cx + 93, 56)], 1.0), C('#8a6a40'))
A.shade(A.mask([(cx + 88, 58), (cx + 96, 32), (cx + 102, 60)]), C('#b8c8d8'), C('#6a7a8a'), C('#ffffff'), L=L, s=1.5, h=0.8)
A.shade(A.line_mask(smooth([(cx + 34, 226), (cx + 56, 210), (cx + 64, 200)], closed=False), 11, 9), **sk, L=L, s=2.5, h=1.2)
fist(A, cx + 68, 198, sk, L, size=1.1, ang=-1.3, thumb_side=1)
# big round shield up front, rain splashing off it
sh = A.ell(cx - 32, 244, 46, 48)
A.shade(sh, C('#3a5470'), C('#223446'), C('#6a8aa8'), L=L, s=8, h=3, deep=C('#121e2a'), ds=18)
A.paint(A.mask(ellipse_pts(cx - 32, 244, 46, 48)) - A.mask(ellipse_pts(cx - 32, 244, 42, 44)), C('#c8d8e8'))
A.shade(A.ell(cx - 32, 244, 11, 11), **slate, L=L, s=2, h=1)
for k in range(8):
    a = k / 8 * math.tau
    A.paint(A.line_mask([(cx - 32 + math.cos(a) * 16, 244 + math.sin(a) * 16), (cx - 32 + math.cos(a) * 28, 244 + math.sin(a) * 28)], 3, 1), C('#5aa060'))
for _ in range(30):
    a = A.rnd.uniform(-2.7, -0.4)
    x, y = cx - 32 + math.cos(a) * 48, 244 + math.sin(a) * 50
    A.paint(A.line_mask([(x, y), (x + math.cos(a) * 6, y + math.sin(a) * 6)], 1.0, 0.4), C('#c8e0ff'))
# head peeking over the shield, helmet dripping, determined
frog_head(A, cx + 14, 182, 1.55, sk, L, iris='#ffdc50', look=-3, mood='flat', lids=0.25)
helm = A.mask(smooth([(cx - 22, 162), (cx - 18, 146), (cx + 14, 136), (cx + 46, 146), (cx + 50, 162), (cx + 14, 158)], n=8))
A.shade(helm, **slate, L=L, s=3, h=1.5)
A.paint(A.line_mask(smooth([(cx - 22, 162), (cx + 14, 157), (cx + 50, 162)], closed=False), 1.8), slate['light'])
for k in range(5):
    A.paint(A.line_mask([(cx - 14 + k * 14, 163), (cx - 14 + k * 14, 170)], 1.4, 0.4), C('#9ab8d8'))
for _ in range(420):
    x, y = A.rnd.uniform(-30, W), A.rnd.uniform(0, H); ln = A.rnd.uniform(7, 14)
    A.paint(A.line_mask([(x, y), (x + ln * 0.45, y + ln)], 0.6), C('#a8c0e0'), alpha=0.4)
rimlight(A, -2.2, -2.2, '#c8e0ff', 0.5)
A.save(sys.argv[2], colors=110)
