"""Mercenário Kade (v2): a scarred mercenary raising an energy blade in a rainy neon alley."""
import sys, math
sys.path.insert(0, sys.argv[1])
from hd import *

A = Art(seed=41)
C = hexc
L = (1, -0.3)   # the blade's pink light from the right
PINK, CYAN = C('#ff3aa8'), C('#3ae8ff')

# ---------------------------------------------------------------- neon alley at night
A.vgrad(['#06040e', '#0c0818', '#160c26', '#1e1030', '#140a22'], 0, H)
A.glow(128, 140, 120, PINK, 0.3)
for side in (0, 1):
    x0, x1 = (0, 56) if side == 0 else (200, 256)
    for k in range(8):
        y0 = 8 + k * 46
        A.paint(A.mask([(x0, y0), (x1, y0), (x1, y0 + 42), (x0, y0 + 42)]), C('#1a1226') if k % 2 else C('#150f20'))
        A.paint(A.line_mask([(x0, y0 + 42), (x1, y0 + 42)], 1.2), C('#2a1e38'))
    px_ = 50 if side == 0 else 206
    A.paint(A.mask([(px_, 0), (px_ + 4, 0), (px_ + 4, H), (px_, H)]), C('#2a2034'))
    A.paint(A.line_mask([(px_, 0), (px_, H)], 0.8), C('#40324e'))
def neon(x0, y0, x1, y1, col):
    A.glow((x0 + x1) / 2, (y0 + y1) / 2, max(x1 - x0, y1 - y0) * 1.2, col, 0.5)
    for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        A.paint(A.line_mask([a, b], 1.6), col)
neon(8, 60, 40, 104, PINK)
A.paint(A.mask(ellipse_pts(24, 82, 8, 8)) - A.mask(ellipse_pts(24, 82, 5, 5)), C('#ff8ad0'))
neon(212, 44, 244, 68, CYAN)
for k in range(3):
    A.paint(A.line_mask([(219 + k * 9, 50), (223 + k * 9, 62)], 1.4), C('#a0f8ff'))
neon(216, 160, 240, 208, C('#c06aff'))
A.paint(A.mask([(228, 168), (236, 184), (228, 200), (220, 184)]), C('#e8c8ff'))
# far end of the alley glowing
A.paint(A.mask([(60, 80), (196, 80), (196, 240), (60, 240)]), C('#2a0e2e'))
A.glow(128, 120, 70, C('#ff4ab0'), 0.45)
for k in range(6):
    A.paint(A.mask([(78 + k * 18, 120), (86 + k * 18, 120), (86 + k * 18, 140), (78 + k * 18, 140)]), C('#ff7ac8') if k % 2 else C('#7a2a6a'))
# wet ground with reflections
A.vgrad(['#1a0e22', '#120a1a', '#0a0612'], 280, H)
for k in range(120):
    y = A.rnd.uniform(282, H); x = A.rnd.uniform(0, W); ln = A.rnd.uniform(3, 16)
    A.paint(A.line_mask([(x, y), (x + ln, y)], 0.8), A.rnd.choice([PINK, CYAN, C('#c06aff')]), alpha=0.4)

# ---------------------------------------------------------------- Kade
skin = dict(base=C('#c08a68'), shadow=C('#8a5a44'), light=C('#e8b898'), deep=C('#5a3426'))
leather = dict(base=C('#2c2626'), shadow=C('#161214'), light=C('#4e4442'), deep=C('#0a0808'))
cloth = dict(base=C('#383844'), shadow=C('#22222c'), light=C('#565664'))
hair = dict(base=C('#2a1e1c'), shadow=C('#140c0c'), light=C('#4a3630'), deep=C('#080404'))
steel = dict(base=C('#6a6a7a'), shadow=C('#3a3a48'), light=C('#a8a8bc'))

# long coat with a high flared collar
coat = A.mask(smooth([(10, H + 6), (18, 268), (44, 230), (96, 210), (160, 210), (206, 226), (232, 262), (244, H + 6)], n=8))
A.shade(coat, **leather, L=L, s=12, h=3, ds=26)
A.shade(A.mask(path((108, 214), (150, 214), (146, H), (112, H))), **cloth, L=L, s=3, h=1.5)
for y in range(244, H, 22):
    A.paint(A.line_mask([(110, y), (148, y + 6)], 2.4), leather['deep'])
    A.shade(A.mask([(124, y), (132, y), (132, y + 5), (124, y + 5)]), **steel, L=L, s=1, h=0.6)
A.shade(A.mask(path((100, 210), (70, 184), (82, 240))), leather['light'], leather['base'], None, L=L, s=2)
A.shade(A.mask(path((156, 210), (188, 180), (176, 238))), leather['light'], leather['base'], C('#6e605c'), L=L, s=2)
# scratched shoulder pad
pad = A.ell(56, 250, 30, 18, rot=-0.2)
A.shade(pad, **steel, L=L, s=4, h=2)
for k in range(3):
    A.paint(A.line_mask([(38 + k * 11, 244), (46 + k * 11, 256)], 1.2), steel['shadow'])
