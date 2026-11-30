"""Lina, Aprendiz (v2): a young card apprentice lifting a glowing card on a lantern-lit street at blue hour."""
import sys, math
sys.path.insert(0, sys.argv[1])
from hd import *

A = Art(seed=21)
C = hexc
L = (1, -0.5)   # the card's light comes from the right

# ---------------------------------------------------------------- street at blue hour
A.vgrad(['#0c1432', '#16284e', '#28466e', '#4a6e90', '#8a98a8', '#e0aa88', '#f4c49a'], 0, 190)
for _ in range(90):
    x, y = A.rnd.uniform(0, W), A.rnd.uniform(0, 100)
    A.paint(A.ell(x, y, 0.6, 0.6), C('#ffffff'), alpha=A.rnd.uniform(0.4, 1))
moon = A.ell(58, 52, 22, 22)
A.shade(moon, C('#f0e6fa'), C('#9a90c4'), C('#ffffff'), L=(0.7, -0.4), s=7, h=2.5, char=False, deep=C('#6a6098'), ds=16)
A.glow(58, 52, 48, C('#4a5a9a'), 0.25)
A.shade(A.ell(176, 26, 6, 6), C('#8fe8e0'), C('#2a7a80'), C('#e0fff8'), L=(-0.6, -0.6), s=2.5, h=1, char=False)
# houses on both sides in perspective, onion domes, warm windows
def house(x0, x1, top, col, dome):
    A.paint(A.mask([(x0, top), (x1, top), (x1, 250), (x0, 250)]), col)
    roof = col * 0.75
    if dome:
        A.paint(A.ell((x0 + x1) / 2, top, (x1 - x0) / 2 + 2, (x1 - x0) / 2.4) * (A.Y < top), roof)
        A.paint(A.line_mask([((x0 + x1) / 2, top - (x1 - x0) / 2.4 - 10), ((x0 + x1) / 2, top - (x1 - x0) / 2.4)], 1.4), roof)
    else:
        A.paint(A.mask([(x0 - 3, top), (x1 + 3, top), ((x0 + x1) / 2, top - 16)]), roof)
    for k in range(5):
        wx = A.rnd.uniform(x0 + 4, x1 - 6); wy = A.rnd.uniform(top + 6, top + 40)
        A.paint(A.ell(wx, wy, 2.4, 3.4), C('#ffb860'))
        A.glow(wx, wy, 10, C('#ff9a40'), 0.25)
for (x0, x1, t, c, d) in ((0, 34, 108, '#1c1632', 1), (30, 62, 130, '#2a1e40', 0), (58, 86, 150, '#382a50', 1), (82, 104, 166, '#463660', 0)):
    house(x0, x1, t, C(c), d)
for (x0, x1, t, c, d) in ((222, 256, 100, '#241830', 0), (192, 226, 124, '#36243e', 1), (168, 196, 146, '#4a3250', 0), (150, 172, 164, '#5a3e5e', 1)):
    house(x0, x1, t, C(c), d)
