"""Recruta Humano (v2): a nervous young recruit lifting a lantern on a foggy night dock."""
import sys, math
sys.path.insert(0, sys.argv[1])
from hd import *

A = Art(seed=51)
C = hexc
L = (1, -0.8)   # the lantern is up on the right
LAMP = C('#ffc870')

# ---------------------------------------------------------------- foggy harbour at night
A.vgrad(['#0a0e1a', '#121a28', '#1c2834', '#2a3642', '#3a4448', '#2a3236'], 0, H)
A.shade(A.ell(56, 60, 18, 18), C('#dce0ec'), C('#8a92a8'), C('#ffffff'), L=(0.6, -0.3), s=5, h=2, char=False)
A.glow(56, 60, 50, C('#5a6a80'), 0.35)
for (x0, h) in ((140, 120), (196, 140), (226, 100)):
    A.paint(A.line_mask([(x0, 200 - h), (x0, 200)], 2.2), C('#2a3440'))
    A.paint(A.line_mask([(x0 - 20, 200 - h + 8), (x0 + 24, 200 - h)], 1.8), C('#2a3440'))
    A.paint(A.line_mask([(x0 + 24, 200 - h), (x0 + 24, 200 - h + 28)], 1.0), C('#2a3440'))
A.paint(A.mask([(0, 192), (W, 192), (W, 208), (0, 208)]), C('#1e2830'))
for _ in range(14):
    A.paint(A.ell(A.rnd.uniform(0, W), A.rnd.uniform(194, 204), 1, 1), C('#ffcf80'))
A.vgrad(['#18222a', '#121a22', '#0c1218'], 208, H)
for _ in range(80):
    y = A.rnd.uniform(210, H); x = A.rnd.uniform(0, W)
    A.paint(A.line_mask([(x, y), (x + A.rnd.uniform(4, 14), y)], 0.8), C('#2a3a44'))
def fog(y, k):
    m = np.clip(1 - np.abs(A.Y - y) / 14, 0, 1) * (0.6 + 0.4 * np.sin(A.X * 0.06 + y))
    A.img = A.img * (1 - m[..., None] * k) + C('#8a98a0') * (m[..., None] * k)
fog(196, 0.35); fog(240, 0.25)
# dock planks, mooring post with rope, crates
A.paint(A.mask([(0, 300), (W, 280), (W, H), (0, H)]), C('#2a1e18'))
for k in range(8):
    A.paint(A.line_mask([(0, 304 + k * 8), (W, 284 + k * 10)], 1.2), C('#1a120e'))
post = A.mask([(208, 236), (226, 236), (226, 300), (208, 300)])
A.shade(post, C('#4a3626'), C('#2a1c12'), C('#6a4e36'), L=L, s=4, h=1.5, char=False)
for k in range(5):
    A.paint(A.line_mask([(206, 246 + k * 6), (228, 250 + k * 6)], 1.8), C('#a08060'))
crate = A.mask([(8, 252), (52, 252), (52, 300), (8, 300)])
A.shade(crate, C('#5a3e28'), C('#3a2618'), C('#7a5a3c'), L=L, s=4, h=1.5, char=False)
A.paint(A.line_mask([(8, 252), (52, 300)], 1.6), C('#2a1c12')); A.paint(A.line_mask([(52, 252), (8, 300)], 1.6), C('#2a1c12'))

# ---------------------------------------------------------------- the recruit
skin = dict(base=C('#d8a07a'), shadow=C('#a86a4c'), light=C('#f4c8a2'), deep=C('#6a3a28'))
olive = dict(base=C('#5a6a30'), shadow=C('#38441c'), light=C('#82924a'), deep=C('#1e260e'))
helm = dict(base=C('#4e5e2e'), shadow=C('#2e3a18'), light=C('#7a8c48'), deep=C('#161e0a'))
brass = dict(base=C('#c8a050'), shadow=C('#8a6a28'), light=C('#f0d080'))

# uniform a little too big for him
body = A.mask(smooth([(26, H + 6), (34, 280), (58, 242), (100, 222), (150, 222), (186, 236), (206, 268), (214, H + 6)], n=8))
A.shade(body, **olive, L=L, s=10, h=3, ds=22)
A.paint(A.line_mask([(126, 226), (126, H)], 1.6), olive['deep'])
for by in range(244, H, 20):
    A.shade(A.ell(132, by, 2.6, 2.6), **brass, L=L, s=1, h=0.6)
