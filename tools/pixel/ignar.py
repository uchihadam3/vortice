"""Ignar, o Forjador: a massive obsidian smith hammering a glowing blade on the anvil, sparks flying."""
import sys, math, random
sys.path.insert(0, sys.argv[1])
from art import *
from sp_pyr import *

C = Canvas()
rnd = random.Random(211)
C.vgrad(0, H - 1, ramp('#0a0404', '#1a0806', '#2e0e08', '#4a160a', '#2a0c06', '#120604'))
# forge mouth blazing behind
C.ellipse(30, 70, 26, 30, hexc('#2a1008'), cond=lambda x, y, dx, dy: dy < 0.7)
C.ellipse(30, 74, 20, 24, hexc('#ff8a20'), cond=lambda x, y, dx, dy: dy < 0.6)
C.ellipse(30, 80, 14, 16, hexc('#ffd060'), cond=lambda x, y, dx, dy: dy < 0.5)
C.glow(30, 76, 60, hexc('#ff6a10'), 0.6)
for k in range(10):   # flames licking up
    x = 14 + k * 3.5
    C.poly([(x - 2, 70), (x, 52 - rnd.randint(0, 12)), (x + 2, 70)], hexc('#ffb040'))
# brick wall and tools hanging
for row in range(0, 40):
    for col in range(0, 12):
        x = col * 12 + (6 if row % 2 else 0); y = row * 6
        if x > 58 or y > 100:
            C.rect(x, y, x + 10, y + 4, hexc('#24100a'))
for k, x in enumerate((72, 84, 96, 108, 118)):
    C.line(x, 10, x, 40 + k % 2 * 8, hexc('#4a3a30'))
    C.rect(x - 2, 40 + k % 2 * 8, x + 2, 46 + k % 2 * 8, hexc('#6a5a50'))

L1 = 1
leather = ramp('#120804', '#24120a', '#3a2010', '#56321a', '#704628')
cx = 74
Lk = (-0.7, -0.4, 0.6)   # the forge is on the left
# huge shoulders and torso of black rock
ball(C, cx, 132, 34, 32, ROCK, Lk, L1)
ball(C, cx - 30, 112, 14, 12, ROCK, Lk, L1)
ball(C, cx + 30, 112, 14, 12, ROCK, Lk, L1)
# leather apron
shade_poly(C, [(cx - 20, 118), (cx + 20, 118), (cx + 24, 179), (cx - 24, 179)], leather, Lk, L1)
C.line(cx - 20, 118, cx - 26, 106, leather[1], L1); C.line(cx + 20, 118, cx + 26, 106, leather[1], L1)
for k in range(4):
    C.rect(cx - 16 + k * 10, 150, cx - 10 + k * 10, 156, leather[0], L1)
# anvil at bottom left with the glowing blade
anv = ramp('#14141a', '#26262e', '#3a3a46', '#56566a', '#7a7a90')
shade_poly(C, [(4, 146), (46, 142), (52, 150), (38, 156), (36, 179), (14, 179), (14, 156), (2, 152)], anv, Lk, 2)
C.glow(28, 140, 26, hexc('#ff8a20'), 0.7)
C.line(8, 141, 50, 137, LAVA[3], 2); C.line(8, 140, 50, 136, LAVA[4], 2); C.line(10, 142, 48, 138, LAVA[2], 2)
# left arm holding the blade with tongs
capsule(C, cx - 32, 118, cx - 44, 140, 9, 8, ROCK, Lk, L1)
C.line(cx - 46, 140, 30, 140, hexc('#3a3a46'), L1)
# right arm raising the hammer high
capsule(C, cx + 32, 116, cx + 44, 86, 10, 8, ROCK, Lk, L1)
capsule(C, cx + 44, 86, cx + 36, 56, 8, 7, ROCK, Lk, L1)
ball(C, cx + 35, 52, 8, 7, ROCK, Lk, L1)
C.line(cx + 34, 54, cx + 18, 22, hexc('#4a2a14'), L1); C.line(cx + 35, 54, cx + 19, 22, hexc('#7a4a24'), L1)
shade_poly(C, [(cx + 4, 14), (cx + 30, 8), (cx + 34, 22), (cx + 8, 28)], anv, Lk, L1)
# head: blocky crag with a jutting brow and ember eyes
ball(C, cx - 2, 90, 15, 15, ROCK, Lk, L1)
C.poly([(cx - 17, 84), (cx + 13, 82), (cx + 10, 88), (cx - 14, 90)], ROCK[3], L1)
cracks(C, L1, 90, 5)
ember_eyes(C, cx - 9, cx + 4, 88, L1)
C.line(cx - 7, 98, cx + 3, 98, LAVA[2], L1)   # a mouth of fire
C.line(cx - 6, 99, cx + 2, 99, LAVA[3], L1)
# sparks bursting from the blade
for k in range(60):
    a = rnd.uniform(-3.0, -0.2); r = rnd.uniform(4, 40)
    x = 30 + math.cos(a) * r; y = 138 + math.sin(a) * r * 0.9
    C.set(x, y, rnd.choice(LAVA[2:]))
    if rnd.random() < 0.3:
        C.set(x - math.cos(a), y - math.sin(a), LAVA[1])
finish(C, (1, 2), rim_dir=(-1, 0), rim_col=hexc('#ffa040'), rim_k=0.7, out_dark=(4, 0, 0), out_k=0.85)
heat_shimmer(C, (0, 40, 60, 150), 3)
vignette(C, 0.35)
save(C, sys.argv[2])
