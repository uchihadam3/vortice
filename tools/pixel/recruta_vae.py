"""Recruta Vael: a crystal soldier with a tower shield on an ice field under auroras."""
import sys, math, random
sys.path.insert(0, sys.argv[1])
from art import *
from sp_vae import *

C = Canvas()
rnd = random.Random(101)
C.vgrad(0, 120, ramp('#020614', '#061028', '#0a1a3a', '#12284a', '#1c3a5a'))
C.stars(80, 70, seed=21)
# auroras: wavy curtains
for band, col, amp, y0 in ((0, '#3affb0', 10, 30), (1, '#3ad8ff', 8, 44), (2, '#c06aff', 6, 24)):
    c = hexc(col)
    for x in range(W):
        yc = y0 + math.sin(x * 0.07 + band * 2) * amp + math.sin(x * 0.19 + band) * 3
        for y in range(int(yc), int(yc) + 26):
            if 0 <= y < H:
                k = 1 - (y - yc) / 26
                th = (BAYER[y % 4][x % 4] + 0.5) / 16
                if k * 0.55 > th:
                    C.px[y][x] = mix(C.px[y][x], c, 0.6 * k)
# distant ice mountains
for x0, h, w in ((0, 30, 40), (30, 44, 46), (70, 36, 40), (100, 50, 40)):
    C.poly([(x0, 120), (x0 + w / 2, 120 - h), (x0 + w, 120)], hexc('#2a4a6a'))
    C.poly([(x0 + w / 2, 120 - h), (x0 + w / 2 + 6, 120 - h + 10), (x0 + w / 2 - 2, 120 - h + 8)], hexc('#d8f0ff'))
# ice field with cracks
C.vgrad(120, H - 1, ramp('#6a9ac0', '#8abcd8', '#5a8ab0', '#3a6a90'))
for k in range(14):
    x = rnd.randint(0, W); y = rnd.randint(124, H)
    for j in range(rnd.randint(6, 14)):
        x += rnd.choice((-1, 0, 1)) + 1; y += rnd.choice((0, 0, 1))
        C.set(x, y, hexc('#2a5a80'))
for k in range(40):
    C.set(rnd.randint(0, W - 1), rnd.randint(121, H - 1), hexc('#e8f8ff'))

L1 = 1
cry = ramp('#2a5a7a', '#4a90b0', '#80c8e0', '#b8e8f4', '#eaffff')
steel = ramp('#0e1a22', '#1e3440', '#2e4e60', '#4a7088', '#7aa0b8')
cx = 70
# legs planted wide
capsule(C, cx - 10, 140, cx - 16, 176, 6, 5, steel, (0.5, -0.5, 0.6), L1)
capsule(C, cx + 10, 140, cx + 14, 176, 6, 5, steel, (0.5, -0.5, 0.6), L1)
# armoured torso
shade_poly(C, [(cx - 24, 146), (cx - 26, 116), (cx - 12, 106), (cx + 12, 106), (cx + 26, 116), (cx + 24, 146)], steel, (0.5, -0.5, 0.6), L1)
glass(C, [(cx - 6, 112), (cx + 6, 112), (cx, 126)], cry[3], 0.9, L1, cry[4])     # crystal heart on the chest
C.glow(cx, 117, 10, hexc('#9ae8ff'), 0.4)
for y in (130, 138):
    C.line(cx - 22, y, cx + 22, y, steel[0], L1)
# pauldrons
ball(C, cx - 26, 114, 9, 7, steel, (0.5, -0.5, 0.6), L1)
ball(C, cx + 26, 114, 9, 7, steel, (0.5, -0.5, 0.6), L1)
# spear in the right hand
capsule(C, cx + 28, 120, cx + 36, 140, 4.5, 4, steel, (0.5, -0.5, 0.6), L1)
C.line(cx + 40, 176, cx + 46, 24, hexc('#8a6a4a'), L1)
C.line(cx + 41, 176, cx + 47, 24, hexc('#b89a6a'), L1)
glass(C, [(cx + 46, 8), (cx + 51, 24), (cx + 46, 30), (cx + 42, 24)], cry[4], 0.95, L1, hexc('#ffffff'))
C.glow(cx + 46, 18, 10, hexc('#bff4ff'), 0.4)
ball(C, cx + 38, 140, 4, 4, cry, (0.5, -0.5, 0.6), L1)
# tower shield on the left arm, front and centre-left
shield = [(cx - 50, 112), (cx - 22, 108), (cx - 20, 150), (cx - 36, 168), (cx - 52, 150)]
shade_poly(C, shield, ramp('#1a3448', '#2a5068', '#3e6e8a', '#5a90aa', '#8abcd4'), (0.5, -0.5, 0.6), 2)
for i in range(len(shield)):
    a, b = shield[i], shield[(i + 1) % len(shield)]
    C.line(a[0], a[1], b[0], b[1], hexc('#c8e8f8'), 2)
glass(C, [(cx - 36, 118), (cx - 28, 134), (cx - 36, 154), (cx - 44, 134)], cry[3], 0.95, 2, cry[4])  # crystal emblem
C.glow(cx - 36, 134, 14, hexc('#9ae8ff'), 0.4)
# neck and crystal head under a crested helmet
glass(C, [(cx - 4, 94), (cx + 4, 94), (cx + 5, 108), (cx - 5, 108)], cry[2], 0.9, L1, cry[0])
crystal_head(C, cx, 84, 1.05, cry, L1, eye=(200, 250, 255), look=-1)
ball(C, cx, 70, 13, 8, steel, (0.5, -0.5, 0.6), L1, cond=lambda x, y, dx, dy: dy < 0.5)
C.line(cx - 13, 73, cx + 13, 73, steel[4], L1)
for k in range(10):   # crest of crystal spikes
    glass(C, [(cx - 8 + k * 1.6, 64), (cx - 7 + k * 1.6, 54 - math.sin(k / 9 * math.pi) * 6), (cx - 6 + k * 1.6, 64)], cry[4], 0.9, L1)
finish(C, (1, 2), rim_dir=(0, -1), rim_col=hexc('#7affd0'), rim_k=0.4, out_dark=(2, 8, 18), out_k=0.7)
for k in range(60):   # snow
    x = rnd.randint(0, W - 1); y = rnd.randint(0, H - 1)
    C.set(x, y, hexc('#ffffff') if rnd.random() < 0.5 else hexc('#c8e8ff'))
vignette(C, 0.3)
save(C, sys.argv[2])
