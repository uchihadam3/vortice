"""Diplomata Sora: a calm diplomat in white robes with a sealed scroll, in a sunny market of many species."""
import sys, math, random
sys.path.insert(0, sys.argv[1])
from art import *

C = Canvas()
rnd = random.Random(31)
# ---------- bright amber day sky with the big moon pale in daylight
C.vgrad(0, 80, ramp('#5a8ab8', '#7aa6c8', '#a8c4d0', '#e4d4b8', '#f6dcb0'))
C.moon(96, 22, 12, hexc('#f4eef8'), hexc('#c8c0dc'), hexc('#ffffff'), phase=(-0.4, -0.3), craters=3, seed=8)
for k in range(5):  # soft clouds
    cx0 = rnd.randint(0, W); cy0 = rnd.randint(8, 40)
    for j in range(4):
        C.ellipse(cx0 + j * 6, cy0 + (j % 2) * 2, 7, 3.5, mix(hexc('#ffffff'), C.get(min(W - 1, cx0), cy0), 0.25))
# far towers of Porto Âmbar
for x0, w, h in ((4, 8, 30), (14, 6, 42), (100, 10, 36), (114, 7, 26), (52, 6, 20)):
    C.rect(x0, 80 - h, x0 + w, 80, hexc('#b49a90'))
    C.rect(x0, 80 - h, x0 + 1, 80, hexc('#d8c0b0'))
    C.ellipse(x0 + w / 2, 80 - h, w / 2 + 1, 4, hexc('#c88a5a'), cond=lambda X, Y, dx, dy: dy < 0)
