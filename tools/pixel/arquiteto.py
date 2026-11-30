"""Arquiteto de Luz: a crystal engineer raising a tower out of lines of light with his staff."""
import sys, math, random
sys.path.insert(0, sys.argv[1])
from art import *
from sp_vae import *

C = Canvas()
rnd = random.Random(81)
C.vgrad(0, H - 1, ramp('#030814', '#06122a', '#0a1e3e', '#0e2a50', '#0a1e3a', '#061226'))
C.stars(90, 60, seed=11, cols=((160, 210, 255), (255, 255, 255)))
C.moon(22, 22, 7, hexc('#d8e8ff'), hexc('#6a7aa8'), hexc('#ffffff'), phase=(0.4, -0.3), craters=2, seed=1)
# blueprint grid on the ground, in perspective
for k in range(-12, 13):
    C.line(64 + k * 4, 140, 64 + k * 16, H, hexc('#12406a'))
for y in (142, 146, 152, 160, 170):
    C.line(0, y, W - 1, y, hexc('#12406a'))
# the tower of light being built: wireframe on the right, solid crystal at the base
tcol = hexc('#5ad8ff')
base_y = 140
levels = [(96, base_y, 26), (98, 118, 22), (100, 98, 18), (102, 80, 14), (104, 64, 10), (106, 50, 6)]
for i, (x, y, w) in enumerate(levels):
    nx, ny, nw = levels[i + 1] if i + 1 < len(levels) else (106, 30, 0)
    if i < 2:
        glass(C, [(x - w / 2, y), (x + w / 2, y), (nx + nw / 2, ny), (nx - nw / 2, ny)], hexc('#3a9ad8'), 0.7, 0, hexc('#bff4ff'))
    else:
        for a, b in (((x - w / 2, y), (nx - nw / 2, ny)), ((x + w / 2, y), (nx + nw / 2, ny)), ((x - w / 2, y), (x + w / 2, y)), ((x - w / 2, y), (nx + nw / 2, ny))):
            C.line(a[0], a[1], b[0], b[1], tcol)
C.line(106, 30, 106, 18, hexc('#ffffff'))
C.glow(106, 30, 14, hexc('#9ae8ff'), 0.5)
for x, y, w in levels:
    C.glow(x, y, 8, hexc('#5ad8ff'), 0.25)
# floating construction glyphs (geometric, no letters)
for k in range(8):
    x = rnd.randint(70, 124); y = rnd.randint(20, 130)
    r = rnd.randint(2, 4)
    if rnd.random() < 0.5:
        C.ellipse(x, y, r, r, tcol, cond=lambda X, Y, dx, dy: dx * dx + dy * dy > 0.45)
    else:
        C.line(x - r, y, x + r, y, tcol); C.line(x, y - r, x, y + r, tcol)

L1 = 1
cry = ramp('#2a5a8a', '#5a9ac8', '#9acfee', '#cdeeff', '#f4ffff')
coat = ramp('#141e30', '#22324e', '#34486e', '#4a6a9a', '#6a8abc')
brass = ramp('#4a2e10', '#8a5a1c', '#c8902e', '#f0c060', '#fff0b0')
cx = 46
# coat
shade_poly(C, [(10, H), (14, 132), (26, 116), (cx - 8, 108), (cx + 12, 108), (66, 116), (74, 130), (78, H)], coat, (0.7, -0.4, 0.6), L1)
C.poly([(cx - 8, 108), (cx - 14, 104), (cx - 2, 124)], coat[4], L1)
C.poly([(cx + 12, 108), (cx + 18, 104), (cx + 6, 124)], coat[3], L1)
C.line(cx + 2, 112, cx + 6, H, coat[0], L1)
for by in range(124, H, 10):
    C.rect(cx + 5, by, cx + 6, by + 1, brass[3], L1)
# backpack of tools behind the left shoulder
shade_poly(C, [(4, 100), (22, 98), (24, 140), (6, 142)], brass, (0.6, -0.5, 0.6), 2)
for gy in (110, 124):
    C.ellipse(13, gy, 4, 4, brass[0], 2); C.ellipse(13, gy, 2, 2, brass[4], 2)
    for a in range(0, 360, 60):
        C.set(13 + math.cos(math.radians(a)) * 5, gy + math.sin(math.radians(a)) * 5, brass[2], 2)
for k in range(3):
    C.line(8 + k * 5, 96 - k * 3, 8 + k * 5, 106, hexc('#8a9ab0'))
    C.set(8 + k * 5, 95 - k * 3, hexc('#bff4ff'))
# arm raised holding the staff towards the tower
capsule(C, 66, 124, 78, 104, 6, 5, coat, (0.7, -0.4, 0.6), L1)
capsule(C, 78, 104, 86, 86, 5, 4.5, coat, (0.7, -0.4, 0.6), L1)
ball(C, 87, 83, 4.5, 4.5, cry, (0.6, -0.5, 0.6), L1)
C.line(78, 118, 100, 44, brass[2], L1)
C.line(79, 118, 101, 44, brass[3], L1)
glass(C, [(100, 36), (104, 42), (100, 48), (96, 42)], hexc('#bff4ff'), 0.95, L1, hexc('#ffffff'))
C.glow(100, 42, 16, hexc('#9ae8ff'), 0.7)
# beam from the staff to the top of the tower
for k in range(30):
    t = k / 29
    C.set(100 + (106 - 100) * t, 42 + (30 - 42) * t, hexc('#ffffff'))
C.glow(103, 36, 10, hexc('#ffffff'), 0.3)
# other arm holding a rolled blueprint
capsule(C, 20, 124, 30, 146, 6, 5, coat, (0.7, -0.4, 0.6), L1)
capsule(C, 22, 150, 44, 146, 3.5, 3.5, ramp('#3a6a9a', '#6aa8d8', '#a8dcff', '#e0f6ff'), (0.6, -0.6, 0.5), L1)
# neck and head looking up at his work
glass(C, [(cx - 4, 96), (cx + 6, 96), (cx + 7, 110), (cx - 5, 110)], cry[2], 0.9, L1, cry[0])
crystal_head(C, cx + 2, 80, 1.35, cry, L1, eye=(160, 240, 255), look=2)
# goggles band and a pencil of light behind the "ear"
C.line(cx - 12, 70, cx + 16, 67, brass[2], L1)
C.line(cx - 12, 71, cx + 16, 68, brass[1], L1)
ball(C, cx + 8, 68, 4, 3, ramp('#1a3a5a', '#3a8ac8', '#9ae8ff', '#ffffff'), (0.5, -0.5, 0.6), L1)
finish(C, (1, 2), rim_dir=(1, -1), rim_col=hexc('#9ae8ff'), rim_k=0.55, out_dark=(2, 8, 24), out_k=0.65)
sparkles(C, 30, (60, 0, 127, 150), [hexc('#ffffff'), hexc('#9ae8ff')], seed=8, cross=0.3)
vignette(C, 0.3)
save(C, sys.argv[2])
