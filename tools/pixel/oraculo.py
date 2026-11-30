"""Oráculo de Prisma: a towering crystal oracle with a halo, holding a light orb in a temple of prisms."""
import sys, math, random
sys.path.insert(0, sys.argv[1])
from art import *
from sp_vae import *

C = Canvas()
rnd = random.Random(61)
C.vgrad(0, H - 1, ramp('#070a1e', '#0c1430', '#142048', '#1c2a5a', '#14204a', '#0a1230'))
# rainbow beams falling from a high window
for i, col in enumerate(('#ff5a7a', '#ffa84a', '#fff05a', '#5aff9a', '#5ad8ff', '#9a7aff')):
    c = hexc(col)
    for k in range(4):
        x0 = 14 + i * 5 + k
        for y in range(0, H):
            x = x0 + y * 0.45
            if 0 <= x < W and (BAYER[y % 4][int(x) % 4] < 9):
                C.px[y][int(x)] = mix(C.px[y][int(x)], c, 0.34)
# crystal columns of the temple
for x0, w, hh in ((2, 14, 160), (112, 14, 150), (22, 8, 120), (98, 8, 125)):
    glass(C, [(x0, H), (x0, H - hh), (x0 + w / 2, H - hh - 10), (x0 + w, H - hh), (x0 + w, H)], hexc('#5ac8f0'), 0.35, 0, hexc('#bff4ff'))
    C.line(x0 + w / 2, H - hh - 10, x0 + w / 2, H, hexc('#9ae8ff'))
# floating prism shards
for k in range(10):
    x = rnd.randint(4, 124); y = rnd.randint(10, 120); s = rnd.uniform(2, 5)
    if 36 < x < 92 and y < 80:
        continue
    glass(C, [(x, y - s * 1.6), (x + s, y), (x, y + s * 1.6), (x - s, y)], rnd.choice([hexc('#bff4ff'), hexc('#ffc0f0'), hexc('#fff0a0')]), 0.55, 0, hexc('#ffffff'))
C.stars(80, 40, seed=6, cols=((200, 240, 255), (255, 255, 255)))
# floor of polished crystal
C.vgrad(150, H - 1, ramp('#1a3a6a', '#12284a', '#0a1830'))
for x in range(0, W, 6):
    C.line(x, 150, 64 + (x - 64) * 1.6, H, hexc('#2a5a8a'))

# ---------- the Oracle (layer 1)
L1 = 1
cry = ramp('#2a6a9a', '#5aaed8', '#8fd8f4', '#c8f2ff', '#f0ffff')
robe = ramp('#5a8aaa', '#9ac8e0', '#cdeefa', '#eefcff', '#ffffff')
cx = 64
# a long robe of light, flaring outward
glass(C, [(cx - 34, H), (cx - 22, 120), (cx - 10, 108), (cx + 10, 108), (cx + 22, 120), (cx + 34, H)], robe[1], 0.9, L1)
glass(C, [(cx - 22, 120), (cx - 10, 108), (cx - 4, 150), (cx - 26, H)], robe[0], 0.7, L1)
glass(C, [(cx + 22, 120), (cx + 10, 108), (cx + 6, 150), (cx + 28, H)], robe[3], 0.7, L1)
for k in range(5):
    y0 = 150 + k * 6
    glass(C, [(cx - 30 + k, y0), (cx - 12, y0 - 6), (cx - 18, y0 + 8)], robe[2], 0.6, L1, robe[4])
    glass(C, [(cx + 30 - k, y0), (cx + 12, y0 - 6), (cx + 18, y0 + 8)], robe[4], 0.6, L1, robe[4])
glass(C, [(cx - 10, 108), (cx + 10, 108), (cx + 6, H), (cx - 6, H)], robe[4], 0.6, L1)
for k in range(6):
    C.line(cx - 28 + k * 11, 128, cx - 34 + k * 13, H, robe[1], L1)
# pointed crystal shoulders
glass(C, [(cx - 34, 114), (cx - 14, 104), (cx - 12, 120), (cx - 30, 126)], cry[3], 0.9, L1, cry[0])
glass(C, [(cx + 34, 114), (cx + 14, 104), (cx + 12, 120), (cx + 30, 126)], cry[4], 0.9, L1, cry[0])
glass(C, [(cx - 40, 108), (cx - 34, 114), (cx - 30, 126)], cry[2], 0.9, L1)
glass(C, [(cx + 40, 108), (cx + 34, 114), (cx + 30, 126)], cry[4], 0.9, L1)
# arms forward cupping the orb
capsule(C, cx - 26, 122, cx - 10, 146, 5, 4, cry, (0.4, -0.6, 0.6), L1)
capsule(C, cx + 26, 122, cx + 10, 146, 5, 4, cry, (0.4, -0.6, 0.6), L1)
# the orb of light
C.glow(cx, 140, 30, hexc('#9ae8ff'), 0.9)
ball(C, cx, 140, 9, 9, ramp('#5ad8ff', '#9ae8ff', '#d0f8ff', '#ffffff'), (0.2, -0.6, 0.7), 0)
for a in range(0, 360, 40):
    C.line(cx + math.cos(math.radians(a)) * 11, 140 + math.sin(math.radians(a)) * 11, cx + math.cos(math.radians(a)) * 16, 140 + math.sin(math.radians(a)) * 16, hexc('#d0f8ff'))
# neck of crystal
glass(C, [(cx - 5, 92), (cx + 5, 92), (cx + 7, 110), (cx - 7, 110)], cry[2], 0.85, L1, cry[0])
# head
crystal_head(C, cx, 80, 1.15, cry, L1)
# halo
for a in range(0, 360, 2):
    x = cx + math.cos(math.radians(a)) * 24; y = 44 + math.sin(math.radians(a)) * 6
    if math.sin(math.radians(a)) > 0.2 and abs(x - cx) < 10:
        continue
    C.set(x, y, hexc('#fff8c0') if a % 30 else hexc('#ffffff'))
C.glow(cx, 44, 26, hexc('#fff0a0'), 0.45)
for a in range(0, 360, 2):
    x = cx + math.cos(math.radians(a)) * 23; y = 44 + math.sin(math.radians(a)) * 5
    if not (math.sin(math.radians(a)) > 0.2 and abs(x - cx) < 10):
        C.set(x, y, hexc('#ffd860'))
finish(C, (1, 2), rim_dir=(0, -1), rim_col=hexc('#ffffff'), rim_k=0.4, out_dark=(6, 14, 40), out_k=0.6)
sparkles(C, 30, (0, 0, 127, 178), [hexc('#ffffff'), hexc('#bff4ff'), hexc('#ffe0f8')], seed=9, cross=0.35)
vignette(C, 0.3)
save(C, sys.argv[2])
