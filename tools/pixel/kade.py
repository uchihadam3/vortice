"""Mercenário Kade: hard-bitten mercenary with an energy blade in a rainy neon alley."""
import sys, math, random
sys.path.insert(0, sys.argv[1])
from art import *

C = Canvas()
rnd = random.Random(41)
# ---------- night alley: dark walls narrowing to a magenta-lit end
C.vgrad(0, H - 1, ramp('#06040e', '#0c0818', '#140c22', '#1c102a', '#140a1e'))
C.glow(64, 70, 60, hexc('#ff2a9a'), 0.35)
# walls with pipes, signs and windows
for side in (0, 1):
    for k in range(6):
        y0 = 6 + k * 24
        x0 = 0 if side == 0 else 100
        x1 = 28 if side == 0 else 127
        C.rect(x0, y0, x1, y0 + 20, hexc('#1a1226') if k % 2 else hexc('#160f20'))
        C.line(x0, y0 + 20, x1, y0 + 20, hexc('#2a1e38'))
    px0 = 24 if side == 0 else 103
    C.rect(px0, 0, px0 + 2, H, hexc('#2a2034'))
    C.line(px0, 0, px0, H, hexc('#3e3050'))
# neon signs: glyph shapes, no letters
def neon_box(x0, y0, x1, y1, col):
    C.glow((x0 + x1) / 2, (y0 + y1) / 2, max(x1 - x0, y1 - y0), col, 0.55)
    C.line(x0, y0, x1, y0, col); C.line(x0, y1, x1, y1, col)
    C.line(x0, y0, x0, y1, col); C.line(x1, y0, x1, y1, col)
neon_box(4, 30, 20, 52, hexc('#ff3aa8'))
C.ellipse(12, 41, 4, 4, hexc('#ff8ad0'), cond=lambda x, y, dx, dy: dx * dx + dy * dy > 0.4)
C.line(9, 46, 15, 36, hexc('#ff8ad0'))
neon_box(106, 22, 122, 34, hexc('#3ae8ff'))
for k in range(3):
    C.line(109 + k * 5, 25, 111 + k * 5, 31, hexc('#a0f8ff'))
neon_box(108, 80, 120, 104, hexc('#c06aff'))
C.poly([(114, 84), (118, 92), (114, 100), (110, 92)], hexc('#e8c8ff'))
# far end of the alley, bright haze and a hanging lamp
C.rect(30, 40, 98, 120, hexc('#2a0e2e'))
C.glow(64, 60, 34, hexc('#ff4ab0'), 0.5)
C.rect(40, 50, 88, 118, hexc('#3a1238'))
for k in range(5):
    C.rect(44 + k * 9, 60, 48 + k * 9, 70, hexc('#ff7ac8') if k % 2 else hexc('#7a2a6a'))
# wet ground with reflections
C.vgrad(140, H - 1, ramp('#1a0e22', '#120a1a', '#0a0612'))
for y in range(142, H, 2):
    for k in range(4):
        x0 = rnd.randint(0, W); ln = rnd.randint(2, 9)
        c = rnd.choice([hexc('#ff3aa8'), hexc('#3ae8ff'), hexc('#c06aff')])
        C.line(x0, y, x0 + ln, y, mix(C.get(min(W - 1, x0), y), c, 0.35))

# ---------- Kade (layer 1)
L1 = 1
skin = ramp('#3a1e18', '#6a3a2a', '#9a6248', '#c08a68', '#e0b090')
leather = ramp('#0c0a0c', '#1a1618', '#2c2626', '#423a38', '#5a504c')
cloth = ramp('#14141a', '#24242e', '#383844', '#50505e')
hair = ramp('#0a0808', '#1a1414', '#2c2220', '#40302a')
pink = hexc('#ff4ab0'); cyan = hexc('#3ae8ff')
Lk = (0.7, -0.3, 0.55)   # the blade's light from the right
cx = 56
# coat with a high collar
shade_poly(C, [(8, H), (14, 136), (30, 120), (cx - 8, 112), (cx + 12, 112), (84, 120), (100, 134), (106, H)], leather, Lk, L1)
shade_poly(C, [(cx - 7, 116), (cx + 11, 116), (cx + 8, H), (cx - 4, H)], cloth, Lk, L1)
C.poly([(cx - 8, 112), (cx - 20, 102), (cx - 16, 126)], leather[3], L1)   # collar flaps
C.poly([(cx + 12, 112), (cx + 26, 100), (cx + 20, 124)], leather[4], L1)
for y in range(126, H, 10):                                          # straps and buckles
    C.line(cx - 6, y, cx + 10, y + 3, leather[0], L1)
    C.rect(cx + 1, y, cx + 3, y + 2, hexc('#a0a0b0'), L1)
