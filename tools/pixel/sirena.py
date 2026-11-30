"""Sirena Vael: a crystal dancer twirling with a pink cape among floating mirror shards."""
import sys, math, random
sys.path.insert(0, sys.argv[1])
from art import *
from sp_vae import *

C = Canvas()
rnd = random.Random(71)
C.vgrad(0, H - 1, ramp('#1a0a2a', '#2a1040', '#3a1a5a', '#2a2a6a', '#1a2a5a', '#0e1a3a'))
# cavern of pink and blue crystal clusters
def cluster(x, y, n, col, h):
    for k in range(n):
        ox = x + rnd.randint(-8, 8); hh = rnd.randint(h // 2, h); w = rnd.randint(3, 6)
        lean = rnd.uniform(-0.4, 0.4)
        glass(C, [(ox - w, y), (ox + lean * hh, y - hh), (ox + w, y)], col, 0.55, 0, mix(col, (255, 255, 255), 0.5))
cluster(10, 179, 6, hexc('#ff7ad8'), 60)
cluster(118, 179, 6, hexc('#5ad8ff'), 70)
cluster(30, 179, 4, hexc('#9a7aff'), 30)
cluster(100, 179, 4, hexc('#ff9ad8'), 34)
# stalactites
for x in range(0, W, 9):
    hh = rnd.randint(6, 22)
    glass(C, [(x, 0), (x + 4, hh), (x + 8, 0)], hexc('#6a4aaa'), 0.5, 0)
C.glow(64, 90, 60, hexc('#ff6ad0'), 0.25)
C.glow(64, 90, 40, hexc('#5ad8ff'), 0.2)

L1 = 1
cry = ramp('#2a5a9a', '#4a9ad8', '#7fd8ff', '#bff0ff', '#f0ffff')
cape = ramp('#5a0a3a', '#a02a6a', '#e0509a', '#ff8ac8', '#ffc8e8')
cx = 60
# flowing silk cape caught mid-twirl, billowing to the right with a wavy hem
pts = [(cx - 12, 104), (cx + 12, 102)]
for j in range(8):
    t = (j + 1) / 8
    pts.append((cx + 12 + t * 44, 102 - math.sin(t * math.pi) * 12 + t * 4))
for j in range(13):
    t = j / 12
    pts.append((cx + 56 - t * 70 + math.sin(t * 9) * 3, 120 + t * 42 + math.sin(t * 7) * 6))
pts += [(cx - 26, 150), (cx - 20, 120)]
shade_poly(C, pts, cape, (0.6, -0.6, 0.5), L1, bulge=0.5)
for k in range(5):
    for j in range(40):
        t = j / 39
        x = cx + 2 + k * 10 + t * (8 - k * 6) + math.sin(t * 4 + k) * 3
        y = 106 + t * (48 - k * 4)
        C.set(x, y, cape[1], L1); C.set(x + 1, y, cape[4], L1)
# body: slender crystal torso and skirt of shards
glass(C, [(cx - 13, 102), (cx + 13, 102), (cx + 6, 118), (cx + 10, 132), (cx - 10, 132), (cx - 6, 118)], cry[2], 0.9, L1, cry[0])
glass(C, [(cx - 10, 104), (cx, 118), (cx - 7, 132)], cry[1], 0.8, L1)
glass(C, [(cx + 10, 104), (cx, 118), (cx + 7, 132)], cry[4], 0.8, L1)
for k in range(7):
    a = -0.9 + k * 0.3
    glass(C, [(cx, 128), (cx + math.sin(a) * 34, 128 + math.cos(a) * 40), (cx + math.sin(a + 0.25) * 30, 128 + math.cos(a + 0.25) * 34)], cry[1 + k % 4], 0.75, L1, cry[4])
# arms: one high over her head, one reaching out
capsule(C, cx - 11, 106, cx - 20, 86, 4.6, 3.8, cry, (0.4, -0.6, 0.6), L1)
capsule(C, cx - 20, 86, cx - 10, 62, 3.8, 3, cry, (0.4, -0.6, 0.6), L1)
capsule(C, cx + 11, 106, cx + 28, 102, 4.6, 3.8, cry, (0.4, -0.6, 0.6), L1)
capsule(C, cx + 28, 102, cx + 44, 92, 3.8, 3, cry, (0.4, -0.6, 0.6), L1)
glass(C, [(cx + 44, 88), (cx + 50, 90), (cx + 45, 95)], cry[4], 0.9, L1)
glass(C, [(cx - 12, 58), (cx - 6, 60), (cx - 10, 65)], cry[4], 0.9, L1)
# neck and head tilted, a tiara of pink crystal
glass(C, [(cx - 3, 92), (cx + 3, 92), (cx + 4, 104), (cx - 4, 104)], cry[2], 0.85, L1, cry[0])
crystal_head(C, cx + 2, 80, 1.0, cry, L1, eye=(255, 220, 245), look=1)
for k in range(5):
    x = cx - 6 + k * 3
    glass(C, [(x, 66 - (2 if k == 2 else 0)), (x + 1.5, 58 - (4 if k == 2 else k % 2 * 2)), (x + 3, 66)], cape[3], 0.9, L1, cape[4])
# mirror shards with tiny reflections of her
for k in range(9):
    a = k / 9 * math.tau
    x = cx + math.cos(a) * 46; y = 100 + math.sin(a) * 52
    s = rnd.uniform(4, 7)
    pts = [(x, y - s * 1.5), (x + s, y - s * 0.2), (x + s * 0.4, y + s * 1.3), (x - s * 0.8, y + s * 0.4)]
    glass(C, pts, hexc('#d0e8ff'), 0.75, 2, hexc('#ffffff'))
    C.line(x - 1, y - 2, x + 1, y + 2, hexc('#ff8ac8'), 2)
    C.set(x, y - 3, hexc('#7fd8ff'), 2)
    C.glow(x, y, 8, hexc('#ffc8f0'), 0.25)
finish(C, (1, 2), rim_dir=(1, -1), rim_col=hexc('#ffd8f4'), rim_k=0.45, out_dark=(30, 6, 40), out_k=0.6)
sparkles(C, 40, (0, 0, 127, 178), [hexc('#ffffff'), hexc('#ffc8f0'), hexc('#bff4ff')], seed=5, cross=0.35)
vignette(C, 0.3)
save(C, sys.argv[2])
