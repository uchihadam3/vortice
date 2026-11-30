"""Diplomata Sora (v2): a serene diplomat in white robes presenting a sealed scroll in a sunny market of many species."""
import sys, math
sys.path.insert(0, sys.argv[1])
from hd import *

A = Art(seed=31)
C = hexc
L = (-1, -0.7)   # warm sun from the upper left

# ---------------------------------------------------------------- bright market day
A.vgrad(['#4a86c0', '#6aa2cc', '#a6c6d8', '#e6d6b8', '#f8deb2'], 0, 170)
A.shade(A.ell(200, 40, 22, 22), C('#f6f0fa'), C('#cac0dc'), C('#ffffff'), L=(-0.5, -0.4), s=6, h=2, char=False)
for k in range(7):
    cx0, cy0 = A.rnd.uniform(-10, 250), A.rnd.uniform(10, 80)
    for j in range(4):
        A.paint(A.ell(cx0 + j * 12, cy0 + (j % 2) * 4, 14, 7), C('#ffffff'), alpha=0.75)
for (x0, w, h, dome) in ((6, 16, 64, '#c88a5a'), (26, 12, 84, '#d09a6a'), (200, 20, 70, '#c88a5a'), (226, 14, 52, '#b87a4a'), (104, 12, 42, '#c88a5a')):
    A.paint(A.mask([(x0, 170 - h), (x0 + w, 170 - h), (x0 + w, 170), (x0, 170)]), C('#b8a094'))
    A.paint(A.mask([(x0, 170 - h), (x0 + 3, 170 - h), (x0 + 3, 170), (x0, 170)]), C('#dcc6b6'))
    A.paint(A.ell(x0 + w / 2, 170 - h, w / 2 + 2, 7) * (A.Y < 170 - h), C(dome))
A.vgrad(['#cda886', '#b48c6c', '#8e6a52', '#5c4234'], 170, H)
def awning(x0, x1, y0, c1, c2):
    for i, x in enumerate(np.arange(x0, x1, 8)):
        col = C(c1) if i % 2 == 0 else C(c2)
        A.paint(A.mask([(x, y0), (x + 8, y0), (x + 8, y0 + 16), (x + 4, y0 + 20), (x, y0 + 16)]), col)
    A.paint(A.line_mask([(x0, y0), (x1, y0)], 1.6), C(c1) * 0.5)
    for px_ in (x0 + 2, x1 - 3):
        A.paint(A.line_mask([(px_, y0 + 16), (px_, y0 + 70)], 3), C('#5a3a28'))
    A.paint(A.mask([(x0, y0 + 52), (x1, y0 + 52), (x1, y0 + 70), (x0, y0 + 70)]), C('#7a5038'))
    for k in range(10):
        fx = A.rnd.uniform(x0 + 4, x1 - 4)
        col = C(A.rnd.choice(['#e84a5a', '#7ae05a', '#5ac8f0', '#ffc040', '#c070f0']))
        A.shade(A.ell(fx, y0 + 48, 4, 3.6), col, col * 0.6, np.minimum(col * 1.4, 1), L=L, s=1.5, h=0.8, char=False)
awning(0, 62, 148, '#d0403a', '#f4e8d8')
awning(186, 256, 140, '#2a9a9a', '#f0c050')
awning(70, 116, 168, '#8a4ac0', '#f4e8d8')
# other species shopping, softened by distance
far = C('#9a7a72')
A.paint(A.ell(40, 238, 10, 11), far); A.paint(A.mask([(30, 244), (50, 244), (52, 290), (28, 290)]), far)   # Murk
A.paint(A.mask([(32, 222), (48, 222), (46, 228), (34, 228)]), far); A.paint(A.mask([(35, 206), (45, 206), (45, 224), (35, 224)]), far)
A.paint(A.mask([(206, 300), (214, 220), (222, 200), (230, 220), (238, 300)]), C('#a8c4d4'))                  # Vael
A.paint(A.mask([(218, 220), (222, 200), (226, 220)]), C('#e0f4ff'))
A.paint(A.ell(92, 214, 13, 10) * (A.Y < 218), C('#b896d0'))                                                # Nhul
for t in range(5):
    A.paint(A.line_mask(smooth([(82 + t * 5, 216), (80 + t * 5, 228), (83 + t * 5, 240)], closed=False), 1.2), C('#b896d0'))
A.glow(92, 212, 20, C('#f0d0ff'), 0.25)
A.glow(140, 120, 150, C('#fff0d0'), 0.12)

# ---------------------------------------------------------------- Sora
skin = dict(base=C('#8a5a3a'), shadow=C('#5e3622'), light=C('#b07c54'), deep=C('#3a1e12'))
robe = dict(base=C('#ece6da'), shadow=C('#b8aea0'), light=C('#ffffff'), deep=C('#8a8076'))
teal = dict(base=C('#24808a'), shadow=C('#145a62'), light=C('#4ab0b8'), deep=C('#0a383e'))
gold = dict(base=C('#e0a838'), shadow=C('#a8701c'), light=C('#ffe080'), deep=C('#6a4410'))

# cape behind, sweeping right
cape = A.mask(smooth([(54, 240), (200, 234), (238, 296), (246, H + 8), (30, H + 8), (38, 286)], n=8))
A.shade(cape, **teal, L=L, s=10, h=3, ds=22)
for k in range(6):
    A.paint(A.line_mask(smooth([(70 + k * 26, 260), (62 + k * 30, 310), (60 + k * 34, H)], closed=False), 1.4), teal['shadow'])
