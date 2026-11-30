"""Capitão Doran: veteran human harbour captain at sunset, round shield with an ember core."""
import sys, math, random
sys.path.insert(0, sys.argv[1] if len(sys.argv) > 1 else '.')
from px import *

C = Canvas()
# ---------- sky: deep violet to burning orange, two moons, stars
sky = [hexc(h) for h in ('#120a2e', '#24124a', '#46205e', '#7a2c6a', '#b8445e', '#e8704a', '#ffa860', '#ffd28a')]
C.vgrad(0, 104, sky)
C.stars(60, 70, seed=7)
C.moon(98, 28, 15, hexc('#e8d8f0'), hexc('#8a7aa8'), hexc('#fff6ff'), phase=(-0.6, -0.3), craters=5, seed=4)
C.glow(98, 28, 30, hexc('#6a4a9a'), 0.35)
C.moon(22, 18, 5, hexc('#7fe0d8'), hexc('#2a7a80'), hexc('#d8fff8'), phase=(0.5, -0.5), craters=1, seed=9)
# the setting sun sits on the horizon behind the harbour
C.glow(104, 104, 46, hexc('#ff8a40'), 0.7)
C.ellipse(104, 104, 13, 13, hexc('#ffe2a0'), cond=lambda x, y, dx, dy: y < 104)
C.ellipse(104, 104, 10, 10, hexc('#fff4d8'), cond=lambda x, y, dx, dy: y < 104)
# ---------- far city of Porto Âmbar: domes and needle towers with lit windows
rnd = random.Random(11)
city = hexc('#2a1638'); city2 = hexc('#3a1e48')
x = 0
while x < W:
    w = rnd.randint(5, 12); h = rnd.randint(6, 18)
    col = city if rnd.random() < 0.5 else city2
    C.rect(x, 104 - h, x + w, 104, col)
    if rnd.random() < 0.4:
        C.ellipse(x + w / 2, 104 - h, w / 2, w / 2.2, col, cond=lambda X, Y, dx, dy: dy < 0)
    if rnd.random() < 0.3:
        C.line(x + w // 2, 104 - h - 8, x + w // 2, 104 - h, col)
        C.set(x + w // 2, 104 - h - 9, hexc('#ff6a8a'))
    for k in range(rnd.randint(1, 5)):
        C.set(x + rnd.randint(1, max(1, w - 1)), 104 - rnd.randint(2, max(3, h - 2)), rnd.choice([hexc('#ffc060'), hexc('#ff9a50'), hexc('#7fe0ff')]))
    x += w + rnd.randint(-2, 1)
# ---------- sea with sunset reflections
sea = [hexc(h) for h in ('#4a2448', '#2e1a40', '#1c1430', '#120e22')]
C.vgrad(105, H - 1, sea)
for y in range(106, H, 2):
    spread = (y - 104) * 0.55 + 4
    for k in range(3):
        x0 = 104 + rnd.uniform(-spread, spread)
        ln = rnd.randint(2, 7)
        c = hexc('#ffb070') if y < 130 else hexc('#c8604a')
        if rnd.random() < 0.7:
            C.line(x0, y, x0 + ln, y, mix(c, C.get(min(W - 1, int(x0)), y), 0.25 + (y - 105) / 140))
# ---------- an alien sail ship on the horizon, left
ship = hexc('#1a0e26')
C.poly([(6, 104), (40, 104), (36, 110), (10, 110)], ship)
C.poly([(18, 103), (18, 70), (34, 100)], hexc('#2c1a3c'))
C.poly([(17, 103), (17, 76), (6, 100)], hexc('#24142f'))
C.line(18, 66, 18, 104, ship)
for px_ in (12, 20, 28):
    C.set(px_, 107, hexc('#ffc060'))
# pier posts
for x0 in (2, 118):
    C.rect(x0, 112, x0 + 4, 150, hexc('#24141e'))
    C.rect(x0, 112, x0 + 1, 150, hexc('#3a2028'))

# ---------- the captain (layer 1)
L = 1
navy = [hexc(h) for h in ('#0b1222', '#16223c', '#22365a', '#34507e', '#4a6ea0')]
gold = [hexc(h) for h in ('#6a3e10', '#a8681c', '#e0a030', '#ffd870', '#fff2b8')]
skin = [hexc(h) for h in ('#5a2e22', '#8a4e36', '#b8744e', '#d89a6e', '#f2c49a')]
grey = [hexc(h) for h in ('#4a4450', '#7a727c', '#aaa2a8', '#d8d0d0', '#f4eeea')]
cx = 70
# shoulders and coat
C.poly([(16, H), (22, 130), (40, 118), (cx - 9, 113), (cx + 9, 113), (100, 118), (118, 130), (124, H)], navy[2], L)
# lit right side, cool left side
C.poly([(cx + 8, 116), (100, 119), (118, 131), (124, H), (cx + 20, H)], navy[3], L)
C.poly([(104, 122), (118, 131), (124, H), (113, H), (110, 140)], navy[4], L)
C.poly([(16, H), (22, 130), (34, 122), (30, H)], navy[1], L)
# lapels and shirt
C.poly([(cx - 9, 113), (cx + 9, 113), (cx + 4, 150), (cx, 158), (cx - 4, 150)], hexc('#e8e0d8'), L)
C.poly([(cx - 2, 116), (cx + 2, 116), (cx + 3, 140), (cx, 146), (cx - 3, 140)], hexc('#7a1c22'), L)   # tie
C.poly([(cx - 9, 113), (cx - 4, 150), (cx - 15, 135), (cx - 13, 118)], navy[1], L)
C.poly([(cx + 9, 113), (cx + 4, 150), (cx + 16, 135), (cx + 13, 118)], navy[3], L)
C.line(cx + 9, 113, cx + 16, 135, navy[4], L)
# gold buttons, two rows
for k in range(4):
    for bx in (cx - 12, cx + 12):
        by = 152 + k * 8
        C.rect(bx, by, bx + 1, by + 1, gold[2], L)
        C.set(bx, by, gold[4], L)
# medals
for i, mc in enumerate((hexc('#c83a3a'), hexc('#3a8ac8'), hexc('#e0a030'))):
    mx = cx + 19 + i * 4
    C.rect(mx, 132, mx + 2, 136, mc, L)
    C.ellipse(mx + 1.5, 139, 1.6, 1.6, gold[3], L)
# epaulettes with fringe
for ex, lit in ((32, 2), (108, 3)):
    C.ellipse(ex, 122, 12, 4.5, gold[lit], L)
    C.ellipse(ex + 1, 121, 8, 2.2, gold[lit + 1], L)
    for fx in range(ex - 10, ex + 11, 2):
        C.line(fx, 125, fx, 129 + (1 if fx % 4 == 0 else 0), gold[lit - 1], L)
# neck
C.rect(cx - 7, 104, cx + 7, 114, skin[1], L)
C.rect(cx + 1, 104, cx + 7, 112, skin[2], L)
# head
C.ellipse(cx, 88, 14, 17, skin[2], L)
C.ellipse(cx + 3, 87, 11, 15, skin[3], L, cond=lambda x, y, dx, dy: dx > -0.55)
C.ellipse(cx + 7, 86, 6, 11, skin[4], L, cond=lambda x, y, dx, dy: dx > 0.2 and dy < 0.6)
C.ellipse(cx - 10, 88, 4, 12, skin[1], L)          # shadowed cheek
# ear
C.ellipse(cx - 14, 89, 2.5, 4.5, skin[2], L)
C.set(cx - 14, 89, skin[0], L)
# beard and moustache
C.ellipse(cx, 101, 14, 9, grey[2], L, cond=lambda x, y, dx, dy: dy > -0.55)
C.ellipse(cx + 3, 101, 10, 7, grey[3], L, cond=lambda x, y, dx, dy: dy > -0.4 and dx > -0.3)
C.ellipse(cx - 8, 100, 6, 6, grey[1], L, cond=lambda x, y, dx, dy: dy > -0.4)
C.poly([(cx - 9, 95), (cx, 93), (cx + 9, 95), (cx + 7, 98), (cx, 96), (cx - 7, 98)], grey[3], L)
C.line(cx - 6, 97, cx + 6, 97, grey[4], L)
for bx in range(cx - 12, cx + 13, 3):
    C.set(bx, 104 + (bx % 2), grey[1], L)
C.rect(cx - 2, 99, cx + 2, 100, hexc('#5a2a2a'), L)  # mouth hint
# sideburns
C.rect(cx - 14, 84, cx - 11, 96, grey[1], L)
C.rect(cx + 11, 84, cx + 13, 95, grey[2], L)
# nose
C.line(cx + 1, 82, cx + 2, 90, skin[1], L)
C.set(cx + 3, 91, skin[1], L); C.set(cx, 91, skin[1], L)
C.line(cx + 3, 83, cx + 3, 89, skin[4], L)
# eyes with a steady, tired look
for ex in (cx - 6, cx + 6):
    C.rect(ex - 2, 82, ex + 2, 83, hexc('#f2e8e0'), L)
    C.rect(ex, 82, ex + 1, 83, hexc('#2a4a6a'), L)
    C.set(ex + 1, 82, hexc('#0a0a14'), L)
    C.line(ex - 3, 81, ex + 3, 81, skin[0], L)       # upper lid
    C.line(ex - 3, 78, ex + 3, 77 if ex > cx else 79, grey[1], L)  # brow
    C.line(ex - 2, 85, ex + 2, 85, skin[1], L)       # bag under eye
C.line(cx - 1, 73, cx + 1, 76, skin[1], L)           # frown line
# a scar over the left brow
C.line(cx - 9, 76, cx - 5, 84, hexc('#e8a890'), L)
# captain's cap
C.ellipse(cx, 66, 19, 8, navy[2], L)
C.ellipse(cx + 4, 65, 13, 6, navy[3], L, cond=lambda x, y, dx, dy: dx > -0.2)
C.rect(cx - 16, 66, cx + 16, 72, navy[1], L)
C.rect(cx - 16, 70, cx + 16, 72, hexc('#f0e6d6'), L)  # white band
C.rect(cx - 16, 71, cx + 16, 71, hexc('#c8bca8'), L)
C.poly([(cx - 17, 73), (cx + 17, 73), (cx + 19, 77), (cx - 15, 77)], hexc('#0a0e18'), L)   # visor
C.line(cx - 12, 74, cx + 16, 74, navy[3], L)
C.line(cx - 14, 72, cx + 16, 72, gold[2], L)          # gold cord
# badge: anchor inside a ring
C.ellipse(cx + 1, 66, 4.5, 4.5, gold[3], L)
C.ellipse(cx + 1, 66, 3, 3, navy[1], L)
C.line(cx + 1, 63, cx + 1, 69, gold[4], L)
C.line(cx - 1, 64, cx + 3, 64, gold[4], L)
C.set(cx - 1, 68, gold[4], L); C.set(cx + 3, 68, gold[4], L)
# ---------- round shield with an ember core, held low on his right (our left)
sx, sy, sr = 34, 160, 26
bronze = [hexc(h) for h in ('#3a1e10', '#6a3a1c', '#9a5a2a', '#c8843a', '#f0b860')]
for y in range(sy - sr - 1, sy + sr + 2):
    for x in range(sx - sr - 1, sx + sr + 2):
        dx = (x + 0.5 - sx) / sr; dy = (y + 0.5 - sy) / sr
        d2 = dx * dx + dy * dy
        if d2 <= 1:
            nz = math.sqrt(1 - d2)
            lit = dx * 0.55 - dy * 0.45 + nz * 0.6
            th = (BAYER[y % 4][x % 4] + 0.5) / 16.0
            k = min(4, max(0, int(lit * 3.2 + th * 0.9 + 0.6)))
            c = bronze[k]
            if 0.78 < math.sqrt(d2) < 0.9:
                c = gold[min(4, k + 1)]
            C.set(x, y, c, 2)
for a in range(0, 360, 30):
    rx = sx + math.cos(math.radians(a)) * sr * 0.84
    ry = sy + math.sin(math.radians(a)) * sr * 0.84
    C.set(rx, ry, gold[4], 2)
# ember core
C.glow(sx, sy, 22, hexc('#ff7020'), 0.9)
C.ellipse(sx, sy, 8, 8, hexc('#c83a10'), 2)
C.ellipse(sx, sy, 6, 6, hexc('#ff7a20'), 2)
C.ellipse(sx + 1, sy - 1, 3.5, 3.5, hexc('#ffc860'), 2)
C.ellipse(sx + 1, sy - 1, 1.6, 1.6, hexc('#fff4d0'), 2)
for a in range(0, 360, 45):
    C.line(sx + math.cos(math.radians(a)) * 9, sy + math.sin(math.radians(a)) * 9, sx + math.cos(math.radians(a)) * 13, sy + math.sin(math.radians(a)) * 13, hexc('#ff9a40'), 2)
# ---------- outlines and rim light from the sunset
dark = lambda c: mix(c, (8, 4, 16), 0.72)
C.outline(1, dark)
C.outline(2, dark)
for y in range(H):
    for x in range(W - 1, 0, -1):
        if C.mask[y][x] == 1 and C.mask[y][x - 1] == 1 and (x + 1 >= W or C.mask[y][x + 1] == 0):
            C.px[y][x - 1] = mix(C.px[y][x - 1], hexc('#ffb070'), 0.55)
            break
# embers drifting up
rnd = random.Random(5)
for _ in range(26):
    x = rnd.uniform(0, W); y = rnd.uniform(60, H)
    if C.mask[int(y)][int(x)] == 0:
        C.set(x, y, rnd.choice([hexc('#ffb060'), hexc('#ff7a30'), hexc('#ffe0a0')]))
C.image(4).save(sys.argv[2] if len(sys.argv) > 2 else 'doran.png')
