"""Recruta Ossari: a young hive soldier running along the mine rails with a lantern, a loaded cart behind."""
import sys, math, random
sys.path.insert(0, sys.argv[1])
from art import *
from sp_oss import *

C = Canvas()
rnd = random.Random(151)
C.vgrad(0, H - 1, ramp('#0a0604', '#140c06', '#22140a', '#30200e', '#1c1008'))
# tunnel opening far away: a bright arch where the rails lead
C.ellipse(84, 70, 18, 24, hexc('#3a2410'), cond=lambda x, y, dx, dy: dy < 0.6)
C.ellipse(84, 72, 12, 18, hexc('#ffc870'), cond=lambda x, y, dx, dy: dy < 0.6)
C.glow(84, 72, 40, hexc('#ffb050'), 0.5)
# timber supports along the walls
for k in range(5):
    x = 4 + k * 8; y0 = 20 + k * 10
    C.rect(x, y0, x + 3, 179, hexc('#3a2414')); C.rect(128 - x - 3, y0, 128 - x, 179, hexc('#3a2414'))
    C.line(x, y0, 128 - x, y0 + 4, hexc('#3a2414'))
# rails in perspective converging to the arch
C.vgrad(96, H - 1, ramp('#2a1a0e', '#1e1208', '#140c06'))
for sx in (-1, 1):
    for y in range(92, H):
        t = (y - 92) / (H - 92)
        x = 84 + sx * (4 + t * 44) - t * 30
        C.set(x, y, hexc('#b0b0bc')); C.set(x + 1, y, hexc('#6a6a78'))
for k in range(12):
    t = (k / 11) ** 1.6
    y = 92 + t * 87
    w = 6 + t * 46
    xm = 84 - t * 30
    C.line(xm - w, y, xm + w, y, hexc('#4a2e18'))
# mine cart full of glowing ore behind on the right
cart = ramp('#1a1a20', '#2e2e38', '#4a4a58', '#6a6a7a', '#9a9aaa')
shade_poly(C, [(86, 104), (122, 100), (118, 128), (92, 130)], cart, (0.6, -0.5, 0.6), 0)
for (x, y, c) in ((94, 100, '#5affc8'), (102, 97, '#ffd060'), (110, 98, '#ff6ad0'), (116, 97, '#5ad8ff'), (98, 95, '#ffd060')):
    ball(C, x, y, 4, 3.5, [mix(hexc(c), (0, 0, 0), 0.5), hexc(c), mix(hexc(c), (255, 255, 255), 0.6)], (0.4, -0.6, 0.6), 0)
    C.glow(x, y, 7, hexc(c), 0.3)
for wx in (96, 114):
    C.ellipse(wx, 131, 4, 4, cart[1]); C.ellipse(wx, 131, 1.5, 1.5, cart[3])

L1 = 1
ch = chitin(0.0)
steel = ramp('#1a1a12', '#2e2e20', '#4a4a32', '#6a6a4a', '#9a9a70')
cx = 46
Lk = (-0.4, -0.6, 0.6)
# running legs
capsule(C, cx - 4, 140, cx - 22, 160, 5, 4, ch, Lk, L1)
capsule(C, cx - 22, 160, cx - 14, 176, 4, 3.5, ch, Lk, L1)
capsule(C, cx + 8, 140, cx + 20, 156, 5, 4, ch, Lk, L1)
capsule(C, cx + 20, 156, cx + 34, 160, 4, 3.5, ch, Lk, L1)
# thorax leaning forward with a little breastplate
plates(C, cx + 2, 104, 144, 12, 9, ch, L1, n=3, L=Lk)
shade_poly(C, [(cx - 12, 108), (cx + 14, 106), (cx + 14, 122), (cx - 12, 124)], steel, Lk, L1)
# arms: one swinging back, one holding the lantern out front
capsule(C, cx - 12, 112, cx - 28, 126, 4, 3.5, ch, Lk, L1)
capsule(C, cx - 10, 118, cx - 26, 138, 3.5, 3, ch, Lk, L1)
capsule(C, cx + 14, 112, cx + 28, 102, 4, 3.5, ch, Lk, L1)
capsule(C, cx + 12, 120, cx + 24, 126, 3.5, 3, ch, Lk, L1)
C.line(cx + 30, 100, cx + 30, 92, hexc('#3a3030'), L1)
C.rect(cx + 25, 82, cx + 35, 92, hexc('#ffd070'), 2)
C.rect(cx + 27, 84, cx + 33, 90, hexc('#fff4c0'), 2)
C.rect(cx + 24, 80, cx + 36, 82, hexc('#3a2a1a'), 2)
C.glow(cx + 30, 87, 32, hexc('#ffb050'), 0.7)
# head with a dented helmet, antennae streaming back with speed
bug_head(C, cx + 2, 88, 1.15, ch, L1, eye=(80, 220, 120), L=Lk, look=3, antennae=False)
for sx in (0, 1):
    capsule(C, cx - 2 + sx * 4, 78, cx - 20 + sx * 3, 70 - sx * 4, 1.3, 0.8, ch[1:5], Lk, L1)
ball(C, cx + 2, 76, 13, 7, steel, Lk, L1, cond=lambda x, y, dx, dy: dy < 0.45)
C.line(cx - 11, 79, cx + 15, 79, steel[4], L1)
C.set(cx + 8, 73, steel[0], L1); C.set(cx + 9, 73, steel[0], L1)   # dent
# speed lines and dust
for k in range(16):
    y = rnd.randint(70, 175); x = rnd.randint(0, 20)
    C.line(x, y, x + rnd.randint(4, 12), y, hexc('#5a3a1a'))
finish(C, (1, 2), rim_dir=(1, -1), rim_col=hexc('#ffd890'), rim_k=0.6, out_dark=(8, 4, 0), out_k=0.8)
sparkles(C, 20, (60, 40, 127, 130), [hexc('#ffe0a0'), hexc('#ffffff')], seed=5, cross=0.2)
vignette(C, 0.35)
save(C, sys.argv[2])