# robe body
robe_m = A.mask(smooth([(50, H + 6), (56, 280), (78, 238), (112, 218), (150, 218), (184, 238), (202, 280), (208, H + 6)], n=8))
A.shade(robe_m, **robe, L=L, s=8, h=3, ds=18)
for k in range(5):
    A.paint(A.line_mask(smooth([(86 + k * 22, 300), (84 + k * 22, 330), (88 + k * 22, H)], closed=False), 1.0), robe['shadow'])
# gold sash across the chest with teal studs
sash = A.mask(path((68, 270), (82, 256), (196, 336), (184, 350)))
A.shade(sash, **gold, L=L, s=2.5, h=1.2)
for k in range(6):
    A.shade(A.ell(84 + k * 19, 272 + k * 13, 2.4, 2.4), **teal, L=L, s=1, h=0.6)
# collar
col_m = A.mask(path((110, 216), (130, 240), (150, 216), (144, 208), (130, 226), (116, 208)))
A.shade(col_m, **gold, L=L, s=2, h=1)
# arms bringing the scroll forward
for (pts, w) in (([(70, 270), (78, 300), (100, 312)], 22), ([(190, 270), (186, 302), (162, 316)], 22)):
    A.shade(A.line_mask(smooth(pts, closed=False), w, 18), **robe, L=L, s=5, h=2)
# the scroll with a wax seal and ribbons
scroll = A.line_mask([(94, 314), (170, 322)], 15)
A.shade(scroll, C('#ece0c4'), C('#bca880'), C('#fff8e8'), L=L, s=3, h=1.5)
for (x, y) in ((92, 314), (172, 322)):
    A.shade(A.ell(x, y, 5, 10), C('#9a7040'), C('#6a4a2a'), C('#c89a5a'), L=L, s=2, h=1)
A.paint(A.line_mask(smooth([(132, 326), (128, 342), (124, 352)], closed=False), 2.4), C('#c8303a'))
A.paint(A.line_mask(smooth([(136, 326), (140, 342), (146, 350)], closed=False), 2.4), C('#a01a24'))
A.shade(A.ell(134, 320, 8, 8), C('#c8303a'), C('#7a1018'), C('#ff7a7a'), L=L, s=2.5, h=1.2)
A.paint(A.ell(134, 320, 3.5, 3.5), C('#7a1018'))
fist(A, 108, 316, skin, L, size=1.1, ang=0.1, thumb_side=-1)
fist(A, 158, 321, skin, L, size=1.1, ang=0.1, thumb_side=1)
# neck
A.shade(A.mask(path((114, 190), (148, 190), (150, 220), (112, 220))), **skin, L=L, s=5, h=1.5)
# head
face = A.mask(smooth([(102, 136), (130, 122), (158, 134), (164, 158), (158, 182), (144, 198), (128, 202), (112, 194), (102, 174), (100, 152)], n=10))
A.shade(face, **skin, L=L, s=6, h=2.5, ds=14)
# headwrap with gold band and an emerald jewel
wrap = A.mask(smooth([(96, 142), (98, 118), (112, 98), (132, 92), (154, 100), (166, 120), (166, 142), (148, 134), (130, 132), (112, 136)], n=10))
A.shade(wrap, **teal, L=L, s=5, h=2.5, ds=10)
for k in range(4):
    A.paint(A.line_mask(smooth([(104 + k * 6, 136), (112 + k * 10, 110), (128 + k * 8, 96)], closed=False), 1.2), teal['shadow'])
A.paint(A.line_mask(smooth([(97, 138), (130, 130), (166, 138)], closed=False), 3.4), gold['base'])
A.paint(A.line_mask(smooth([(97, 137), (130, 129), (166, 137)], closed=False), 1.0), gold['light'])
A.shade(A.mask([(130, 114), (138, 122), (130, 132), (122, 122)]), C('#1aa070'), C('#0a5a40'), C('#9af0c8'), L=L, s=2, h=1)
A.paint(A.ell(128, 118, 1.2, 1.2), C('#ffffff'))
# serene eyes, softly closed in a smile
for ex in (117, 145):
    A.paint(A.line_mask(smooth([(ex - 8, 164), (ex, 168), (ex + 8, 164)], closed=False), 2.2), C('#1a0a06'))
    A.paint(A.line_mask(smooth([(ex - 8, 165), (ex - 10, 163)], closed=False), 1.2), C('#1a0a06'))
    A.paint(A.line_mask(smooth([(ex - 8, 155), (ex, 152), (ex + 8, 155)], closed=False), 2.0), C('#140a08'))
# nose and lips
A.paint(A.line_mask(smooth([(131, 168), (128, 180), (132, 184)], closed=False), 1.4), skin['deep'])
A.paint(A.ell(134, 184, 2, 1.2), skin['deep'])
A.paint(A.mask(smooth([(122, 194), (131, 191), (140, 194), (131, 199)], n=4)), C('#6a2a28'))
A.paint(A.line_mask(smooth([(122, 194), (131, 196), (140, 194)], closed=False), 1.0), C('#3a1010'))
A.paint(A.line_mask([(126, 197), (134, 197)], 0.8), C('#a85a50'))
# gold hoop earrings
for ex in (102, 160):
    A.paint(A.mask(ellipse_pts(ex, 188, 4, 6)) - A.mask(ellipse_pts(ex, 188, 2.4, 4.2)), gold['base'])
    A.paint(A.ell(ex - 1, 183, 1, 1), gold['light'])
rimlight(A, -2.2, -1.6, '#fff4d8', 0.5)
A.dots(20, (0, 60, 256, 240), ['#fff8e0', '#ffe0a0'], r=(0.6, 1.1), cross=0.2)
A.save(sys.argv[2], colors=110)
