"""Eco Cristalino: a small crystal creature crouched in a dark cave, cradling a dim gem under an eclipse glow."""
import sys, math, random
sys.path.insert(0, sys.argv[1])
from art import *
from sp_vae import *

C = Canvas()
rnd = random.Random(91)
C.vgrad(0, H - 1, ramp('#02040a', '#050a16', '#081224', '#0a1830', '#06101e', '#030812'))
# the cave mouth shows an eclipse: a black disc with a bright corona
C.glow(64, 46, 40, hexc('#3a7aff'), 0.4)
for a in range(360):
    r = 17 + (math.sin(a * 0.37) * 1.5 if a % 7 else 3)
    C.set(64 + math.cos(math.radians(a)) * r, 46 + math.sin(math.radians(a)) * r, hexc('#bff0ff'))
C.ellipse(64, 46, 16, 16, hexc('#02040a'))
C.ellipse(64, 46, 18.5, 18.5, hexc('#e0faff'), cond=lambda x, y, dx, dy: dx * dx + dy * dy > 0.88)
# cave walls framing the scene
rock = ramp('#05070e', '#0a0e1a', '#121a2a', '#1c2840')
C.poly([(0, 0), (40, 0), (30, 30), (26, 70), (34, 110), (20, 179), (0, 179)], rock[1])
C.poly([(128, 0), (86, 0), (98, 30), (102, 70), (94, 110), (110, 179), (128, 179)], rock[1])
for k in range(30):
    x = rnd.choice([rnd.randint(0, 30), rnd.randint(96, 127)]); y = rnd.randint(0, 178)
    C.line(x, y, x + rnd.randint(2, 6), y + rnd.randint(-1, 1), rock[2])
# glowing crystal veins in the walls
for (x, y) in ((10, 40), (18, 90), (110, 60), (116, 120), (6, 140)):
    glass(C, [(x, y), (x + 3, y - 9), (x + 6, y)], hexc('#3ab8e8'), 0.8, 0, hexc('#9ae8ff'))
    C.glow(x + 3, y - 4, 8, hexc('#3ab8e8'), 0.35)
# cave floor
C.poly([(0, 150), (40, 140), (90, 142), (128, 150), (128, 179), (0, 179)], rock[2])
C.line(0, 150, 40, 140, rock[3]); C.line(40, 140, 90, 142, rock[3]); C.line(90, 142, 128, 150, rock[3])

L1 = 1
cry = ramp('#1a4a7a', '#2a7ab0', '#5ac0e8', '#9ae0f8', '#d8f8ff')
cx = 64
# small crouched body: knees up, arms wrapped around a gem
glass(C, [(cx - 22, 150), (cx - 16, 118), (cx, 110), (cx + 16, 118), (cx + 22, 150)], cry[1], 0.9, L1, cry[0])
glass(C, [(cx - 16, 118), (cx, 110), (cx - 4, 140)], cry[2], 0.9, L1)
glass(C, [(cx + 16, 118), (cx, 110), (cx + 4, 140)], cry[3], 0.85, L1)
# knees
glass(C, [(cx - 22, 150), (cx - 18, 128), (cx - 8, 132), (cx - 10, 152)], cry[2], 0.9, L1, cry[4])
glass(C, [(cx + 22, 150), (cx + 18, 128), (cx + 8, 132), (cx + 10, 152)], cry[3], 0.9, L1, cry[4])
# the gem it protects, glowing faintly between its hands
C.glow(cx, 128, 22, hexc('#5ae0ff'), 0.7)
glass(C, [(cx, 119), (cx + 7, 128), (cx, 137), (cx - 7, 128)], hexc('#9af0ff'), 0.95, 0, hexc('#ffffff'))
glass(C, [(cx, 119), (cx + 7, 128), (cx, 128)], hexc('#e8ffff'), 0.9, 0)
capsule(C, cx - 16, 120, cx - 6, 130, 3.5, 3, cry, (0.0, -0.4, 0.8), L1)
capsule(C, cx + 16, 120, cx + 6, 130, 3.5, 3, cry, (0.0, -0.4, 0.8), L1)
# big head peeking over the gem with huge glowing eyes
crystal_head(C, cx, 98, 1.05, cry, L1, eye=(120, 240, 255))
for ex in (-6, 6):
    C.ellipse(cx + ex, 99, 3, 2.5, hexc('#9af8ff'), L1)
    C.ellipse(cx + ex, 99, 1.4, 1.2, hexc('#ffffff'), L1)
# crystal spikes on its back like a tiny hedgehog
for k in range(5):
    a = -2.4 + k * 0.4
    glass(C, [(cx + math.cos(a) * 14, 104 + math.sin(a) * 10), (cx + math.cos(a) * 26, 104 + math.sin(a) * 22), (cx + math.cos(a + 0.2) * 15, 104 + math.sin(a + 0.2) * 10)], cry[3], 0.85, L1, cry[4])
finish(C, (1, 2), rim_dir=(0, -1), rim_col=hexc('#bff0ff'), rim_k=0.5, out_dark=(0, 4, 12), out_k=0.7)
sparkles(C, 24, (20, 60, 108, 160), [hexc('#9af0ff'), hexc('#ffffff')], seed=6, cross=0.25)
vignette(C, 0.4)
save(C, sys.argv[2])
