"""Operária Tok: a small proud worker holding up a raw gem in a lamp-lit mine."""
import sys, math, random
sys.path.insert(0, sys.argv[1])
from art import *
from sp_oss import *

C = Canvas()
rnd = random.Random(121)
C.vgrad(0, H - 1, ramp('#0c0604', '#1a0e08', '#2a180e', '#3a2414', '#24160c'))
# mine tunnel: timber frames receding
for k, (w, y0, y1, col) in enumerate(((60, 30, 150, '#3a2414'), (44, 46, 132, '#4a2e18'), (30, 58, 118, '#5a3a20'))):
    c = hexc(col)
    C.rect(64 - w, y0, 64 - w + 5, y1, c); C.rect(64 + w - 5, y0, 64 + w, y1, c)
    C.rect(64 - w, y0, 64 + w, y0 + 5, c)
    C.line(64 - w, y0 + 5, 64 + w, y0 + 5, mix(c, (0, 0, 0), 0.4))
C.rect(40, 64, 88, 116, hexc('#0a0604'))
C.glow(64, 90, 22, hexc('#ff9a40'), 0.3)
# hanging lamps
for (x, y) in ((22, 44), (106, 44), (64, 70)):
    C.line(x, y - 10, x, y - 2, hexc('#2a1a10'))
    C.ellipse(x, y, 3, 3.6, hexc('#ffd070')); C.set(x, y - 1, hexc('#ffffff'))
    C.glow(x, y, 22, hexc('#ffa040'), 0.55)
# crystal veins in the rock
for (x, y, col) in ((8, 100, '#5ad8ff'), (118, 86, '#ff6ad0'), (12, 130, '#9aff6a'), (114, 128, '#5ad8ff')):
    c = hexc(col)
    for k in range(4):
        C.poly([(x + k * 2, y), (x + k * 2 + 1, y - 6 - k), (x + k * 2 + 2, y)], c)
    C.glow(x + 3, y - 3, 8, c, 0.4)
# rails on the floor
C.vgrad(140, H - 1, ramp('#2a1a10', '#1e120a', '#140c06'))
for k in range(-1, 2, 2):
    C.line(64 + k * 6, 120, 64 + k * 40, H, hexc('#8a8a90'))
for y in range(124, H, 6):
    w = 6 + (y - 120) * 0.9
    C.line(64 - w, y, 64 + w, y, hexc('#4a2e18'))

L1 = 1
ch = chitin(0.05)
cloth = ramp('#1a120c', '#2e2216', '#4a3a2a', '#6a5640', '#8a765a')
cx = 58
# stocky little body in work clothes
shade_poly(C, [(26, 179), (28, 152), (40, 140), (cx - 8, 134), (cx + 12, 134), (80, 140), (90, 152), (92, 179)], cloth, (0.6, -0.5, 0.6), L1)
C.line(cx + 2, 136, cx + 2, 179, cloth[0], L1)
C.rect(30, 162, 88, 166, hexc('#5a3a1a'), L1)
for k in range(4):
    ball(C, 38 + k * 13, 169, 3, 3, ramp('#3a2a1a', '#6a4a2a', '#9a7040'), (0.5, -0.5, 0.6), L1)
# backpack frame with a pickaxe sticking out
C.line(24, 86, 36, 150, hexc('#6a4a2a'), 0); C.line(25, 86, 37, 150, hexc('#9a7040'), 0)
C.poly([(14, 88), (32, 80), (30, 86), (16, 92)], hexc('#9a9aa8'))
# lower arms on the hips, upper arms raising the gem
capsule(C, 38, 144, 30, 162, 4, 3.5, ch, (0.6, -0.5, 0.6), L1)
capsule(C, 82, 144, 90, 162, 4, 3.5, ch, (0.6, -0.5, 0.6), L1)
capsule(C, 42, 140, 40, 112, 4, 3.5, ch, (0.6, -0.5, 0.6), L1)
capsule(C, 40, 112, 50, 84, 3.5, 3, ch, (0.6, -0.5, 0.6), L1)
capsule(C, 78, 140, 82, 112, 4, 3.5, ch, (0.6, -0.5, 0.6), L1)
capsule(C, 82, 112, 72, 84, 3.5, 3, ch, (0.6, -0.5, 0.6), L1)
# the raw gem held high, shining
C.glow(61, 72, 28, hexc('#5affc8'), 0.75)
gem = [(51, 72), (57, 62), (69, 64), (73, 76), (64, 86), (53, 82)]
C.poly(gem, hexc('#2ac890'), 2)
C.poly([(57, 62), (69, 64), (62, 74)], hexc('#9affe0'), 2)
C.poly([(51, 72), (57, 62), (62, 74), (53, 82)], hexc('#5af0b8'), 2)
C.set(60, 65, hexc('#ffffff'), 2); C.set(61, 66, hexc('#ffffff'), 2)
ball(C, 50, 84, 3.5, 3.5, ch, (0.6, -0.5, 0.6), L1); ball(C, 72, 84, 3.5, 3.5, ch, (0.6, -0.5, 0.6), L1)
# head between the raised arms, beaming, a helmet with a tiny lamp
ball(C, cx + 2, 130, 7, 5, ch, (0.6, -0.5, 0.6), L1)
bug_head(C, cx + 2, 114, 1.15, ch, L1, eye=(90, 200, 255), look=0, mand=True, antennae=False)
ball(C, cx + 2, 101, 11, 5, ramp('#2a2a30', '#4a4a56', '#6a6a7a', '#9a9aaa'), (0.6, -0.5, 0.6), L1, cond=lambda x, y, dx, dy: dy < 0.4)
ball(C, cx + 2, 99, 2.4, 2.2, ramp('#ffb040', '#ffe080', '#ffffff'), (0.3, -0.6, 0.7), L1)
for sx in (-1, 1):
    capsule(C, cx + 2 + sx * 6, 99, cx + 2 + sx * 13, 90, 1.2, 0.9, ch[1:5], (0.6, -0.5, 0.6), L1)
    ball(C, cx + 2 + sx * 13, 89, 1.6, 1.6, ch[2:6], (0.6, -0.5, 0.6), L1)
finish(C, (1, 2), rim_dir=(0, -1), rim_col=hexc('#9affe0'), rim_k=0.5, out_dark=(10, 4, 0), out_k=0.75)
sparkles(C, 26, (20, 50, 110, 120), [hexc('#d0fff0'), hexc('#ffffff'), hexc('#ffe0a0')], seed=2, cross=0.3)
vignette(C, 0.35)
save(C, sys.argv[2])
