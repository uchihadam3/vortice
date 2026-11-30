"""Recruta Pyrr: a stoic rock soldier standing guard among hexagonal basalt columns, steel helmet and shield."""
import sys, math, random
sys.path.insert(0, sys.argv[1])
from art import *
from sp_pyr import *

C = Canvas()
rnd = random.Random(251)
C.vgrad(0, H - 1, ramp('#0e0808', '#1c100c', '#2e1810', '#3e2014', '#24140e', '#120a08'))
C.moon(100, 22, 9, hexc('#f0c8b0'), hexc('#8a5a4a'), hexc('#fff0e0'), phase=(-0.5, -0.3), craters=3, seed=8)
C.glow(100, 22, 24, hexc('#8a3a20'), 0.35)
# basalt columns: hexagonal pillars of different heights
for k in range(14):
    x = k * 10 - 4; h = rnd.randint(40, 110)
    top = 179 - h
    shade_poly(C, [(x, 179), (x, top + 3), (x + 4, top), (x + 9, top + 3), (x + 9, 179)], ramp('#0c0808', '#1a1210', '#2a1e1a', '#3a2c26'), (0.5, -0.6, 0.6), 0, bulge=0.8)
    C.line(x + 4, top, x + 4, 179, hexc('#100a08'))
    C.poly([(x, top + 3), (x + 4, top), (x + 9, top + 3), (x + 4, top + 5)], hexc('#4a3a32'))
    if rnd.random() < 0.4:   # lava seeping between columns
        C.line(x + 9, top + rnd.randint(10, 40), x + 9, 179, LAVA[1])
C.glow(64, 179, 60, hexc('#ff5a10'), 0.35)

L1 = 1
steel = ramp('#16161c', '#2a2a32', '#44444e', '#62626e', '#8a8a98')
cx = 64
Lk = (-0.5, -0.5, 0.6)
# stout armoured body, standing square
ball(C, cx, 136, 26, 30, ROCK, Lk, L1)
shade_poly(C, [(cx - 22, 116), (cx + 22, 116), (cx + 20, 146), (cx - 20, 146)], steel, Lk, L1)
for y in (126, 136):
    C.line(cx - 20, y, cx + 20, y, steel[0], L1)
for x in (cx - 14, cx, cx + 14):
    C.set(x, 120, steel[4], L1); C.set(x, 140, steel[4], L1)
ball(C, cx - 26, 116, 10, 8, steel, Lk, L1); ball(C, cx + 26, 116, 10, 8, steel, Lk, L1)
# halberd upright in the right hand
C.line(cx + 34, 179, cx + 34, 30, hexc('#3a2a20'), L1); C.line(cx + 35, 179, cx + 35, 30, hexc('#5a4030'), L1)
shade_poly(C, [(cx + 34, 30), (cx + 48, 36), (cx + 46, 52), (cx + 34, 48)], steel, Lk, L1)
C.poly([(cx + 33, 30), (cx + 35, 18), (cx + 37, 30)], steel[4], L1)
capsule(C, cx + 26, 124, cx + 34, 140, 6, 5, ROCK, Lk, L1)
ball(C, cx + 34, 142, 5, 5, ROCK, Lk, L1)
# big rectangular shield on the left
shade_poly(C, [(cx - 52, 118), (cx - 24, 114), (cx - 22, 170), (cx - 50, 174)], steel, Lk, 2)
for a, b in (((cx - 52, 118), (cx - 24, 114)), ((cx - 24, 114), (cx - 22, 170)), ((cx - 22, 170), (cx - 50, 174)), ((cx - 50, 174), (cx - 52, 118))):
    C.line(a[0], a[1], b[0], b[1], steel[4], 2)
C.poly([(cx - 37, 128), (cx - 30, 144), (cx - 37, 160), (cx - 44, 144)], LAVA[2], 2)   # flame emblem
C.poly([(cx - 37, 136), (cx - 33, 144), (cx - 37, 152), (cx - 41, 144)], LAVA[4], 2)
C.glow(cx - 37, 144, 12, hexc('#ff8a20'), 0.4)
# head under a heavy steel helmet with a visor slit, ember eyes glowing through
ball(C, cx, 96, 14, 14, ROCK, Lk, L1)
ball(C, cx, 88, 16, 12, steel, Lk, L1, cond=lambda x, y, dx, dy: dy < 0.55)
C.rect(cx - 14, 92, cx + 14, 95, steel[0], L1)
C.line(cx - 14, 91, cx + 14, 91, steel[4], L1)
for x in (cx - 6, cx + 6):
    C.rect(x - 2, 93, x + 2, 94, hexc('#ffb040'), L1); C.set(x, 93, hexc('#fff0c0'), L1)
    C.glow(x, 93, 5, hexc('#ff8a20'), 0.45)
C.poly([(cx - 2, 76), (cx, 66), (cx + 2, 76)], steel[3], L1)   # helmet spike
cracks(C, L1, 50, 13)
finish(C, (1, 2), rim_dir=(0, 1), rim_col=hexc('#ff8a40'), rim_k=0.55, out_dark=(4, 0, 0), out_k=0.85)
rim(C, 1, -1, -1, hexc('#f0c8b0'), 0.3)
sparkles(C, 24, (0, 60, 127, 178), LAVA[2:], seed=4, cross=0.1)
vignette(C, 0.35)
save(C, sys.argv[2])
