"""Capitão Doran (v2): a veteran harbour captain at sunset, gloved hand on his ember-core shield."""
import sys, math
sys.path.insert(0, sys.argv[1])
from hd import *

A = Art(seed=7)
C = hexc
L = (1, -0.6)          # the sun sets behind him on the right

# ---------------------------------------------------------------- sky and harbour
A.vgrad(['#160a34', '#2c1450', '#5a2468', '#a03c66', '#e2684e', '#ffa45e', '#ffd894'], 0, 214)
A.glow(196, 212, 120, C('#ff8a3a'), 0.55)
# sun on the horizon
A.paint(A.mask(ellipse_pts(196, 214, 30, 30)) * (A.Y < 214), C('#ffe9b0'))
A.paint(A.mask(ellipse_pts(196, 214, 22, 22)) * (A.Y < 214), C('#fff8e4'))
# stars
for _ in range(80):
    x, y = A.rnd.uniform(0, W), A.rnd.uniform(0, 120)
    A.paint(A.ell(x, y, 0.6, 0.6), C('#ffffff') if A.rnd.random() < 0.6 else C('#c8c0ff'), alpha=0.6 + A.rnd.random() * 0.4)
# moons
moon = A.ell(204, 58, 30, 30)
A.shade(moon, C('#e8dcf4'), C('#a08cc4'), C('#fff8ff'), L=(-0.7, -0.5), s=9, h=3, char=False, deep=C('#7a68a8'), ds=20)
for (x, y, r) in ((196, 50, 5), (214, 66, 4), (206, 74, 3), (190, 64, 2.5)):
    A.paint(A.ell(x, y, r, r) * moon, C('#b8a8d8'))
A.glow(204, 58, 60, C('#6a4aa0'), 0.25)
small = A.ell(44, 36, 9, 9)
A.shade(small, C('#7fe0d8'), C('#2a8a8a'), C('#e0fff8'), L=(0.6, -0.6), s=4, h=1.5, char=False)
# far city of Porto Âmbar: domes and needle towers
x = -4
while x < W:
    w = A.rnd.uniform(10, 24); h = A.rnd.uniform(14, 40)
    col = C('#2a1638') if A.rnd.random() < 0.5 else C('#3a1e48')
    A.paint(A.mask([(x, 214), (x, 214 - h), (x + w, 214 - h), (x + w, 214)]), col)
    if A.rnd.random() < 0.5:
        A.paint(A.ell(x + w / 2, 214 - h, w / 2, w / 2.4) * (A.Y < 214 - h), col)
    if A.rnd.random() < 0.35:
        A.paint(A.line_mask([(x + w / 2, 214 - h - 18), (x + w / 2, 214 - h)], 1.2), col)
        A.paint(A.ell(x + w / 2, 214 - h - 19, 1.2, 1.2), C('#ff6a8a'))
    for k in range(A.rnd.randint(1, 6)):
        wx = x + A.rnd.uniform(2, w - 2); wy = 214 - A.rnd.uniform(3, h - 3)
        A.paint(A.mask([(wx, wy), (wx + 1.6, wy), (wx + 1.6, wy + 2.2), (wx, wy + 2.2)]), C('#ffc060') if A.rnd.random() < 0.8 else C('#7fe0ff'))
    x += w + A.rnd.uniform(-4, 2)
# sea with reflections
A.vgrad(['#4a2448', '#2e1a40', '#1a1230', '#0e0a1e'], 214, H)
for k in range(140):
    y = A.rnd.uniform(216, H); spread = (y - 212) * 0.7 + 6
    x = 196 + A.rnd.uniform(-spread, spread); ln = A.rnd.uniform(3, 14)
    A.paint(A.line_mask([(x, y), (x + ln, y)], 0.9), C('#ffb070') if y < 250 else C('#c8604a'), alpha=max(0.15, 1 - (y - 214) / 150))
# a sail ship on the horizon (left)
ship = C('#1a0e26')
A.paint(A.mask(path((8, 212), (78, 212), (70, 224), (16, 224))), ship)
A.paint(A.mask(path((38, 210), ((38, 210), (60, 190), (66, 160), (40, 140)), (40, 210))), C('#2c1a3c'))
A.paint(A.mask(path((34, 210), ((34, 210), (14, 196), (12, 170), (34, 152)), (34, 210))), C('#24142f'))
A.paint(A.line_mask([(37, 132), (37, 214)], 1.6), ship)
for px_ in (22, 38, 54):
    A.paint(A.ell(px_, 218, 1.2, 1.2), C('#ffc060'))

