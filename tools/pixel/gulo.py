"""Gulo, o Mercador: a grinning top-hatted merchant frog showing off a gem at his trinket stall."""
import sys, math, random
sys.path.insert(0, sys.argv[1])
from art import *
from sp_mur import *

C = Canvas()
rnd = random.Random(171)
C.vgrad(0, H - 1, ramp('#1a0e08', '#2e1a0e', '#4a2a14', '#5a3418', '#3a2010', '#1e1008'))
# stall back wall with shelves of curiosities
for sy in (40, 70, 100):
    C.rect(0, sy, W - 1, sy + 2, hexc('#6a4020')); C.line(0, sy, W - 1, sy, hexc('#9a6a3a'))
    for k in range(10):
        x = 4 + k * 12 + rnd.randint(-2, 2)
        kind = rnd.randint(0, 3)
        col = rnd.choice([hexc('#5ad8ff'), hexc('#ff6a8a'), hexc('#ffd060'), hexc('#9aff6a'), hexc('#c06aff')])
        if kind == 0:   # potion bottle
            C.rect(x, sy - 8, x + 4, sy - 1, col); C.rect(x + 1, sy - 11, x + 3, sy - 8, hexc('#d8d0c0'))
            C.set(x + 1, sy - 7, hexc('#ffffff'))
        elif kind == 1:  # orb on a stand
            C.ellipse(x + 2, sy - 5, 3, 3, col); C.set(x + 1, sy - 6, hexc('#ffffff')); C.rect(x, sy - 2, x + 4, sy - 1, hexc('#8a6a3a'))
        elif kind == 2:  # little idol
            C.rect(x, sy - 9, x + 4, sy - 1, hexc('#a88a5a')); C.set(x + 1, sy - 7, col); C.set(x + 3, sy - 7, col)
        else:            # scroll
            C.rect(x - 1, sy - 4, x + 6, sy - 1, hexc('#e8d8b0')); C.set(x + 2, sy - 3, hexc('#c83a3a'))
# hanging lanterns and charms
for x in (16, 64, 112):
    C.line(x, 0, x, 14, hexc('#3a2010'))
    C.ellipse(x, 18, 4, 5, hexc('#ffb050')); C.set(x - 1, 16, hexc('#fff0c0'))
    C.glow(x, 18, 26, hexc('#ffa040'), 0.5)
# counter in front
C.rect(0, 150, W - 1, H - 1, hexc('#4a2a14'))
C.line(0, 150, W - 1, 150, hexc('#9a6a3a'))
for k in range(6):   # coins on the counter
    x = rnd.randint(4, 40); C.ellipse(x, 156 + rnd.randint(0, 6), 2.5, 1.3, hexc('#ffd060'))

L1 = 1
skin = frog_skin('#3f8f4a')
coat = ramp('#2a1006', '#4a1e0c', '#6a3a1c', '#8a5430', '#aa7048')
hat = ramp('#0c0a0c', '#1a1618', '#2c2628', '#423a3c')
gold = ramp('#6a4410', '#a8701c', '#e0a838', '#ffd870', '#fff4c0')
cx = 58
Lk = (0.6, -0.5, 0.6)
# plump body in a waistcoat behind the counter
shade_poly(C, [(8, 150), (14, 124), (30, 110), (cx - 10, 104), (cx + 12, 104), (86, 110), (102, 124), (108, 150)], coat, Lk, L1)
shade_poly(C, [(cx - 10, 108), (cx + 12, 108), (cx + 16, 150), (cx - 14, 150)], ramp('#3a5a1a', '#5a7a2a', '#7a9a3a', '#9aba5a'), Lk, L1)
for by in (116, 126, 136, 146):
    C.rect(cx, by, cx + 1, by + 1, gold[3], L1)
C.line(cx - 6, 122, cx + 10, 130, gold[2], L1); C.line(cx + 10, 130, cx + 14, 126, gold[2], L1)   # watch chain
ball(C, cx + 15, 126, 2.5, 2.5, gold, Lk, L1)
# arm thrusting the gem towards us
capsule(C, 92, 116, 104, 96, 6, 5, coat, Lk, L1)
ball(C, 104, 90, 6, 5, skin, Lk, L1)
for k in range(4):
    capsule(C, 102 + k * 2, 88, 101 + k * 3, 80 - (k % 2) * 2, 1.4, 1.1, skin, Lk, L1)
C.glow(104, 76, 26, hexc('#ff5aa0'), 0.6)
gem = [(98, 76), (104, 68), (110, 76), (104, 86)]
C.poly(gem, hexc('#e0207a'), 2)
C.poly([(98, 76), (104, 68), (104, 78)], hexc('#ff8ac8'), 2)
C.poly([(104, 68), (110, 76), (104, 78)], hexc('#ffc8e8'), 2)
C.set(102, 72, hexc('#ffffff'), 2)
for a in range(0, 360, 45):
    C.line(104 + math.cos(math.radians(a)) * 10, 77 + math.sin(math.radians(a)) * 10, 104 + math.cos(math.radians(a)) * 14, 77 + math.sin(math.radians(a)) * 14, hexc('#ffd0ec'))
# other hand rubbing a coin
capsule(C, 24, 116, 22, 140, 6, 5, coat, Lk, L1)
ball(C, 24, 142, 5, 4, skin, Lk, L1)
C.ellipse(28, 140, 3, 3, gold[3], L1)
# head: big grin, a monocle
frog_head(C, cx + 2, 88, 1.2, skin, L1, iris=(255, 190, 40), L=Lk, mood='grin', look=2, seed=5)
C.ellipse(cx + 13, 78, 6.5, 6.5, gold[3], L1, cond=lambda x, y, dx, dy: dx * dx + dy * dy > 0.7)
C.line(cx + 19, 80, cx + 22, 100, gold[2], L1)
# tall top hat with a band and a feather
shade_poly(C, [(cx - 12, 70), (cx - 10, 36), (cx + 14, 34), (cx + 16, 70)], hat, Lk, L1)
C.rect(cx - 12, 60, cx + 16, 65, hexc('#8a1a20'), L1)
C.line(cx - 12, 60, cx + 16, 60, hexc('#c83a3a'), L1)
ball(C, cx + 2, 71, 21, 3, hat, Lk, L1)
capsule(C, cx + 14, 62, cx + 26, 36, 2, 1, ramp('#2a8a8a', '#3ad0c0', '#8affe8'), Lk, L1)
finish(C, (1, 2), rim_dir=(1, -1), rim_col=hexc('#ffd890'), rim_k=0.55, out_dark=(10, 4, 0), out_k=0.8)
sparkles(C, 22, (70, 50, 127, 110), [hexc('#ffd0ec'), hexc('#ffffff'), hexc('#ffd860')], seed=9, cross=0.35)
vignette(C, 0.35)
save(C, sys.argv[2])
