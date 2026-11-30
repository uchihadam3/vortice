"""Lina, Aprendiz: young card apprentice lifting a glowing card on a lantern-lit street at blue hour."""
import sys, math, random
sys.path.insert(0, sys.argv[1])
from art import *

C = Canvas()
rnd = random.Random(21)
# ---------- blue-hour sky
C.vgrad(0, 92, ramp('#0c1430', '#16264a', '#24406a', '#3c6488', '#6e8aa0', '#d8a888', '#f4c49a'))
C.stars(45, 50, seed=3)
C.moon(30, 26, 11, hexc('#f0e4f8'), hexc('#8a80b0'), hexc('#ffffff'), phase=(0.6, -0.3), craters=4, seed=2)
C.glow(30, 26, 24, hexc('#4a5a9a'), 0.3)
C.moon(84, 14, 4, hexc('#8fe8e0'), hexc('#2a7a80'), hexc('#e0fff8'), phase=(-0.5, -0.5), craters=1, seed=5)
# ---------- street in perspective: houses on both sides, vanishing near x=64,y=96
wall_l = ramp('#1a1430', '#2a1e40', '#3a2a50', '#4e3a62')
wall_r = ramp('#24182e', '#36243e', '#4a3250', '#604262')
def house(x0, x1, ytop, col, roof, win):
    C.rect(x0, ytop, x1, 140, col)
    # onion-dome or pointed roof, Auren style
    if roof == 0:
        C.ellipse((x0 + x1) / 2, ytop, (x1 - x0) / 2 + 1, (x1 - x0) / 2.6, mix(col, (0, 0, 0), 0.25), cond=lambda X, Y, dx, dy: dy < 0)
        C.line((x0 + x1) // 2, ytop - (x1 - x0) // 2 - 4, (x0 + x1) // 2, ytop - (x1 - x0) // 3, mix(col, (0, 0, 0), 0.3))
    else:
        C.poly([(x0 - 2, ytop), (x1 + 2, ytop), ((x0 + x1) / 2, ytop - 9)], mix(col, (0, 0, 0), 0.25))
    for k in range(win):
        wx = rnd.randint(x0 + 2, max(x0 + 2, x1 - 4)); wy = rnd.randint(ytop + 3, ytop + 24)
        if rnd.random() < 0.75:
            C.ellipse(wx + 1.5, wy + 2, 1.8, 2.4, hexc('#ffb860'))
            C.glow(wx + 1.5, wy + 2, 6, hexc('#ff9a40'), 0.35)
        else:
            C.rect(wx, wy, wx + 2, wy + 3, hexc('#1a1020'))
for i, (x0, x1, yt) in enumerate([(0, 16, 54), (14, 30, 66), (28, 42, 76), (40, 52, 84)]):
    house(x0, x1, yt, wall_l[min(3, i)], i % 2, 4 - i // 2)
for i, (x0, x1, yt) in enumerate([(110, 127, 50), (96, 112, 62), (84, 98, 74), (74, 86, 84)]):
    house(x0, x1, yt, wall_r[min(3, i)], (i + 1) % 2, 4 - i // 2)
# street floor with cobbles catching the lantern light
C.vgrad(96, H - 1, ramp('#3a2a3a', '#2c2030', '#201828', '#16101e'))
for y in range(98, H, 3):
    off = (y // 3) % 2 * 3
    for x in range(off, W, 6):
        C.set(x, y, mix(C.get(x, y), hexc('#7a5060'), 0.35))
# string of lanterns across the street
for (ax, ay, bx, by) in ((0, 58, 127, 54), (10, 72, 118, 70)):
    for k in range(60):
        t = k / 59
        x = ax + (bx - ax) * t; y = ay + (by - ay) * t + math.sin(t * math.pi) * 8
        C.set(x, y, hexc('#2a1a24'))
    for k in range(1, 7):
        t = k / 7
        x = ax + (bx - ax) * t; y = ay + (by - ay) * t + math.sin(t * math.pi) * 8
        col = rnd.choice([hexc('#ffb050'), hexc('#ff7a60'), hexc('#80e0ff')])
        C.glow(x, y + 2, 9, col, 0.45)
        C.ellipse(x, y + 2, 1.6, 2.2, col)
        C.set(x, y + 1, (255, 240, 210))
# warm haze down the street
C.glow(64, 100, 40, hexc('#ff9a60'), 0.25)

# ---------- Lina (layer 1)
L1 = 1
skin = ramp('#7a4430', '#b4724e', '#dc9e76', '#f0c09a', '#ffe0c0')
hair = ramp('#1a0e10', '#2e1a18', '#4a2a22', '#6a3c2c', '#8a5236')
jack = ramp('#4a1410', '#7a2418', '#a8402a', '#c8603a', '#e8885a')
scarf = ramp('#7a2a08', '#b4500e', '#e47a18', '#ffa83a', '#ffd070')
shirt = ramp('#5a5060', '#8a8090', '#b8b0bc', '#e0dae0')
Lk = (0.7, -0.4, 0.55)   # light comes from the glowing card on the right
cx = 58
# torso / jacket
shade_poly(C, [(18, H), (24, 138), (36, 124), (cx - 8, 116), (cx + 10, 116), (84, 124), (94, 140), (98, H)], jack, Lk, L1)
shade_poly(C, [(cx - 7, 122), (cx + 9, 122), (cx + 6, 160), (cx - 4, 160)], shirt, Lk, L1)
# jacket opening edges and buttons
C.line(cx - 8, 124, cx - 5, 170, jack[0], L1)
C.line(cx + 10, 124, cx + 8, 170, jack[0], L1)
for by in (140, 150, 160):
    C.set(cx + 9, by, hexc('#ffd070'), L1)
# jacket folds, collar and pocket
for (a, b, c2, d) in ((40, 140, 46, 176), (74, 136, 70, 174), (28, 150, 34, 178)):
    C.line(a, b, c2, d, jack[1], L1)
C.poly([(cx - 8, 116), (cx - 16, 122), (cx - 10, 136)], jack[3], L1)
C.poly([(cx + 10, 116), (cx + 18, 121), (cx + 12, 134)], jack[4], L1)
C.rect(70, 152, 82, 160, jack[1], L1); C.line(70, 152, 82, 152, jack[3], L1)
C.rect(94, 116, 103, 119, scarf[2], L1)   # cuff
# satchel strap with a card pouch
C.line(30, 128, cx + 24, H, hexc('#3a2418'), L1)
C.line(31, 128, cx + 25, H, hexc('#5a3a24'), L1)
# left arm resting (viewer's left)
capsule(C, 30, 132, 26, 170, 8, 7, jack, Lk, L1)
# right arm raised, holding the card near her face
capsule(C, 88, 134, 100, 112, 7, 6, jack, Lk, L1)
capsule(C, 100, 112, 96, 92, 5.5, 5, jack, Lk, L1)
ball(C, 96, 88, 5, 5.5, skin, Lk, L1)            # hand
C.line(93, 85, 93, 90, skin[1], L1)
# the glowing magical card held between fingers
card_pts = [(97, 66), (110, 69), (106, 90), (93, 87)]
C.poly(card_pts, hexc('#1a2a4a'), L1)
C.poly([(98, 68), (108, 70.5), (105, 88), (95, 86)], hexc('#3a6aaa'), L1)
C.ellipse(101.5, 78, 3.4, 4, hexc('#9ae8ff'), L1)
C.ellipse(101.5, 78, 1.6, 2, hexc('#ffffff'), L1)
C.line(97, 66, 110, 69, hexc('#ffd070'), L1)
C.line(110, 69, 106, 90, hexc('#ffd070'), L1)
# fingers over the card edge
C.rect(94, 84, 96, 86, skin[3], L1)
# neck
C.rect(cx - 4, 100, cx + 6, 114, skin[1], L1)
C.rect(cx + 1, 100, cx + 6, 112, skin[2], L1)
# scarf wrapped high, one end flowing
shade_poly(C, [(cx - 15, 104), (cx + 17, 102), (cx + 19, 116), (cx + 2, 122), (cx - 17, 118)], scarf, Lk, L1)
shade_poly(C, [(cx - 12, 114), (cx - 2, 118), (cx - 8, 146), (cx - 16, 144)], scarf, Lk, L1)
for k in range(4):
    C.line(cx - 12 + k * 7, 105, cx - 10 + k * 7, 118, scarf[1], L1)
C.line(cx - 15, 145, cx - 7, 147, scarf[0], L1)
# hair back mass and ponytail swinging left
ball(C, cx, 80, 19, 21, hair, Lk, L1)
capsule(C, cx - 12, 74, cx - 25, 104, 6.5, 3, hair, Lk, L1)
capsule(C, cx - 25, 104, cx - 22, 116, 3, 1.5, hair, Lk, L1)
ball(C, cx - 14, 74, 4, 4, ramp('#e47a18', '#ffa83a', '#ffd070'), Lk, L1)   # hair tie
# face
ball(C, cx + 2, 86, 15, 17, skin, (0.45, -0.35, 0.85), L1, band=0.0)
# bangs
for k, (x0, y0, x1, y1) in enumerate([(cx - 12, 70, cx - 6, 84), (cx - 6, 68, cx - 1, 80), (cx, 68, cx + 5, 79), (cx + 5, 69, cx + 11, 80), (cx + 10, 71, cx + 14, 84)]):
    capsule(C, x0, y0, x1, y1, 3.2, 1.2, hair, Lk, L1)
ball(C, cx + 1, 69, 15, 7, hair, Lk, L1, cond=lambda x, y, dx, dy: dy < 0.3)
C.line(cx - 4, 66, cx + 10, 67, hair[4], L1)      # shine
# features: big hopeful eyes looking at the card
for ex in (cx - 4, cx + 9):
    eyes(C, ex, 86, hexc('#2e9a72'), L1, look=1, size=2)
    C.rect(ex - 1, 88, ex + 1, 88, skin[3], L1)
    C.line(ex - 3, 85, ex + 2, 85, hair[0], L1)
    C.line(ex - 2, 80, ex + 2, 79, hair[2], L1)
C.set(cx - 7, 85, hair[0], L1); C.set(cx + 12, 85, hair[0], L1)   # lashes
C.line(cx + 3, 89, cx + 4, 93, skin[1], L1)                     # nose
C.set(cx + 5, 93, skin[1], L1)
C.line(cx + 1, 97, cx + 6, 97, hexc('#a0503a'), L1)
C.set(cx, 96, hexc('#a0503a'), L1)                  # smile
C.set(cx + 6, 95, hexc('#a0503a'), L1)
for fx, fy in ((cx - 7, 92), (cx + 11, 92)):                     # blush and freckles
    C.set(fx, fy, hexc('#f08a7a'), L1); C.set(fx + 1, fy, hexc('#f08a7a'), L1)
for fx, fy in ((cx - 5, 91), (cx - 3, 92), (cx + 9, 91), (cx + 10, 92)):
    C.set(fx, fy, skin[1], L1)
# the card's light spilling on her face and on the scene
C.glow(101, 78, 26, hexc('#5ad0ff'), 0.55)
finish(C, (1,), rim_dir=(1, 0), rim_col=hexc('#9ae8ff'), rim_k=0.5)
# sparkles drifting out of the card
sparkles(C, 26, (80, 50, 127, 110), [hexc('#bff4ff'), hexc('#ffffff'), hexc('#ffd890')], seed=7, only_bg=True, cross=0.3)
vignette(C, 0.3)
save(C, sys.argv[2])