# ---------------------------------------------------------------- the captain
navy = dict(base=C('#24395e'), shadow=C('#16243e'), light=C('#4a6c9c'), deep=C('#0c1426'))
gold = dict(base=C('#e0a032'), shadow=C('#9a6418'), light=C('#ffe08a'), deep=C('#5a3608'))
skin = dict(base=C('#d99a72'), shadow=C('#a86448'), light=C('#f6c8a0'), deep=C('#7a3e2c'))
beard = dict(base=C('#d8d2d4'), shadow=C('#9a92a0'), light=C('#ffffff'), deep=C('#6a6270'))
white = dict(base=C('#ece6e0'), shadow=C('#b0a8b4'), light=C('#ffffff'))

# coat: broad shoulders
coat = A.mask(smooth([(18, H + 6), (26, 282), (48, 250), (90, 232), (128, 226), (168, 228), (210, 240), (236, 266), (248, H + 6)], closed=True, n=8))
A.shade(coat, **navy, L=L, s=12, h=3, ds=26)
# lapels and shirt
shirt = A.mask(path((122, 232), (156, 232), (148, 300), (138, 312), (128, 300)))
A.shade(shirt, **white, L=L, s=3, h=1.5)
tie = A.mask(path((134, 238), (144, 238), (147, 284), (139, 296), (131, 284)))
A.shade(tie, C('#9a2028'), C('#5a0c14'), C('#d04a50'), L=L, s=3, h=1.5)
lap_l = A.mask(path((122, 232), (104, 244), (110, 270), (132, 312), (128, 300)))
A.shade(lap_l, navy['shadow'], navy['deep'], navy['base'], L=L, s=3, h=1.5)
lap_r = A.mask(path((156, 232), (176, 240), (172, 268), (144, 312), (148, 300)))
A.shade(lap_r, navy['base'], navy['shadow'], navy['light'], L=L, s=3, h=2)
# gold buttons
for k in range(3):
    for bx in (114, 166):
        b = A.ell(bx + (k * 2 if bx < 140 else -k * 2), 270 + k * 18, 3, 3)
        A.shade(b, **gold, L=L, s=1.2, h=0.8)
# medals
for i, (mc, rib) in enumerate(((C('#e0a032'), C('#c83a3a')), (C('#c8c8d8'), C('#3a8ac8')), (C('#e0a032'), C('#2a9a5a')))):
    mx = 180 + i * 9
    A.paint(A.mask([(mx, 262), (mx + 6, 262), (mx + 6, 272), (mx, 272)]), rib)
    A.shade(A.ell(mx + 3, 277, 3.4, 3.4), mc, mc * 0.6, np.minimum(mc * 1.4, 1), L=L, s=1.2, h=0.8)
# epaulettes with fringe
for (ex, ey, flip) in ((70, 250, -1), (204, 252, 1)):
    ep = A.ell(ex, ey, 26, 10, rot=flip * 0.18)
    A.shade(ep, **gold, L=L, s=3, h=1.5)
    for k in range(13):
        fx = ex - 22 + k * 3.6
        A.paint(A.line_mask([(fx, ey + 6), (fx + flip * 0.5, ey + 18 + (k % 2) * 2)], 1.6), gold['shadow'] if k % 2 else gold['base'], char=True)

# neck and high collar
neck = A.mask(path((116, 188), (162, 188), (164, 224), (114, 224)))
A.shade(neck, **skin, L=L, s=6, h=2)
collar = A.mask(path((104, 210), (130, 224), (148, 224), (174, 210), (180, 232), (152, 244), (126, 244), (98, 232)))
A.shade(collar, **navy, L=L, s=3, h=1.5)
A.paint(A.line_mask(smooth([(104, 212), (139, 226), (174, 212)], closed=False), 1.6), gold['base'])