# arm raising the blade across the frame
upper = A.line_mask([(196, 250), (224, 214)], 26, 22)
A.shade(upper, **leather, L=L, s=5, h=2)
fore = A.line_mask([(224, 214), (194, 178)], 22, 18)
A.shade(fore, **leather, L=L, s=4, h=2)
A.shade(A.ell(224, 214, 12, 12), **leather, L=L, s=4, h=2)
A.paint(A.line_mask([(186, 186), (204, 172)], 3), steel['base'])
# the energy blade from the fist up to the top-left
A.glow(120, 90, 120, PINK, 0.25)
for (w, col) in ((9, PINK), (5, C('#ff9ad8')), (2, C('#ffffff'))):
    A.paint(A.line_mask([(182, 160), (66, 14)], w, w * 0.6), col)
A.shade(A.mask([(176, 152), (196, 166), (192, 172), (172, 158)]), **steel, L=L, s=1.5, h=0.8)
fist(A, 188, 172, dict(base=C('#3a3a46'), shadow=C('#1e1e28'), light=C('#5e5e70'), deep=C('#0c0c12')), L, size=1.25, ang=-0.65, thumb_side=1)
# neck
A.shade(A.mask(path((108, 188), (150, 188), (152, 214), (106, 214))), **skin, L=L, s=6, h=1.5)
# head, rugged three-quarter view
face = A.mask(smooth([(100, 128), (128, 112), (158, 120), (166, 146), (164, 174), (154, 196), (132, 206), (112, 198), (102, 178), (98, 152)], n=10))
A.shade(face, **skin, L=L, s=7, h=2.5, ds=16)
jaw_shadow = face * (A.Y > 182) * (1 - A.shift(face, 0, -5))
A.paint(face * (A.Y > 180), skin['shadow'], alpha=0.35)
for _ in range(60):   # stubble
    x, y = A.rnd.uniform(106, 160), A.rnd.uniform(182, 204)
    A.paint(A.ell(x, y, 0.6, 0.6) * face, skin['deep'])
A.shade(A.ell(100, 160, 6, 10), **skin, L=L, s=2.5, h=1)   # ear
# messy spiky hair
hb = A.mask(smooth([(94, 150), (96, 112), (118, 92), (150, 92), (170, 112), (170, 146), (160, 128), (128, 120), (104, 132)], n=8))
A.shade(hb, **hair, L=L, s=4, h=2, ds=9)
for k in range(10):
    x0 = 96 + k * 8
    spike = A.line_mask(smooth([(x0, 118), (x0 - 4 + A.rnd.uniform(-3, 3), 98), (x0 - 8 + A.rnd.uniform(-4, 4), 78 + A.rnd.uniform(-6, 6))], closed=False), 10, 1.5)
    A.shade(spike, **hair, L=L, s=2, h=1.2)
# goggles pushed up on the forehead
A.paint(A.line_mask(smooth([(96, 128), (130, 122), (168, 128)], closed=False), 4.5), leather['base'])
for gx in (118, 146):
    g = A.ell(gx, 122, 11, 9)
    A.shade(g, C('#8a8a9a'), C('#4a4a5a'), C('#c8c8d8'), L=L, s=2, h=1)
    lens = A.ell(gx, 122, 8, 6.5)
    A.shade(lens, C('#2a8ab8'), C('#14486a'), C('#9ae8ff'), L=(-1, -1), s=2, h=1.5)
    A.paint(A.line_mask([(gx - 3, 119), (gx + 1, 125)], 1.4), C('#ffffff'), alpha=0.8)
# narrow, determined eyes and a smirk
anime_eye(A, 118, 158, '#c8a040', w=8, h=5, look=-1, lash='#1a0e0c', half=True)
anime_eye(A, 148, 157, '#c8a040', w=8.5, h=5, look=-1, lash='#1a0e0c', half=True)
for (ex, tilt) in ((118, 2), (148, -2)):
    A.paint(A.line_mask([(ex - 9, 148 + tilt), (ex + 9, 148 - tilt)], 2.6), hair['deep'])
A.paint(A.line_mask([(150, 140), (158, 172)], 1.6), C('#e88080'))   # scar
A.paint(A.line_mask(smooth([(134, 162), (132, 176), (136, 180)], closed=False), 1.4), skin['deep'])
A.paint(A.line_mask(smooth([(122, 190), (134, 192), (146, 186)], closed=False), 1.8), C('#4a1a18'))
# rain over everything
for _ in range(260):
    x, y = A.rnd.uniform(-20, W), A.rnd.uniform(0, H); ln = A.rnd.uniform(6, 12)
    A.paint(A.line_mask([(x, y), (x + ln * 0.35, y + ln)], 0.6), C('#b8a8e0'), alpha=0.35)
rimlight(A, 2.4, -0.6, '#ff4ab0', 0.65)
rimlight(A, -2.0, 0, '#3ae8ff', 0.35)
A.save(sys.argv[2], colors=110)