# shoulder pad with scratches
ball(C, 26, 126, 13, 8, ramp('#2a2a30', '#44444e', '#62626e', '#8a8a98'), Lk, L1)
for k in range(3):
    C.line(18 + k * 5, 123, 22 + k * 5, 129, hexc('#2a2a30'), L1)
# right arm raising the blade across the frame
capsule(C, 86, 128, 98, 104, 8, 7, leather, Lk, L1)
capsule(C, 98, 104, 92, 84, 6.5, 6, leather, Lk, L1)
ball(C, 91, 82, 6, 6, ramp('#1a1a20', '#2e2e36', '#48485a', '#6a6a7e'), Lk, L1)   # gloved fist
# energy blade: long diagonal of light
for k in range(70):
    t = k / 69
    x = 90 - t * 52; y = 78 - t * 64
    C.glow(x, y, 5, pink, 0.22) if k % 4 == 0 else None
for w, col in ((5, pink), (3, hexc('#ff9ad8')), (1, hexc('#ffffff'))):
    for k in range(-(w // 2), w // 2 + 1):
        C.line(88 + k, 76, 34 + k, 6, col, L1)
        C.line(88, 76 + k, 34, 6 + k, col, L1)
C.rect(88, 76, 94, 80, hexc('#606070'), L1)   # hilt guard
# neck
C.rect(cx - 6, 100, cx + 10, 114, skin[1], L1)
C.rect(cx + 3, 100, cx + 10, 112, skin[2], L1)
# head, rugged, three-quarter view looking at us
ball(C, cx + 2, 86, 14, 17, skin, (0.55, -0.35, 0.75), L1, band=0.0)
ball(C, cx + 3, 98, 11, 8, skin, (0.55, -0.2, 0.75), L1, band=0.0)        # square jaw
for y in range(94, 107):                                                  # stubble shadow
    for x in range(cx - 10, cx + 16):
        if C.mask[y][x] == L1 and (x + y) % 2 == 0 and C.get(x, y) in skin:
            C.set(x, y, mix(C.get(x, y), hair[1], 0.45), L1)
C.ellipse(cx - 12, 88, 2.5, 4.5, skin[1], L1)                              # ear
# messy hair
ball(C, cx + 2, 72, 16, 10, hair, Lk, L1, cond=lambda x, y, dx, dy: dy < 0.4)
for k in range(9):
    bx = cx - 14 + k * 4
    capsule(C, bx, 72, bx - 3 + rnd.randint(-1, 3), 58 + rnd.randint(-2, 3), 3.2, 1, hair, Lk, L1)
C.rect(cx - 14, 74, cx - 12, 90, hair[1], L1)
# goggles pushed up on the forehead
for gx in (cx - 5, cx + 9):
    ball(C, gx, 74, 5, 4, ramp('#1a3a4a', '#2a6a8a', '#4ab0d8', '#bff4ff'), Lk, L1)
    C.set(gx + 2, 72, (255, 255, 255), L1)
C.line(cx - 15, 74, cx + 17, 74, leather[2], L1)
C.line(cx, 74, cx + 4, 74, hexc('#606070'), L1)
# eyes: narrow, determined; scar across the right eye
for ex in (cx - 4, cx + 9):
    eyes(C, ex, 85, hexc('#c8a040'), L1, look=-1, size=2)
    C.line(ex - 3, 83, ex + 3, 84 if ex < cx else 82, hair[0], L1)
C.line(cx + 6, 78, cx + 13, 94, hexc('#e08080'), L1)
C.line(cx + 2, 88, cx + 3, 94, skin[1], L1)                                  # nose
C.set(cx + 4, 94, skin[0], L1)
C.line(cx - 2, 100, cx + 7, 99, hexc('#4a1a18'), L1)                          # grim mouth
# rain everywhere, in front and behind
for k in range(140):
    x = rnd.randint(0, W); y = rnd.randint(0, H)
    ln = rnd.randint(3, 6)
    for j in range(ln):
        xx, yy = x - j // 3, y + j
        if 0 <= xx < W and 0 <= yy < H:
            C.px[yy][xx] = mix(C.px[yy][xx], hexc('#b8a8e0'), 0.35)
finish(C, (1,), rim_dir=(1, 0), rim_col=pink, rim_k=0.6)
rim(C, 1, -1, 0, cyan, 0.35)
C.glow(64, 46, 30, pink, 0.25)
vignette(C, 0.35)
save(C, sys.argv[2])