# head
face = A.mask(smooth([(118, 120), (140, 114), (162, 120), (170, 140), (170, 164), (164, 184), (150, 198), (134, 200), (120, 190), (112, 170), (110, 146)], n=10))
A.shade(face, **skin, L=L, s=7, h=2.5, ds=16)
ear = A.ell(170, 162, 6, 9)
A.shade(ear, **skin, L=L, s=3, h=1.2)
A.paint(A.line_mask(smooth([(171, 156), (168, 162), (171, 168)], closed=False), 1.0), skin['shadow'])
# beard and moustache
bd = A.mask(smooth([(110, 160), (118, 176), (122, 198), (134, 216), (146, 216), (160, 204), (168, 182), (172, 164), (164, 178), (152, 186), (140, 188), (126, 184), (116, 172)], n=8))
A.shade(bd, **beard, L=L, s=5, h=2, ds=11)
for k in range(9):
    x0 = 120 + k * 5.5
    A.paint(A.line_mask(smooth([(x0, 190), (x0 + 1, 200), (x0 - 1 + (k % 3), 210)], closed=False), 0.8), beard['shadow'])
must = A.mask(smooth([(122, 182), (132, 176), (140, 179), (148, 176), (158, 182), (150, 186), (140, 184), (130, 186)], n=6))
A.shade(must, beard['light'], beard['shadow'], C('#ffffff'), L=L, s=2, h=1)
A.paint(A.line_mask([(134, 190), (146, 190)], 1.2), C('#6a3028'))   # mouth hint
# sideburns
for sx, x0 in ((-1, 112), (1, 166)):
    sb = A.mask(path((x0 - 3, 142), (x0 + 4, 142), (x0 + 5 * sx + 1, 172), (x0 - 2, 172)))
    A.shade(sb, **beard, L=L, s=2, h=1)
# nose (3/4 view, pointing left)
nose = A.mask(smooth([(140, 150), (142, 160), (138, 172), (132, 176), (130, 172), (134, 160)], n=6))
A.shade(nose, skin['base'], skin['shadow'], skin['light'], L=L, s=2.2, h=1.2)
A.paint(A.ell(134, 174, 1.6, 1.0), skin['deep'])
# eyes: steady, tired, a little wry
for (ex, ey, w) in ((124, 156, 7.5), (154, 155, 8.0)):
    eye = A.mask(smooth([(ex - w, ey), (ex - 2, ey - 3.4), (ex + w, ey - 0.5), (ex + 2, ey + 2.6)], n=6))
    A.paint(eye, C('#f4ece6'))
    A.paint(A.ell(ex - 1, ey - 0.4, 3.2, 3.2) * eye, C('#3a6a96'))
    A.paint(A.ell(ex - 1, ey - 0.4, 1.6, 1.8) * eye, C('#0c0c18'))
    A.paint(A.ell(ex - 2.2, ey - 1.8, 0.9, 0.9) * eye, C('#ffffff'))
    A.paint(A.line_mask(smooth([(ex - w - 1, ey + 0.4), (ex - 2, ey - 4.2), (ex + w + 0.5, ey - 1.2)], closed=False), 1.6), skin['deep'])
    A.paint(A.line_mask(smooth([(ex - w + 1, ey + 4.2), (ex + w - 2, ey + 3.6)], closed=False), 0.7), skin['shadow'])
    brow = A.mask(smooth([(ex - w - 2, ey - 6), (ex, ey - 11), (ex + w + 2, ey - 9), (ex + w, ey - 6.5), (ex, ey - 8), (ex - w, ey - 4)], n=5))
    A.shade(brow, beard['base'], beard['shadow'], C('#ffffff'), L=L, s=1.5, h=1)
# scar over the left brow and a frown line
A.paint(A.line_mask([(116, 140), (124, 160)], 1.4), C('#e8a890'))
A.paint(A.line_mask([(139, 140), (140, 147)], 0.9), skin['shadow'])
# captain's cap
crown = A.mask(smooth([(104, 128), (108, 108), (124, 94), (146, 92), (168, 100), (178, 116), (176, 130)], n=10))
A.shade(crown, **navy, L=L, s=6, h=2.5)
band = A.mask(path((104, 122), (176, 124), (176, 133), (104, 132)))
A.shade(band, **white, L=L, s=2, h=1)
A.paint(A.line_mask([(104, 133), (176, 134)], 1.6), gold['base'])
visor = A.mask(smooth([(100, 132), (140, 133), (172, 136), (160, 144), (128, 145), (102, 140)], n=8))
A.shade(visor, C('#14141e'), C('#06060c'), C('#3a3a50'), L=(0.4, -1), s=2, h=1.5)
badge = A.ell(140, 112, 8.5, 8.5)
A.shade(badge, **gold, L=L, s=2, h=1)
A.paint(A.ell(140, 112, 5.5, 5.5), navy['shadow'])
A.paint(A.line_mask([(140, 107), (140, 118)], 1.3), gold['light'])
A.paint(A.line_mask([(136, 109), (144, 109)], 1.2), gold['light'])
A.paint(A.line_mask(smooth([(135, 113), (140, 118), (145, 113)], closed=False), 1.2), gold['light'])

