"""Duelista de Magma: an agile rock fencer leaping over a lava river, magma rapier thrust forward, cape flaring."""
import sys, math, random
sys.path.insert(0, sys.argv[1])
from art import *
from sp_pyr import *

C = Canvas()
rnd = random.Random(231)
C.vgrad(0, H - 1, ramp('#120404', '#2a0806', '#4a0e08', '#6a1a0a', '#3a0a06', '#1a0404'))
# jagged basalt cliffs on both sides
C.poly([(0, 40), (20, 60), (14, 90), (30, 120), (22, 179), (0, 179)], hexc('#140808'))
C.poly([(128, 30), (110, 56), (118, 84), (100, 120), (110, 179), (128, 179)], hexc('#140808'))
for k in range(20):
    side = rnd.choice((0, 1)); x = rnd.randint(0, 18) if side == 0 else rnd.randint(108, 127); y = rnd.randint(50, 175)
    C.line(x, y, x + 4, y + rnd.randint(-2, 2), LAVA[1])
# the lava river far below, glowing and flowing
C.vgrad(130, H - 1, [LAVA[1], LAVA[2], LAVA[3], LAVA[2], LAVA[1]])
for k in range(60):
    x = rnd.randint(0, W); y = rnd.randint(132, H - 1)
    C.line(x, y, x + rnd.randint(3, 10), y, rnd.choice([LAVA[3], LAVA[4], LAVA[1]]))
C.glow(64, 160, 70, hexc('#ff6a10'), 0.45)
# rising embers
for k in range(50):
    C.set(rnd.randint(0, W - 1), rnd.randint(0, 130), rnd.choice(LAVA[2:]))

L1 = 1
cape = ramp('#2a0404', '#5a0a08', '#8a1a10', '#b8301a', '#e05a30')
cx = 56
Lk = (0.0, 0.8, 0.5)   # lit from the lava below
# cape flaring behind in the leap
pts = [(cx - 6, 84), (cx + 8, 82)]
for j in range(10):
    t = j / 9
    pts.append((cx + 8 - t * 60 + math.sin(t * 7) * 4, 82 + t * 18 - math.sin(t * math.pi) * 22))
pts += [(cx - 40, 120), (cx - 18, 112)]
shade_poly(C, pts, cape, Lk, L1, bulge=0.5)
for k in range(4):
    C.line(cx - 4 - k * 9, 88, cx - 16 - k * 12, 106 - k * 2, cape[1], L1)
# legs in a split leap
capsule(C, cx - 2, 112, cx - 22, 128, 5, 4, ROCK, Lk, L1)
capsule(C, cx - 22, 128, cx - 32, 146, 4, 3, ROCK, Lk, L1)
capsule(C, cx + 6, 112, cx + 26, 120, 5, 4, ROCK, Lk, L1)
capsule(C, cx + 26, 120, cx + 40, 132, 4, 3, ROCK, Lk, L1)
# slim torso leaning into the thrust
ball(C, cx + 2, 98, 11, 16, ROCK, Lk, L1)
shade_poly(C, [(cx - 8, 88), (cx + 12, 86), (cx + 10, 100), (cx - 6, 102)], cape, Lk, L1)   # sash
# rear arm back for balance, front arm thrusting the rapier to the upper right
capsule(C, cx - 8, 88, cx - 22, 76, 3.6, 3, ROCK, Lk, L1)
capsule(C, cx + 10, 88, cx + 24, 74, 3.8, 3.2, ROCK, Lk, L1)
ball(C, cx + 26, 72, 3.6, 3.6, ROCK, Lk, L1)
C.ellipse(cx + 27, 71, 4, 4, hexc('#8a6a40'), L1, cond=lambda x, y, dx, dy: dx * dx + dy * dy > 0.5)   # guard
for k in range(52):
    t = k / 51
    x = cx + 28 + t * 40; y = 70 - t * 52
    C.set(x, y, LAVA[4] if k % 3 else LAVA[3], L1); C.set(x + 1, y, LAVA[2], L1)
    if k % 6 == 0:
        C.glow(x, y, 5, LAVA[2], 0.35)
# head: sharp, with a crest of flame like a plume
ball(C, cx + 4, 72, 9, 10, ROCK, Lk, L1)
for k in range(6):
    C.poly([(cx - 2 + k * 2, 64), (cx - 6 + k * 1.5, 50 - k * 1.5 - rnd.randint(0, 4)), (cx + k * 2, 64)], LAVA[2 + k % 2], L1)
ember_eyes(C, cx + 3, cx + 10, 71, L1, col=(255, 200, 60))
C.line(cx + 4, 77, cx + 10, 76, LAVA[2], L1)
cracks(C, L1, 50, 9)
finish(C, (1,), rim_dir=(0, 1), rim_col=hexc('#ffa040'), rim_k=0.75, out_dark=(4, 0, 0), out_k=0.85)
rim(C, 1, 1, 0, hexc('#ffd070'), 0.4)
heat_shimmer(C, (0, 100, 127, 140), 4)
vignette(C, 0.35)
save(C, sys.argv[2])
