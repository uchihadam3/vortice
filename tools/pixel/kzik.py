"""Soldado Kz'ik: a dark-chitin hive warrior lunging with a curved blade through the hive corridors."""
import sys, math, random
sys.path.insert(0, sys.argv[1])
from art import *
from sp_oss import *

C = Canvas()
rnd = random.Random(131)
C.vgrad(0, H - 1, ramp('#3a1404', '#6a2a08', '#a8480e', '#d0701a', '#8a3a0a'))
# organic hive corridor: ribbed arches receding to a glowing core
for k in range(6):
    r = 70 - k * 10
    col = mix(hexc('#2a0e04'), hexc('#ffb040'), k / 7)
    for a in range(180, 361):
        x = 64 + math.cos(math.radians(a)) * r * 0.9
        y = 96 + math.sin(math.radians(a)) * r
        C.rect(x - 1, y - 1, x + 1, y + 1, col)
    C.line(64 - r * 0.9, 96, 64 - r * 0.9, 179, col); C.line(64 + r * 0.9, 96, 64 + r * 0.9, 179, col)
C.glow(64, 70, 50, hexc('#ffd070'), 0.7)
C.ellipse(64, 70, 6, 8, hexc('#ffc060'))
# dripping resin
for k in range(12):
    x = rnd.randint(4, 124); y = rnd.randint(10, 60); ln = rnd.randint(4, 12)
    C.line(x, y, x, y + ln, hexc('#c86a14')); C.set(x, y + ln + 1, hexc('#ffb040'))

L1 = 1
ch = chitin(0.72)
steel = ramp('#140a06', '#2a1a10', '#4a3020', '#6a4a30', '#9a7a58')
cx = 56
Lk = (0.6, -0.6, 0.5)
# legs in a lunge
capsule(C, cx - 6, 146, cx - 26, 176, 5, 4, ch, Lk, L1)
capsule(C, cx + 10, 146, cx + 24, 172, 5, 4, ch, Lk, L1)
# armoured thorax leaning forward
plates(C, cx + 2, 108, 150, 14, 10, ch, L1, n=4, L=Lk)
shade_poly(C, [(cx - 16, 106), (cx + 20, 104), (cx + 22, 124), (cx - 14, 128)], steel, Lk, L1)
for k in range(4):
    C.set(cx - 10 + k * 9, 112, hexc('#c8a070'), L1)
# rear arms holding a round shield of resin
capsule(C, cx - 14, 114, cx - 28, 130, 4, 3.5, ch, Lk, L1)
ball(C, cx - 32, 132, 12, 13, ramp('#3a1404', '#6a2a08', '#a8500e', '#e08a20', '#ffc860'), Lk, 2)
C.ellipse(cx - 32, 132, 4, 4, hexc('#ffd070'), 2)
# front arms swinging the curved blade
capsule(C, cx + 16, 112, cx + 34, 98, 4, 3.5, ch, Lk, L1)
capsule(C, cx + 34, 98, cx + 44, 80, 3.5, 3, ch, Lk, L1)
capsule(C, cx + 14, 120, cx + 30, 108, 3.5, 3, ch, Lk, L1)
ball(C, cx + 44, 78, 3.5, 3.5, ch, Lk, L1)
# blade: a long crescent of bone-steel
for k in range(46):
    t = k / 45
    a = -2.1 + t * 1.9
    x = cx + 44 + math.cos(a) * 38 - 24; y = 78 + math.sin(a) * 38 + 22
    w = 5 * math.sin(t * math.pi) + 0.8
    for j in range(int(w) + 1):
        C.set(x - j * 0.6, y + j * 0.8, mix(hexc('#e8e0d0'), hexc('#8a8070'), j / max(1, w)), L1)
    C.set(x, y, hexc('#ffffff'), L1)
for k in range(10):
    t = k / 9
    C.glow(cx + 24 + t * 40, 60 + math.sin(t * math.pi) * -10, 4, hexc('#ffb060'), 0.15)
# head: dark, fierce, mandibles wide, crested helmet
bug_head(C, cx + 6, 92, 1.15, ch, L1, eye=(255, 140, 30), L=Lk, look=2)
C.poly([(cx - 4, 82), (cx + 6, 66), (cx + 16, 82)], steel[3], L1)
C.line(cx + 6, 66, cx + 6, 82, steel[4], L1)
# motion streaks
for k in range(12):
    y = rnd.randint(60, 170)
    C.line(0, y, rnd.randint(6, 20), y, hexc('#5a2a0e'))
rim(C, 1, -1, -1, hexc('#ffe0a0'), 0.7)
finish(C, (1, 2), rim_dir=(1, -1), rim_col=hexc('#ffd070'), rim_k=0.8, out_dark=(10, 2, 0), out_k=0.85)
sparkles(C, 24, (0, 0, 127, 178), [hexc('#ffc060'), hexc('#ff8a30')], seed=13, cross=0.2)
vignette(C, 0.4)
save(C, sys.argv[2])