A.shade(A.mask([(70, 268), (100, 268), (100, 286), (70, 286)]), **olive, L=L, s=2, h=1)
A.paint(A.line_mask([(70, 268), (100, 268)], 1.4), olive['light'])
A.paint(A.mask([(56, 256), (78, 256), (78, 262), (56, 262)]), C('#c83a3a'))
A.paint(A.mask([(30, 328), (214, 328), (214, 338), (30, 338)]), C('#3a2a18'))
A.shade(A.mask([(118, 326), (138, 326), (138, 340), (118, 340)]), **brass, L=L, s=1.5, h=0.8)
# collar
A.shade(A.mask(path((96, 222), (126, 236), (156, 222), (150, 212), (126, 226), (102, 212))), **olive, L=L, s=2, h=1)
# arm raising the lantern
upper = A.line_mask([(184, 250), (204, 210)], 24, 20)
A.shade(upper, **olive, L=L, s=5, h=2)
fore = A.line_mask([(204, 210), (204, 170)], 20, 17)
A.shade(fore, **olive, L=L, s=4, h=2)
A.shade(A.ell(204, 210, 11, 11), **olive, L=L, s=4, h=2)
# lantern hanging below the raised fist
A.glow(204, 128, 110, C('#ffb050'), 0.7)
A.paint(A.line_mask([(204, 150), (204, 106)], 1.4), C('#3a3030'))
cage = A.mask([(192, 102), (216, 102), (216, 132), (192, 132)])
A.paint(cage, C('#ffcf70'), char=True)
A.paint(A.mask([(196, 106), (212, 106), (212, 128), (196, 128)]), C('#fff4c8'))
A.paint(A.ell(204, 118, 4, 6), C('#ffffff'))
for x in (192, 204, 216):
    A.paint(A.line_mask([(x, 102), (x, 132)], 1.6), C('#4a3a2a'))
A.shade(A.mask(path((188, 98), (220, 98), (214, 92), (194, 92))), C('#5a4636'), C('#3a2a1a'), C('#7a6050'), L=L, s=1.2, h=0.6)
A.shade(A.mask([(190, 132), (218, 132), (218, 138), (190, 138)]), C('#5a4636'), C('#3a2a1a'), C('#7a6050'), L=L, s=1.2, h=0.6)
fist(A, 204, 160, skin, L, size=1.15, ang=math.pi, thumb_side=-1)
# neck
A.shade(A.mask(path((110, 190), (144, 190), (146, 222), (108, 222))), **skin, L=L, s=5, h=1.5)
# young face
face = A.mask(smooth([(98, 136), (126, 120), (154, 130), (160, 156), (156, 182), (142, 200), (124, 204), (108, 196), (98, 176), (96, 154)], n=10))
A.shade(face, **skin, L=L, s=6, h=2.5)
A.shade(A.ell(96, 164, 6, 9), **skin, L=L, s=2.5, h=1)
# helmet, a size too big, with a strap
helmet = A.mask(smooth([(86, 146), (90, 116), (108, 96), (134, 90), (160, 98), (174, 120), (176, 146), (128, 136)], n=10))
A.shade(helmet, **helm, L=L, s=5, h=2.5, ds=11)
A.paint(A.line_mask(smooth([(86, 146), (128, 138), (176, 146)], closed=False), 3.2), helm['deep'])
A.paint(A.line_mask(smooth([(88, 143), (128, 135), (174, 143)], closed=False), 1.2), helm['light'])
A.shade(A.mask([(122, 108), (138, 108), (138, 118), (122, 118)]), **brass, L=L, s=1.2, h=0.6)
for x0, x1 in ((98, 106), (156, 150)):
    A.paint(A.line_mask(smooth([(x0, 148), (x0 + (x1 - x0) * 0.3, 180), (x1, 200)], closed=False), 2.0), C('#3a2a18'))
# wide, nervous eyes glancing into the fog
anime_eye(A, 114, 164, '#3a7aa8', w=9, h=7.5, look=-2, lash='#2a1a10')
anime_eye(A, 144, 163, '#3a7aa8', w=9, h=7.5, look=-2, lash='#2a1a10')
for (ex, d) in ((114, 1), (144, -1)):
    A.paint(A.line_mask(smooth([(ex - 8, 150 + d), (ex, 147), (ex + 8, 150 - d)], closed=False), 1.6), C('#4a2e1a'))
A.paint(A.line_mask(smooth([(130, 172), (132, 180), (130, 182)], closed=False), 1.2), skin['deep'])
A.paint(A.ell(130, 192, 3.2, 2.4), C('#7a2a22'))
A.paint(A.ell(130, 193, 2, 1), C('#c85a50'))
for (bx, by) in ((104, 182), (156, 182)):
    A.paint(A.ell(bx, by, 5, 2.4), C('#f08a7a'), alpha=0.5)
sweat = A.mask(smooth([(162, 150), (166, 160), (162, 166), (158, 160)], n=4))
A.shade(sweat, C('#bfe8ff'), C('#7ab0d8'), C('#ffffff'), L=L, s=1, h=0.6)
fog(330, 0.3)
rimlight(A, 2.2, -2.0, '#ffd890', 0.6)
A.dots(26, (150, 60, 256, 220), ['#ffe0a0', '#fff4d0'], r=(0.6, 1.1), cross=0.15)
A.save(sys.argv[2], colors=110)