# ---------- market stalls with striped awnings
C.vgrad(80, H - 1, ramp('#c8a080', '#b08868', '#8a6650', '#5a4034'))
def awning(x0, x1, y0, c1, c2):
    for x in range(x0, x1 + 1):
        c = c1 if ((x - x0) // 4) % 2 == 0 else c2
        C.line(x, y0, x, y0 + 8, c)
        if (x - x0) % 8 == 3:
            C.set(x, y0 + 9, c)
    C.line(x0, y0, x1, y0, mix(c1, (0, 0, 0), 0.4))
    C.rect(x0, y0 + 9, x0 + 1, y0 + 34, hexc('#5a3a28'))
    C.rect(x1 - 1, y0 + 9, x1, y0 + 34, hexc('#5a3a28'))
    C.rect(x0, y0 + 26, x1, y0 + 34, hexc('#7a5038'))
    for k in range(8):   # strange fruits and goods
        fx = rnd.randint(x0 + 2, x1 - 2)
        C.ellipse(fx, y0 + 24, 2.2, 2, rnd.choice([hexc('#e84a5a'), hexc('#7ae05a'), hexc('#5ac8f0'), hexc('#ffc040'), hexc('#c070f0')]))
awning(0, 30, 74, hexc('#d0403a'), hexc('#f4e8d8'))
awning(92, 127, 70, hexc('#2a9a9a'), hexc('#f0c050'))
awning(36, 58, 84, hexc('#8a4ac0'), hexc('#f4e8d8'))
# other species shopping, as soft silhouettes
sil = hexc('#8a6a68')
C.ellipse(20, 118, 5, 6, sil); C.rect(16, 122, 24, 140, sil)                     # Murk with a top hat
C.rect(16, 108, 24, 110, sil); C.rect(18, 102, 22, 108, sil)
C.ellipse(17, 114, 1.5, 1.5, hexc('#c8b090')); C.ellipse(23, 114, 1.5, 1.5, hexc('#c8b090'))
C.poly([(104, 140), (108, 104), (112, 96), (116, 104), (120, 140)], hexc('#9ab8c8'))   # tall Vael, crystal
C.poly([(110, 104), (112, 96), (114, 104)], hexc('#d8f0ff'))
C.ellipse(46, 100, 7, 5, hexc('#b090c8'), cond=lambda X, Y, dx, dy: dy < 0.3)        # floating Nhul
for t in range(4):
    C.line(41 + t * 3, 102, 40 + t * 3, 112 + t % 2 * 3, hexc('#b090c8'))
C.glow(46, 100, 10, hexc('#e0c0ff'), 0.25)
# warm light haze
C.glow(70, 60, 70, hexc('#fff0d0'), 0.18)

# ---------- Sora (layer 1)
L1 = 1
skin = ramp('#2a140c', '#4a2818', '#6e4028', '#8e5a3a', '#b07a54')
robe = ramp('#8a8070', '#b4aa98', '#d8d0c0', '#eee8dc', '#ffffff')
gold = ramp('#6a4410', '#a8701c', '#e0a838', '#ffd870', '#fff4c0')
teal = ramp('#0e3a40', '#1a5a62', '#2a8088', '#4aa8b0')
hair = ramp('#08060a', '#16101a', '#2a2030', '#40344a')
Lk = (-0.55, -0.6, 0.6)   # sun from the upper left
cx = 64
# cape behind, flowing to the right
shade_poly(C, [(cx - 32, 114), (cx + 30, 112), (cx + 50, H), (cx - 40, H)], teal, Lk, L1)
for k in range(5):
    C.line(cx - 24 + k * 14, 124, cx - 30 + k * 18, H, teal[1], L1)
# robe
shade_poly(C, [(cx - 32, H), (cx - 28, 122), (cx - 12, 108), (cx + 12, 108), (cx + 28, 122), (cx + 32, H)], robe, Lk, L1)
# gold-trimmed sash crossing the robe
C.poly([(cx - 24, 128), (cx - 18, 124), (cx + 24, 170), (cx + 18, 176)], gold[2], L1)
C.line(cx - 18, 124, cx + 24, 170, gold[4], L1)
for k in range(5):
    C.set(cx - 14 + k * 8, 132 + k * 9, teal[2], L1)
# collar
C.poly([(cx - 12, 108), (cx, 120), (cx + 12, 108), (cx + 8, 104), (cx, 112), (cx - 8, 104)], gold[3], L1)
# arms holding the scroll across the chest
capsule(C, cx - 22, 132, cx - 6, 148, 7, 6, robe, Lk, L1)
capsule(C, cx + 22, 132, cx + 8, 150, 7, 6, robe, Lk, L1)
# scroll with a red seal and ribbon
capsule(C, cx - 18, 146, cx + 22, 152, 4.5, 4.5, ramp('#a89070', '#d0bc98', '#ece0c4', '#fff8e8'), Lk, L1)
ball(C, cx - 19, 146, 2.8, 5, ramp('#6a4a2a', '#9a7040', '#c89a5a'), Lk, L1)
ball(C, cx + 23, 152, 2.8, 5, ramp('#6a4a2a', '#9a7040', '#c89a5a'), Lk, L1)
ball(C, cx + 2, 150, 4, 4, ramp('#5a0a10', '#9a1a20', '#d0303a', '#ff6a6a'), Lk, L1)
C.set(cx + 1, 149, hexc('#ffb0b0'), L1)
C.line(cx + 1, 153, cx - 2, 162, hexc('#d0303a'), L1); C.line(cx + 3, 153, cx + 5, 161, hexc('#a01a20'), L1)
ball(C, cx - 6, 148, 4, 3.5, skin, Lk, L1); ball(C, cx + 9, 150, 4, 3.5, skin, Lk, L1)   # hands
# neck
C.rect(cx - 5, 100, cx + 5, 108, skin[2], L1)
C.rect(cx + 1, 100, cx + 5, 107, skin[1], L1)
# head wrapped in a teal-and-gold headdress
ball(C, cx, 86, 15, 17, skin, Lk, L1, band=0.0)
ball(C, cx, 70, 16, 9, teal, Lk, L1, cond=lambda x, y, dx, dy: dy < 0.55)
C.line(cx - 15, 74, cx + 15, 74, gold[3], L1)
C.line(cx - 14, 75, cx + 14, 75, gold[1], L1)
ball(C, cx, 66, 4, 4, ramp('#0a5a40', '#1aa070', '#5af0b0', '#d0fff0'), Lk, L1)   # jewel
C.set(cx - 1, 65, (255, 255, 255), L1)
# short hair at temples
C.rect(cx - 14, 76, cx - 12, 88, hair[1], L1); C.rect(cx + 12, 76, cx + 14, 88, hair[1], L1)
# serene face: half-closed wise eyes, slight smile
for ex in (cx - 6, cx + 6):
    C.rect(ex - 2, 86, ex + 2, 86, hexc('#1a0a08'), L1)
    C.rect(ex - 1, 87, ex + 1, 87, hexc('#f0e0d0'), L1)
    C.set(ex, 87, hexc('#3a2010'), L1)
    C.line(ex - 3, 82, ex + 2, 82, hair[0], L1)
C.line(cx - 1, 89, cx - 1, 94, skin[1], L1)
C.set(cx - 2, 95, skin[0], L1); C.set(cx + 1, 95, skin[0], L1)
C.line(cx - 3, 99, cx + 3, 99, hexc('#5a1a1a'), L1)
C.set(cx - 4, 98, hexc('#5a1a1a'), L1); C.set(cx + 4, 98, hexc('#5a1a1a'), L1)
C.line(cx - 2, 100, cx + 2, 100, skin[3], L1)
# gold earrings
for ex in (cx - 14, cx + 14):
    C.ellipse(ex, 94, 1.6, 2.6, gold[3], L1)
    C.set(ex, 93, gold[4], L1)
finish(C, (1,), rim_dir=(-1, -1), rim_col=hexc('#fff4d8'), rim_k=0.45)
sparkles(C, 14, (0, 40, 127, 120), [hexc('#fff8e0'), hexc('#ffe0a0')], seed=4, cross=0.2)
vignette(C, 0.25)
save(C, sys.argv[2])
