"""Rainha Kherra: the immense Ossari queen, crowned, on her throne in a golden hive hall."""
import sys, math, random
sys.path.insert(0, sys.argv[1])
from art import *
from sp_oss import *

C = Canvas()
rnd = random.Random(111)
C.vgrad(0, H - 1, ramp('#1a0a02', '#2e1404', '#4a2208', '#6a340c', '#4a2208', '#2a1204'))
# honeycomb walls glowing amber
def hexagon(x, y, r, col, fill=None):
    pts = [(x + math.cos(math.radians(60 * k + 30)) * r, y + math.sin(math.radians(60 * k + 30)) * r) for k in range(6)]
    if fill:
        C.poly(pts, fill)
    for k in range(6):
        a, b = pts[k], pts[(k + 1) % 6]
        C.line(a[0], a[1], b[0], b[1], col)
for row in range(14):
    for colm in range(10):
        x = colm * 14 + (7 if row % 2 else 0); y = row * 12
        lit = rnd.random()
        fill = mix(hexc('#ffb040'), hexc('#5a2a08'), 0.35 + lit * 0.6) if lit < 0.45 else hexc('#3a1a06')
        hexagon(x, y, 7.6, hexc('#2a1204'), fill)
        if lit < 0.2:
            C.glow(x, y, 9, hexc('#ffb040'), 0.35)
C.glow(64, 70, 70, hexc('#ffb040'), 0.15)
# throne: a great amber shell behind her
throne = ramp('#120802', '#24100a', '#3a1c0c', '#5a2e12', '#7a4418')
shade_poly(C, [(14, 179), (10, 70), (30, 30), (64, 18), (98, 30), (118, 70), (114, 179)], throne, (0.4, -0.6, 0.6), 0, bulge=0.7)
for k in range(9):
    a = math.pi + k / 8 * math.pi
    C.line(64, 120, 64 + math.cos(a) * 56, 120 + math.sin(a) * 100, throne[1])

L1 = 1
ch = chitin(0.12)
red = ramp('#2a0404', '#5a0a08', '#8a1a10', '#b8341c', '#e0603a')
gold = ramp('#5a3008', '#a86a14', '#e8a82a', '#ffd860', '#fff4c0')
cx = 64
# royal mantle spreading wide
shade_poly(C, [(6, 179), (14, 130), (34, 110), (cx - 10, 104), (cx + 10, 104), (94, 110), (114, 130), (122, 179)], red, (0.4, -0.6, 0.6), L1)
for k in range(7):
    C.line(cx - 40 + k * 13, 128, cx - 52 + k * 17, 179, red[1], L1)
C.line(14, 130, 34, 110, gold[3], L1); C.line(114, 130, 94, 110, gold[3], L1)
for x in range(12, 118, 6):   # gold hem pattern
    C.set(x, 176, gold[3], L1); C.set(x + 2, 175, gold[2], L1)
# chitin torso with plates and a jewelled gorget
plates(C, cx, 104, 150, 14, 10, ch, L1, n=4)
ball(C, cx, 108, 14, 6, gold, (0.4, -0.6, 0.6), L1)
for k in range(5):
    ball(C, cx - 10 + k * 5, 110, 1.6, 1.6, ramp('#2a8a5a', '#5af0a0', '#d0ffe8'), (0.3, -0.6, 0.7), L1)
# four arms: two raised holding the sceptre, two folded
capsule(C, cx + 16, 112, cx + 30, 128, 4, 3.5, ch, (0.4, -0.6, 0.6), L1)
capsule(C, cx + 30, 128, cx + 36, 104, 3.5, 3, ch, (0.4, -0.6, 0.6), L1)
capsule(C, cx - 16, 112, cx - 28, 132, 4, 3.5, ch, (0.4, -0.6, 0.6), L1)
capsule(C, cx - 28, 132, cx - 10, 140, 3.5, 3, ch, (0.4, -0.6, 0.6), L1)
capsule(C, cx - 14, 120, cx - 24, 146, 3.5, 3, ch, (0.4, -0.6, 0.6), L1)
capsule(C, cx + 14, 120, cx + 22, 150, 3.5, 3, ch, (0.4, -0.6, 0.6), L1)
# sceptre topped with a glowing amber hex
C.line(cx + 37, 170, cx + 40, 56, gold[2], L1); C.line(cx + 38, 170, cx + 41, 56, gold[4], L1)
C.glow(cx + 40, 50, 16, hexc('#ffc060'), 0.6)
pts = [(cx + 40 + math.cos(math.radians(60 * k)) * 6, 50 + math.sin(math.radians(60 * k)) * 6) for k in range(6)]
C.poly(pts, hexc('#ffd070'), L1)
C.poly([(p[0] * 0.5 + (cx + 40) * 0.5, p[1] * 0.5 + 25) for p in pts], hexc('#fff4c0'), L1)
# neck and spiked pauldrons
ball(C, cx, 98, 7, 6, ch, (0.4, -0.6, 0.6), L1)
for sx in (-1, 1):
    ball(C, cx + sx * 22, 108, 11, 7, ch, (0.4, -0.6, 0.6), L1)
    for k in range(3):
        x0 = cx + sx * (16 + k * 6)
        C.poly([(x0 - 2, 104), (x0 + sx * 4, 92 - k * 2), (x0 + 2, 104)], ch[4], L1)
# head: big, regal, red eyes
bug_head(C, cx, 82, 1.5, ch, L1, eye=(255, 60, 50), L=(0.4, -0.6, 0.6))
# crown of gold spikes with gems
for k in range(7):
    x = cx - 12 + k * 4
    hh = 10 + (6 if k == 3 else (3 if k in (2, 4) else 0))
    C.poly([(x - 2, 68), (x, 68 - hh), (x + 2, 68)], gold[3], L1)
    C.line(x, 68 - hh, x, 67, gold[4], L1)
C.rect(cx - 14, 67, cx + 14, 70, gold[2], L1)
C.line(cx - 14, 67, cx + 14, 67, gold[4], L1)
ball(C, cx, 58, 2.5, 2.5, ramp('#5a0a40', '#c02a8a', '#ff8ad8', '#ffffff'), (0.3, -0.6, 0.7), L1)
finish(C, (1,), rim_dir=(1, -1), rim_col=hexc('#ffd890'), rim_k=0.5, out_dark=(14, 4, 0), out_k=0.75)
sparkles(C, 30, (0, 0, 127, 178), [hexc('#ffe0a0'), hexc('#fff4d0')], seed=12, cross=0.2)
vignette(C, 0.35)
save(C, sys.argv[2])