# ---------------------------------------------------------------- shield and the gloved hand gripping it
sx, sy, sr = 66, 304, 50
shield = A.ell(sx, sy, sr, sr)
bronze = dict(base=C('#b8742e'), shadow=C('#7a4418'), light=C('#f0b85e'), deep=C('#4a240c'))
A.shade(shield, **bronze, L=L, s=10, h=4, ds=22)
A.paint(A.mask(ellipse_pts(sx, sy, sr - 6, sr - 6)) - A.mask(ellipse_pts(sx, sy, sr - 9, sr - 9)), gold['light'])
for a in range(0, 360, 30):
    rx, ry = sx + math.cos(math.radians(a)) * (sr - 3.5), sy + math.sin(math.radians(a)) * (sr - 3.5)
    A.shade(A.ell(rx, ry, 1.8, 1.8), **gold, L=L, s=0.8, h=0.5)
A.glow(sx, sy, 46, C('#ff6a18'), 0.7)
core = A.ell(sx, sy, 15, 15)
A.paint(core, C('#c83a10'))
A.paint(A.ell(sx, sy, 11, 11), C('#ff7a1e'))
A.paint(A.ell(sx + 2, sy - 2, 6, 6), C('#ffc860'))
A.paint(A.ell(sx + 2, sy - 2, 2.6, 2.6), C('#fff4d0'))
for a in range(0, 360, 45):
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    A.paint(A.line_mask([(sx + ca * 17, sy + sa * 17), (sx + ca * 26, sy + sa * 26)], 2.2, 0.6), C('#ff9a40'))
# arm coming down behind the shield and the white glove over its rim
arm = A.line_mask(smooth([(58, 262), (78, 252), (98, 262)], closed=False), 26)
A.shade(arm * (1 - shield), **navy, L=L, s=6, h=2)
glove = dict(base=C('#eeeae4'), shadow=C('#aaa2b0'), light=C('#ffffff'), deep=C('#7a7280'))
palm = A.mask(smooth([(86, 248), (104, 246), (112, 256), (110, 268), (96, 272), (84, 264)], n=8))
A.shade(palm, **glove, L=L, s=3, h=1.5)
for k, (fx, fy) in enumerate(((88, 268), (95, 272), (102, 272), (108, 268))):
    finger = A.line_mask(smooth([(fx, fy - 8), (fx - 1, fy), (fx - 3, fy + 6)], closed=False), 6.2, 5.2)
    A.shade(finger, **glove, L=L, s=2.2, h=1.2)
    A.paint(A.ell(fx - 3, fy + 6, 2.2, 1.6), glove['shadow'])
thumb = A.line_mask(smooth([(112, 256), (120, 262), (122, 270)], closed=False), 6.5, 5)
A.shade(thumb, **glove, L=L, s=2.2, h=1.2)
A.paint(A.line_mask([(86, 254), (110, 252)], 1.4), C('#c8a050'))   # cuff trim

# ---------------------------------------------------------------- finishing light
rim = A.char * (1 - A.shift(A.char, 2.2, -1.4))
A.paint(rim, C('#ffc890'), alpha=0.55)
for _ in range(40):   # embers drifting up from the shield
    x, y = A.rnd.uniform(0, W), A.rnd.uniform(150, H)
    if A.char[int(y * SS) % (H * SS), int(x * SS) % (W * SS)] < 0.5:
        A.paint(A.ell(x, y, 0.9, 0.9), C('#ffb060') if A.rnd.random() < 0.6 else C('#ffe0a0'))
A.save(sys.argv[2], colors=110)
