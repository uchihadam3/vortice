"""Leviatã Nhul: a colossal crowned jellyfish rising from the abyss with a staff of starlight, tiny divers for scale."""
import sys, math, random
sys.path.insert(0, sys.argv[1])
from art import *
from sp_nhu import *

C = Canvas()
rnd = random.Random(291)
C.vgrad(0, H - 1, ramp('#06021a', '#0a0428', '#120838', '#0a0428', '#040214', '#020108'))
# light shafts from far above
for k in range(5):
    x0 = 10 + k * 26
    for y in range(0, H):
        x = x0 + y * 0.25
        for w in range(3):
            if 0 <= x + w < W and BAYER[y % 4][int(x + w) % 4] < 5:
                C.px[y][int(x + w)] = mix(C.px[y][int(x + w)], hexc('#5a3aa8'), 0.25 * (1 - y / H))
C.stars(H, 90, seed=71, cols=((200, 170, 255), (255, 255, 255)))
# tiny creatures for scale: a school of glowing fish and two small Nhul
for k in range(18):
    x = 8 + k * 2.5 + rnd.randint(-2, 2); y = 150 + math.sin(k * 0.6) * 5
    C.set(x, y, hexc('#5ad8ff')); C.set(x + 1, y, hexc('#2a8ab8'))
for (x, y) in ((108, 150), (116, 160)):
    bell(C, x, y, 3, 3, '#a07ae0', 0, alpha=0.6, eyes=False, seed=x)
    tentacles(C, x, y + 1, 3, 7, 1.2, '#a07ae0', seed=y, sway=1)

L1 = 1
cx = 64
# a forest of long tentacles reaching down out of frame
tentacles(C, cx, 92, 14, 90, 4.6, '#7a4ae0', seed=21, phase=0.2, width=2, sway=10)
tentacles(C, cx, 92, 6, 90, 7.5, '#c06aff', seed=23, phase=1.4, width=2, sway=6)
# enormous bell filling the top of the card
bell(C, cx, 76, 50, 40, '#5a2bb8', L1, alpha=0.85, seed=25, look=0, eye_col=(255, 200, 120))
# inner organs glowing like galaxies
for k in range(3):
    x = cx - 18 + k * 18; y = 70 + (k % 2) * 6
    C.glow(x, y, 10, hexc('#ff8ad8'), 0.4)
    for j in range(16):
        a = j * 0.7; r = j * 0.5
        C.set(x + math.cos(a) * r, y + math.sin(a) * r * 0.6, hexc('#ffd0f0'), L1)
# crown of light spires on top of the bell
gold = ramp('#6a4410', '#a8701c', '#e0a838', '#ffd870', '#fff4c0')
for k in range(9):
    x = cx - 32 + k * 8
    h = 10 + (12 if k == 4 else (7 if k in (3, 5) else 3))
    y = 38 + abs(k - 4) * 2.2
    C.poly([(x - 2.5, y + 2), (x, y - h), (x + 2.5, y + 2)], gold[3], L1)
    C.line(x, y - h, x, y + 1, gold[4], L1)
    C.set(x, y - h - 2, hexc('#ffffff'))
    C.glow(x, y - h, 5, hexc('#ffe0a0'), 0.35)
for k in range(60):
    a = math.pi + 0.35 + k / 59 * (math.pi - 0.7)
    C.set(cx + math.cos(a) * 44, 76 + math.sin(a) * 34 + 2, gold[3], L1)
# staff of starlight held in a tentacle on the right
for j in range(30):
    t = j / 29
    capsule(C, cx + 30 + t * 10, 92 + t * 20, cx + 30 + (t + 0.04) * 10, 92 + (t + 0.04) * 20, 2.6, 2.4, ramp('#4a2a9a', '#7a5ad0', '#b8a0ff', '#e8deff'), (0.3, -0.6, 0.7), L1)
C.line(cx + 44, 170, cx + 50, 40, hexc('#d8c8ff'), L1)
C.glow(cx + 50, 36, 22, hexc('#ffffff'), 0.6)
for a in range(0, 360, 45):
    C.line(cx + 50, 36, cx + 50 + math.cos(math.radians(a)) * (8 if a % 90 else 13), 36 + math.sin(math.radians(a)) * (8 if a % 90 else 13), hexc('#ffffff'))
finish(C, (1,), rim_dir=(0, -1), rim_col=hexc('#e8d0ff'), rim_k=0.4, out_dark=(4, 0, 14), out_k=0.6)
sparkles(C, 34, (0, 0, 127, 178), [hexc('#ffffff'), hexc('#d0b0ff')], seed=22, cross=0.3)
vignette(C, 0.35)
save(C, sys.argv[2])