A.vgrad(['#3a2a3a', '#2c2030', '#1e1628', '#140e1c'], 190, H)
for y in range(194, H, 6):
    for x in range(int((y // 6) % 2 * 6), W, 12):
        A.paint(A.ell(x, y, 5, 2.4), C('#4a3446'), alpha=0.5)
# strings of lanterns
for (ax, ay, bx, by) in ((0, 118, 256, 110), (20, 146, 236, 142)):
    pts = [(ax + (bx - ax) * t, ay + (by - ay) * t + math.sin(t * math.pi) * 16) for t in (i / 40 for i in range(41))]
    A.paint(A.line_mask(pts, 0.8), C('#2a1a24'))
    for k in range(1, 8):
        x, y = pts[k * 5]
        col = [C('#ffb050'), C('#ff7a60'), C('#80e0ff')][k % 3]
        A.glow(x, y + 4, 16, col, 0.4)
        A.shade(A.ell(x, y + 4, 3, 4.2), col, col * 0.6, np.minimum(col * 1.4, 1), L=(0, -1), s=1.4, h=0.8, char=False)
A.glow(128, 200, 80, C('#ff9a60'), 0.18)

# ---------------------------------------------------------------- Lina
skin = dict(base=C('#f2c19a'), shadow=C('#d08a6a'), light=C('#ffe2c8'), deep=C('#a05a44'))
hair = dict(base=C('#5a3426'), shadow=C('#3a1e18'), light=C('#8a5a3c'), deep=C('#22100e'))
jack = dict(base=C('#c8503a'), shadow=C('#8a2a22'), light=C('#f0805a'), deep=C('#5a1414'))
scarf = dict(base=C('#f0941e'), shadow=C('#b85a0e'), light=C('#ffd060'), deep=C('#7a3a08'))
shirt = dict(base=C('#e8e2ea'), shadow=C('#a8a0b4'), light=C('#ffffff'))

# ponytail behind
pony = A.line_mask(smooth([(92, 140), (76, 170), (72, 204), (80, 228)], closed=False), 22, 6)
A.shade(pony, **hair, L=L, s=5, h=2)
for k in range(4):
    A.paint(A.line_mask(smooth([(90 - k * 3, 146), (78 - k * 2, 178), (78, 214)], closed=False), 0.8), hair['shadow'])
# body and jacket
body = A.mask(smooth([(40, H + 6), (46, 290), (64, 254), (104, 236), (150, 236), (184, 250), (198, 280), (204, H + 6)], n=8))
A.shade(body, **jack, L=L, s=10, h=3, ds=22)
A.shade(A.mask(path((112, 238), (144, 238), (140, H), (116, H))), **shirt, L=L, s=3, h=1.5)
for (x0, y0, x1, y1) in ((70, 290, 82, H), (176, 280, 168, H), (100, 270, 96, 320)):
    A.paint(A.line_mask([(x0, y0), (x1, y1)], 1.2), jack['shadow'])
A.shade(A.mask(path((112, 238), (96, 250), (106, 280))), jack['light'], jack['base'], None, L=L, s=2)
A.shade(A.mask(path((144, 238), (160, 248), (150, 280))), jack['base'], jack['shadow'], jack['light'], L=L, s=2)
# satchel strap with a little card pouch
A.paint(A.line_mask([(62, 262), (156, H)], 4.5), C('#4a2e1c'))
A.paint(A.line_mask([(63, 261), (157, H - 1)], 1.2), C('#7a5234'))
# neck
A.shade(A.mask(path((112, 196), (140, 196), (142, 236), (110, 236))), **skin, L=L, s=5, h=1.5)
# scarf wrapped high, one end flowing over the shoulder
sc = A.mask(smooth([(94, 214), (128, 206), (162, 214), (168, 232), (130, 244), (90, 232)], n=8))
A.shade(sc, **scarf, L=L, s=4, h=2, ds=9)
for k in range(5):
    A.paint(A.line_mask([(100 + k * 14, 212), (98 + k * 14, 238)], 1.0), scarf['shadow'])
tail = A.mask(smooth([(98, 230), (114, 238), (106, 290), (92, 300), (86, 288)], n=8))
A.shade(tail, **scarf, L=L, s=3, h=1.5)
for k in range(4):
    A.paint(A.line_mask([(88 + k * 4, 294), (90 + k * 4, 304)], 1.6), scarf['shadow'])
# raised arm holding the card
arm = A.line_mask(smooth([(186, 262), (204, 222), (206, 184), (200, 160)], closed=False), 22, 15)
A.shade(arm, **jack, L=L, s=5, h=2)
A.shade(A.mask(path((192, 174), (210, 172), (212, 182), (194, 186))), **scarf, L=L, s=1.5, h=1)   # cuff
# the glowing card
card = [(186, 92), (222, 100), (212, 152), (176, 144)]
A.glow(199, 122, 70, C('#5ad0ff'), 0.55)
A.paint(A.mask(card), C('#1a2a4e'), char=True)
A.paint(A.mask([(189, 96), (218, 103), (209, 148), (179, 141)]), C('#3a72b8'))
A.paint(A.ell(199, 122, 9, 11, rot=0.2), C('#9ae8ff'))
A.paint(A.ell(199, 122, 4.5, 5.5, rot=0.2), C('#ffffff'))
for i in range(4):
    A.paint(A.line_mask([card[i], card[(i + 1) % 4]], 1.6), C('#ffd070'))
# hand holding the card: palm behind, fingers over the front edge, thumb on the side
A.shade(A.mask(smooth([(188, 146), (204, 142), (208, 156), (198, 166), (186, 162)], n=6)), **skin, L=L, s=2.5, h=1.2)
for k, (fx, fy) in enumerate(((184, 140), (190, 143), (196, 145))):
    f = A.line_mask(smooth([(fx + 4, fy + 12), (fx + 1, fy + 4), (fx, fy - 3)], closed=False), 5.4, 4.4)
    A.shade(f, **skin, L=L, s=1.8, h=1)
    A.paint(A.ell(fx, fy - 3, 1.6, 1.2), C('#ffd8c8'))   # fingernail
th = A.line_mask(smooth([(206, 154), (212, 146), (213, 138)], closed=False), 5.6, 4.4)
A.shade(th, **skin, L=L, s=1.8, h=1)

# head (big, expressive, anime proportions)
head = A.mask(smooth([(96, 124), (124, 108), (154, 118), (164, 146), (160, 176), (146, 196), (126, 204), (108, 196), (96, 176), (92, 150)], n=10))
A.shade(head, **skin, L=L, s=6, h=2.5)
# hair back mass and bangs
back = A.mask(smooth([(86, 150), (88, 118), (108, 96), (140, 92), (166, 108), (172, 140), (168, 170), (160, 140), (150, 118), (120, 116), (98, 132), (94, 172)], n=8))
A.shade(back, **hair, L=L, s=5, h=2.5, ds=10)
for (x0, y0, x1, y1, w) in ((100, 112, 98, 146, 14), (116, 104, 114, 140, 14), (132, 102, 134, 136, 13), (148, 106, 154, 140, 12), (160, 116, 166, 150, 9)):
    b = A.line_mask(smooth([(x0, y0), ((x0 + x1) / 2 + 2, (y0 + y1) / 2), (x1, y1)], closed=False), w, 1.5)
    A.shade(b, **hair, L=L, s=3, h=1.5)
A.paint(A.line_mask(smooth([(104, 104), (128, 96), (152, 104)], closed=False), 2.2), hair['light'])
# hair tie
A.shade(A.ell(92, 138, 6, 6), **scarf, L=L, s=2, h=1)
# eyes: big and hopeful, looking up at the card
for (ex, ey) in ((114, 160), (146, 160)):
    eye = A.mask(smooth([(ex - 10, ey + 1), (ex - 4, ey - 7), (ex + 6, ey - 7), (ex + 10, ey), (ex + 4, ey + 7), (ex - 5, ey + 7)], n=6))
    A.paint(eye, C('#ffffff'))
    A.paint(A.ell(ex + 2, ey - 1, 6, 7) * eye, C('#2a9a72'))
    A.paint(A.ell(ex + 2, ey + 1, 6, 4.5) * eye * (A.Y > ey + 1), C('#5ad0a0'))
    A.paint(A.ell(ex + 2.5, ey - 1, 3, 3.6) * eye, C('#0c1a14'))
    A.paint(A.ell(ex + 4.5, ey - 4, 1.8, 1.8) * eye, C('#ffffff'))
    A.paint(A.ell(ex - 0.5, ey + 2.5, 0.9, 0.9) * eye, C('#ffffff'))
    A.paint(A.line_mask(smooth([(ex - 11, ey + 1), (ex - 4, ey - 8), (ex + 7, ey - 8), (ex + 11, ey - 2)], closed=False), 2.4), C('#2a140e'))
    A.paint(A.line_mask([(ex + 11, ey - 2), (ex + 14, ey - 5)], 1.4), C('#2a140e'))
    A.paint(A.line_mask(smooth([(ex - 8, ey - 15), (ex + 1, ey - 18), (ex + 9, ey - 15)], closed=False), 2.0), hair['shadow'])
# nose, smile, blush, freckles
A.paint(A.line_mask([(131, 172), (133, 176)], 1.2), skin['shadow'])
A.paint(A.line_mask(smooth([(122, 186), (130, 190), (140, 186)], closed=False), 1.6), C('#a0403a'))
A.paint(A.mask(smooth([(124, 187), (130, 191), (137, 187), (130, 193)], n=4)), C('#d86a5a'))
for (bx, by) in ((104, 178), (154, 178)):
    A.paint(A.ell(bx, by, 6, 3), C('#f08a7a'), alpha=0.6)
for (fx, fy) in ((104, 172), (108, 175), (150, 172), (154, 175), (112, 176)):
    A.paint(A.ell(fx, fy, 0.8, 0.8), skin['deep'])

# ---------------------------------------------------------------- light from the card
rim = A.char * (1 - A.shift(A.char, 2.4, -1.0))
A.paint(rim, C('#9ae8ff'), alpha=0.6)
A.dots(36, (150, 60, 256, 200), ['#bff4ff', '#ffffff', '#ffd890'], r=(0.6, 1.3), cross=0.3)
A.save(sys.argv[2], colors=110)
