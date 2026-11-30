"""The five non-human peoples of Auren, painted as card portraits. Each painter takes the canvas, the head
centre (x, y), a scale s and a spec dict with the character's options, and returns useful anchor points
(hands, chest) so props can be added."""
import math
import numpy as np
from pt import *

def _P(x0, y0, s):
    return lambda x, y: (x0 + x * s, y0 + y * s)

# ================================================================ Vael: living crystal
def vael(cv, x, y, s=1.0, sp=None):
    sp = sp or {}
    P = _P(x, y, s)
    col = sp.get('col', '#5fd6f0')
    dark = sp.get('dark', '#0e4a6a')
    lightc = sp.get('light', '#e8ffff')
    glow = sp.get('glow', '#bff8ff')
    eye = sp.get('eye', '#ffffff')
    cv.glow(x, y + 40 * s, 260 * s, col, 0.25)
    # wings (Seraphel) or a halo behind
    if sp.get('wings'):
        for sgn in (-1, 1):
            for k in range(4):
                a = -0.5 - k * 0.32
                tip = P(sgn * (150 + k * 30) * math.cos(a + 1.2), -60 - k * 34 + 60)
                pts = [P(sgn * 60, 100), P(sgn * (110 + k * 26), -40 - k * 40), tip, P(sgn * (90 + k * 16), 70 - k * 10)]
                cv.form(cv.mask(pts), col, shadow=dark, light=lightc, round_=10, gloss=0.6, cast=0.3, rim=0.4)
                cv.glow(*tip, 30, glow, 0.3)
    if sp.get('halo'):
        hr = cv.mask(ell(x, y - 30 * s, 96 * s, 96 * s)) - cv.mask(ell(x, y - 30 * s, 86 * s, 86 * s))
        cv.glow(x, y - 30 * s, 110 * s, glow, 0.35)
        cv.add(np.clip(hr, 0, 1), C(glow), 0.9)
    # body: angular shoulders made of large facets
    body = [P(-30, 70), P(-90, 92), P(-150, 120), P(-176, 180), P(-182, 420), P(182, 420), P(176, 180), P(150, 120), P(90, 92), P(30, 70)]
    cv.form(cv.mask(body), col, shadow=dark, light=lightc, round_=60 * s, gloss=0.5, cast=0.0, rim=0.5)
    facets(cv, body, col, dark, lightc, n=14, seed=sp.get('seed', 1))
    # pauldrons
    for sgn in (-1, 1):
        pa = [P(sgn * 96, 92), P(sgn * 150, 84), P(sgn * 196, 128), P(sgn * 186, 186), P(sgn * 130, 170)]
        cv.form(cv.mask(pa), col, shadow=dark, light=lightc, round_=22 * s, gloss=0.7, cast=0.45, rim=0.5)
        facets(cv, pa, col, dark, lightc, n=4, seed=sp.get('seed', 1) + sgn)
    # glowing core in the chest
    cx, cy = P(0, 200)
    cv.glow(cx, cy, 70 * s, glow, 0.7)
    cv.form(cv.mask([P(0, 168), P(26, 200), P(0, 236), P(-26, 200)]), lightc, shadow=col, round_=12 * s, gloss=1.0, cast=0.2, rim=0.0)
    # neck and head: an elongated cut gem
    cv.form(cv.mask([P(-22, 40), P(22, 40), P(30, 96), P(-30, 96)]), col, shadow=dark, light=lightc, round_=16 * s, cast=0.0)
    hp = [P(0, -118), P(44, -90), P(60, -30), P(50, 20), P(22, 58), P(0, 66), P(-22, 58), P(-50, 20), P(-60, -30), P(-44, -90)]
    if sp.get('crown'):
        for k in range(5):
            a = -0.9 + k * 0.45
            cv.form(cv.mask([P(math.sin(a) * 40 - 8, -96 + abs(a) * 20), P(math.sin(a) * 48, -150 + abs(a) * 30), P(math.sin(a) * 40 + 8, -96 + abs(a) * 20)]), sp['crown'], round_=6, gloss=0.6, cast=0.3)
    cv.form(cv.mask(hp), col, shadow=dark, light=lightc, round_=40 * s, gloss=0.7, cast=0.5, cast_off=(5, 9), rim=0.6)
    facets(cv, hp, col, dark, lightc, n=8, seed=sp.get('seed', 1) + 7, k=0.35)
    # the face: two glowing eyes and a faint mouth line
    for sgn in (-1, 1):
        ex, ey = P(sgn * 22, -14)
        cv.glow(ex, ey, 22 * s, glow, 0.8)
        eyem = cv.mask([P(sgn * 8, -12), P(sgn * 22, -22), P(sgn * 38, -16), P(sgn * 24, -8)])
        cv.fill(eyem, C(eye))
    cv.fill(cv.line([P(-10, 30), P(0, 32), P(10, 30)], 1.6 * s), C(dark), 0.6)
    if sp.get('veil'):
        cv.fill(cv.mask([P(-70, -130), P(70, -130), P(100, 200), P(-100, 200)]) * 0.5, C(sp['veil']), 0.45)
        cv.sparkles(30, (x - 90 * s, y - 130 * s, x + 90 * s, y + 160 * s), ['#ffffff', '#d0c0ff'], r=(0.4, 1.2), k=0.9)
    return {'hand_l': P(-140, 300), 'hand_r': P(140, 300), 'chest': P(0, 200), 'top': P(0, -130)}

def facets(cv, pts, col, dark, light, n=8, seed=1, k=0.28):
    """Crystal facets: random cuts across the shape, each plane lit a little differently."""
    rng = np.random.default_rng(seed)
    m = cv.mask(pts)
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    for i in range(n):
        x0, y0 = rng.uniform(min(xs), max(xs)), rng.uniform(min(ys), max(ys))
        a = rng.uniform(0, math.pi)
        L = 600
        half = [(x0 - math.cos(a) * L, y0 - math.sin(a) * L), (x0 + math.cos(a) * L, y0 + math.sin(a) * L),
                (x0 + math.cos(a) * L - math.sin(a) * L, y0 + math.sin(a) * L + math.cos(a) * L), (x0 - math.cos(a) * L - math.sin(a) * L, y0 - math.sin(a) * L + math.cos(a) * L)]
        h = cv.mask(half) * m
        if rng.uniform() < 0.5:
            cv.add(h, C(light), k * 0.35)
        else:
            cv.multiply(h, C(dark) * 1.6, k)
        edge = cv.line([(x0 - math.cos(a) * L, y0 - math.sin(a) * L), (x0 + math.cos(a) * L, y0 + math.sin(a) * L)], 0.9) * m
        cv.add(edge, C(light), 0.35)

# ================================================================ Ossari: amber insect folk
def ossari(cv, x, y, s=1.0, sp=None):
    sp = sp or {}
    P = _P(x, y, s)
    col = sp.get('col', '#e08a2c')
    dark = sp.get('dark', '#5a2a08')
    lightc = sp.get('light', '#ffd080')
    eye = sp.get('eye', '#40d0a0')
    # extra arms behind (generals and workers)
    if sp.get('arms4'):
        for sgn in (-1, 1):
            arm = cv.line(spline([P(sgn * 120, 170), P(sgn * 200, 120), P(sgn * 230, 40)], closed=False, n=8), 30 * s, 20 * s)
            cv.form(arm, col, shadow=dark, light=lightc, round_=14 * s, gloss=0.5, cast=0.4)
            cv.form(cv.mask(ell(*P(sgn * 232, 30), 20 * s, 26 * s)), dark, light=col, round_=12 * s, gloss=0.4, cast=0.3)
    # thorax: segmented plates
    # arms: segmented chitin, hanging at the sides
    for sgn in (-1, 1):
        up = spline([P(sgn * 150, 120), P(sgn * 200, 150), P(sgn * 214, 260), P(sgn * 196, 300), P(sgn * 150, 280), P(sgn * 140, 170)], closed=True, n=8)
        cv.form(cv.mask(up), col, shadow=dark, light=lightc, round_=30 * s, gloss=0.6, cast=0.0, rim=0.5)
        lo = spline([P(sgn * 156, 290), P(sgn * 204, 296), P(sgn * 214, 430), P(sgn * 160, 430)], closed=True, n=8)
        cv.form(cv.mask(lo), col, shadow=dark, light=lightc, round_=26 * s, gloss=0.6, cast=0.4, cast_off=(0, -6), rim=0.5)
        cv.form(cv.mask(ell(*P(sgn * 182, 292), 26 * s, 16 * s)), dark, light=col, round_=10 * s, gloss=0.4, cast=0.3)
    body = spline([P(-40, 70), P(-110, 92), P(-160, 130), P(-158, 230), P(-128, 330), P(-118, 430), P(118, 430), P(128, 330), P(158, 230), P(160, 130), P(110, 92), P(40, 70)], closed=True, n=10)
    cv.form(cv.mask(body), col, shadow=dark, light=lightc, round_=70 * s, gloss=0.6, cast=0.5, cast_off=(0, 2), rim=0.5)
    for k in range(4):
        yy = 200 + k * 52
        seg = cv.line(spline([P(-150, yy - 10), P(0, yy + 14), P(150, yy - 10)], closed=False, n=10), 3.2 * s)
        if k == 0:
            cv.form(cv.mask(spline([P(-70, 110), P(70, 110), P(60, 180), P(0, 196), P(-60, 180)], closed=True, n=8)) * cv.mask(body), lightc, shadow=col, round_=20 * s, gloss=0.8, cast=0.3)
        cv.fill(seg * cv.mask(body), C(dark), 0.8)
        cv.add(cv.line(spline([P(-140, yy - 6), P(0, yy + 18), P(140, yy - 6)], closed=False, n=10), 1.6 * s) * cv.mask(body), C(lightc), 0.35)
    for sgn in (-1, 1):
        pa = spline([P(sgn * 90, 96), P(sgn * 160, 92), P(sgn * 206, 140), P(sgn * 196, 200), P(sgn * 140, 180)], closed=True, n=8)
        cv.form(cv.mask(pa), col, shadow=dark, light=lightc, round_=24 * s, gloss=0.7, cast=0.45, rim=0.5)
    if sp.get('armor'):
        cv.form(cv.mask(spline([P(-120, 110), P(120, 110), P(110, 260), P(0, 300), P(-110, 260)], closed=True, n=8)), sp['armor'], round_=40 * s, gloss=0.8, cast=0.5)
    # head: rounded, wide at the eyes, narrowing to the mandibles
    cv.form(cv.mask([P(-26, 30), P(26, 30), P(34, 100), P(-34, 100)]), dark, light=col, round_=14 * s, cast=0.0)
    for sgn in (-1, 1):
        ant = spline([P(sgn * 20, -84), P(sgn * 46, -150), P(sgn * 90, -190), P(sgn * 120, -186)], closed=False, n=10)
        cv.form(cv.line(ant, 5 * s, 3 * s), dark, light=col, round_=3, cast=0.3, line_w=0.8)
        cv.form(cv.mask(ell(*P(sgn * 122, -186), 8 * s, 8 * s)), lightc, round_=6, cast=0.2, gloss=0.6)
    hp = spline([P(0, -96), P(58, -78), P(80, -20), P(62, 30), P(30, 62), P(0, 70), P(-30, 62), P(-62, 30), P(-80, -20), P(-58, -78)], closed=True, n=10)
    cv.form(cv.mask(hp), col, shadow=dark, light=lightc, round_=46 * s, gloss=0.7, cast=0.5, cast_off=(5, 9), rim=0.6)
    cv.fill(cv.line(spline([P(0, -92), P(0, -40)], closed=False, n=4), 3 * s), C(dark), 0.6)
    # mandibles
    for sgn in (-1, 1):
        mand = spline([P(sgn * 10, 50), P(sgn * 36, 56), P(sgn * 40, 84), P(sgn * 18, 104), P(sgn * 22, 80)], closed=True, n=8)
        cv.form(cv.mask(mand), dark, light=col, round_=8 * s, gloss=0.5, cast=0.3)
    # compound eyes: big glossy domes with a hex pattern
    for sgn in (-1, 1):
        ex, ey = P(sgn * 44, -18)
        em = cv.mask(ell(ex, ey, 34 * s, 40 * s, rot=sgn * 0.35))
        cv.form(em, eye, shadow=C(eye) * 0.25, light=np.minimum(1, C(eye) * 1.4 + 0.2), round_=30 * s, gloss=1.2, cast=0.4, rim=0.2)
        for i in range(-4, 5):
            for j in range(-4, 5):
                hx, hy = ex + (i + (j % 2) * 0.5) * 7.5 * s, ey + j * 6.5 * s
                cv.multiply(cv.mask(ell(hx, hy, 2.6 * s, 2.6 * s)) * em, C(eye) * 0.6, 0.35)
        cv.fill(cv.mask(ell(ex - sgn * 10 * s, ey - 16 * s, 10 * s, 6 * s, rot=-0.4)) * em, C('#ffffff'), 0.85)
    if sp.get('goggles'):
        cv.fill(cv.line([P(-90, -50), P(90, -50)], 8 * s), C('#3a2410'))
        for sgn in (-1, 1):
            cv.form(cv.mask(ell(*P(sgn * 40, -56), 26 * s, 20 * s)), '#c0a060', round_=8, gloss=0.6, cast=0.4)
            cv.form(cv.mask(ell(*P(sgn * 40, -56), 18 * s, 13 * s)), '#80e0ff', round_=10, gloss=1.0, cast=0.0, rim=0.0)
    if sp.get('crown'):
        crown = [P(-56, -88), P(-62, -150), P(-30, -116), P(0, -168), P(30, -116), P(62, -150), P(56, -88)]
        cv.form(cv.mask(crown), '#ffd040', shadow='#8a5a10', light='#fff8c0', round_=12, gloss=0.8, cast=0.5)
        cv.form(cv.mask(ell(*P(0, -112), 10 * s, 10 * s)), '#ff4a6a', round_=8, gloss=1.0, cast=0.2)
    return {'hand_l': P(-150, 300), 'hand_r': P(150, 300), 'chest': P(0, 200), 'top': P(0, -110)}

# ================================================================ Murk: frog folk of the swamp
def murk(cv, x, y, s=1.0, sp=None):
    sp = sp or {}
    P = _P(x, y, s)
    col = sp.get('col', '#5ab85a')
    dark = sp.get('dark', '#1e5a28')
    lightc = sp.get('light', '#b8f08a')
    belly = sp.get('belly', '#e8f0b0')
    fat = sp.get('fat', 1.0)
    # body: round and soft
    body = spline([P(-60, 60), P(-150 * fat, 110), P(-196 * fat, 220), P(-200 * fat, 420), P(200 * fat, 420), P(196 * fat, 220), P(150 * fat, 110), P(60, 60)], closed=True, n=10)
    cv.form(cv.mask(body), col, shadow=dark, light=lightc, round_=90 * s, cast=0.0, rim=0.5, gloss=0.25)
    cv.form(cv.mask(ell(*P(0, 260), 120 * s * fat, 150 * s)), belly, shadow=C(belly) * 0.6, round_=70 * s, cast=0.2, line=False, rim=0.2)
    # clothes
    if sp.get('vest'):
        for sgn in (-1, 1):
            v = spline([P(sgn * 40, 70), P(sgn * 150 * fat, 120), P(sgn * 190 * fat, 260), P(sgn * 180 * fat, 420), P(sgn * 90, 420), P(sgn * 60, 200)], closed=True, n=8)
            cv.form(cv.mask(v), sp['vest'], round_=40 * s, cast=0.4, cast_off=(-sgn * 3, 4))
    if sp.get('robe'):
        rb = spline([P(-80, 60), P(-210, 160), P(-220, 420), P(220, 420), P(210, 160), P(80, 60)], closed=True, n=10)
        cv.form(cv.mask(rb), sp['robe'], round_=70 * s, cast=0.3)
    if sp.get('scarf'):
        sc = spline([P(-90, 70), P(0, 96), P(90, 70), P(96, 104), P(0, 132), P(-96, 104)], closed=True, n=8)
        cv.form(cv.mask(sc), sp['scarf'], round_=16 * s, cast=0.5)
    # head: wide, flat, eyes on top
    hp = spline([P(-140, 10), P(-120, -60), P(-60, -86), P(0, -90), P(60, -86), P(120, -60), P(140, 10), P(110, 60), P(0, 84), P(-110, 60)], closed=True, n=10)
    cv.form(cv.mask(hp), col, shadow=dark, light=lightc, round_=60 * s, gloss=0.35, cast=0.5, cast_off=(5, 10), rim=0.6)
    # throat
    cv.form(cv.mask(spline([P(-90, 30), P(0, 50), P(90, 30), P(70, 70), P(0, 84), P(-70, 70)], closed=True, n=8)), belly, shadow=C(belly) * 0.7, round_=16, cast=0.0, line=False, rim=0.0)
    # spots
    rng = np.random.default_rng(sp.get('seed', 3))
    hm = cv.mask(hp)
    for i in range(14):
        sx, sy = P(rng.uniform(-120, 120), rng.uniform(-70, 20))
        r = rng.uniform(5, 13) * s
        cv.multiply(cv.mask(ell(sx, sy, r, r * 0.8)) * hm, C(dark) * 1.4, 0.55)
    # eyes on top: big glossy domes with horizontal pupils
    for sgn in (-1, 1):
        ex, ey = P(sgn * 66, -92)
        cv.form(cv.mask(ell(ex, ey + 6 * s, 46 * s, 42 * s)), col, shadow=dark, light=lightc, round_=30 * s, cast=0.4, rim=0.5)
        em = cv.mask(ell(ex, ey, 36 * s, 34 * s))
        cv.form(em, sp.get('eye', '#ffd040'), shadow='#a06010', light='#fff4a0', round_=26 * s, gloss=1.2, cast=0.0, rim=0.0)
        lid = sp.get('lid', 0.25)
        cv.fill(cv.mask(ell(ex, ey - 44 * s + lid * 40 * s, 44 * s, 30 * s)) * em, C(col) * 0.9)
        cv.fill(cv.mask(ell(ex + sgn * 4 * s, ey + 6 * s, 20 * s, 8 * s)) * em, C('#140a04'))
        cv.fill(cv.mask(ell(ex - 10 * s, ey - 6 * s, 7 * s, 5 * s)) * em, C('#ffffff'), 0.9)
    # mouth: a long smile
    sm = sp.get('smile', 0.6)
    cv.fill(cv.line(spline([P(-104, 24 - sm * 14), P(-50, 40), P(0, 44), P(50, 40), P(104, 24 - sm * 14)], closed=False, n=10), 4.0 * s, 4.0 * s), C(dark) * 0.6)
    for sgn in (-1, 1):
        cv.fill(cv.mask(ell(*P(sgn * 22, -20), 4 * s, 3 * s)), C(dark) * 0.7, 0.8)
    if sp.get('tophat'):
        cv.form(cv.mask(ell(*P(0, -150), 120 * s, 22 * s)), sp['tophat'], round_=12, cast=0.5, gloss=0.3)
        cv.form(cv.mask([P(-70, -152), P(-64, -290), P(64, -290), P(70, -152)]), sp['tophat'], round_=40 * s, gloss=0.3, cast=0.3)
        cv.form(cv.mask([P(-70, -176), P(70, -176), P(70, -200), P(-70, -200)]), sp.get('band', '#a0202a'), round_=6, cast=0.0)
    if sp.get('hood'):
        hd = spline([P(-170, 60), P(-160, -110), P(-90, -200), P(0, -220), P(90, -200), P(160, -110), P(170, 60), P(130, 10), P(120, -90), P(0, -150), P(-120, -90), P(-130, 10)], closed=True, n=10)
        cv.form(cv.mask(hd), sp['hood'], round_=50 * s, cast=0.6, cast_off=(4, 10))
    if sp.get('crown'):
        crown = [P(-60, -110), P(-70, -170), P(-36, -140), P(0, -190), P(36, -140), P(70, -170), P(60, -110)]
        cv.form(cv.mask(crown), sp['crown'], round_=12, gloss=0.8, cast=0.5)
    if sp.get('monocle'):
        mx, my = P(66, -92)
        ring = cv.mask(ell(mx, my, 40 * s, 38 * s)) - cv.mask(ell(mx, my, 34 * s, 32 * s))
        cv.form(np.clip(ring, 0, 1), '#e8c050', round_=3, gloss=0.6, cast=0.3, line_w=0.8)
        cv.fill(cv.line(spline([P(100, -80), P(120, 0), P(110, 80)], closed=False, n=8), 1.4), C('#e8c050'), 0.9)
    return {'hand_l': P(-160, 300), 'hand_r': P(160, 300), 'chest': P(0, 220), 'top': P(0, -150)}

# ================================================================ Pyrr: living volcanic rock
def pyrr(cv, x, y, s=1.0, sp=None):
    sp = sp or {}
    P = _P(x, y, s)
    col = sp.get('col', '#2e2226')
    dark = sp.get('dark', '#0c0808')
    lightc = sp.get('light', '#5a4448')
    lava = sp.get('lava', '#ff6a20')
    hot = sp.get('hot', '#ffd060')
    cv.glow(x, y + 120 * s, 260 * s, lava, 0.35)
    if sp.get('cape'):
        cp = spline([P(-150, 90), P(-230, 300), P(-240, 440), P(240, 440), P(230, 300), P(150, 90)], closed=True, n=10)
        cv.form(cv.mask(cp), sp['cape'], round_=60 * s, cast=0.0, rim=0.6)
    for sgn in (-1, 1):
        arm = [P(sgn * 150, 140), P(sgn * 214, 170), P(sgn * 232, 300), P(sgn * 220, 440), P(sgn * 150, 440), P(sgn * 140, 260)]
        am = cv.mask(arm)
        cv.form(am, col, shadow=dark, light=lightc, round_=36 * s, cast=0.0, rim=0.8, tex=cv.noise(14, 4, seed=sp.get('seed', 5) + 3), tex_k=0.6)
        cracks(cv, am, lava, hot, n=5, seed=sp.get('seed', 5) + sgn * 3)
    body = [P(-40, 66), P(-120, 84), P(-170, 130), P(-166, 240), P(-140, 330), P(-130, 440), P(130, 440), P(140, 330), P(166, 240), P(170, 130), P(120, 84), P(40, 66)]
    bm = cv.mask(body)
    tex = cv.noise(14, 4, seed=sp.get('seed', 5))
    cv.form(bm, col, shadow=dark, light=lightc, round_=60 * s, cast=0.5, cast_off=(0, 2), rim=0.8, tex=tex, tex_k=0.6)
    # chest plates: two big slabs split by a glowing seam
    for sgn in (-1, 1):
        sl = [P(sgn * 8, 110), P(sgn * 120, 110), P(sgn * 130, 200), P(sgn * 90, 260), P(sgn * 8, 250)]
        cv.form(cv.mask(sl), col, shadow=dark, light=lightc, round_=30 * s, cast=0.4, rim=0.8, tex=tex, tex_k=0.6)
    cv.glow(*P(0, 180), 50 * s, lava, 0.5)
    cv.fill(cv.line([P(0, 110), P(0, 250)], 5 * s, 2 * s), C(hot))
    cracks(cv, bm, lava, hot, n=10, seed=sp.get('seed', 5))
    for sgn in (-1, 1):
        pa = spline([P(sgn * 100, 84), P(sgn * 176, 70), P(sgn * 236, 130), P(sgn * 230, 206), P(sgn * 150, 196)], closed=True, n=6)
        pm = cv.mask(pa)
        cv.form(pm, col, shadow=dark, light=lightc, round_=26 * s, cast=0.5, rim=0.8, tex=tex, tex_k=0.6)
        cracks(cv, pm, lava, hot, n=4, seed=sp.get('seed', 5) + sgn)
    cv.form(cv.mask([P(-30, 30), P(30, 30), P(40, 90), P(-40, 90)]), col, shadow=dark, light=lightc, round_=14 * s, cast=0.0, tex=tex, tex_k=0.5)
    hp = [P(-10, -100), P(46, -92), P(70, -40), P(66, 20), P(40, 60), P(0, 70), P(-40, 60), P(-66, 20), P(-70, -40), P(-50, -88)]
    if sp.get('flame'):
        fl = spline([P(-60, -60), P(-80, -140), P(-40, -120), P(-30, -200), P(0, -150), P(30, -230), P(40, -130), P(80, -170), P(70, -60)], closed=True, n=8)
        cv.glow(*P(0, -130), 120 * s, sp['flame'], 0.6)
        cv.form(cv.mask(fl), sp['flame'], shadow=C(sp['flame']) * 0.6, light='#ffffe0', round_=20 * s, cast=0.0, rim=0.0, line=False)
        cv.add(cv.mask(spline([P(-30, -70), P(-20, -140), P(0, -110), P(20, -170), P(30, -70)], closed=True, n=8)), C('#ffffd0'), 0.6)
    hm = cv.mask(hp)
    cv.form(hm, col, shadow=dark, light=lightc, round_=40 * s, cast=0.5, cast_off=(5, 9), rim=0.9, tex=tex, tex_k=0.6)
    cracks(cv, hm, lava, hot, n=6, seed=sp.get('seed', 5) + 9)
    # ember eyes under a heavy brow
    for sgn in (-1, 1):
        ex, ey = P(sgn * 26, -14)
        cv.glow(ex, ey, 24 * s, hot, 0.8)
        cv.fill(cv.mask([P(sgn * 8, -10), P(sgn * 26, -22), P(sgn * 44, -14), P(sgn * 26, -4)]), C(sp.get('eye', '#fff0a0')))
        cv.fill(cv.line([P(sgn * 4, -30 + sp.get('anger', 1) * 6), P(sgn * 50, -34)], 7 * s), C(dark), 0.9)
    cv.fill(cv.line(spline([P(-22, 34), P(0, 38 - sp.get('grin', 0) * 8), P(22, 34)], closed=False, n=6), 3 * s), C(lava), 0.9)
    return {'hand_l': P(-160, 320), 'hand_r': P(160, 320), 'chest': P(0, 200), 'top': P(0, -110)}

def cracks(cv, m, lava, hot, n=10, seed=1):
    rng = np.random.default_rng(seed)
    ys, xs = np.nonzero(m > 0.5)
    if len(xs) == 0:
        return
    for i in range(n):
        j = rng.integers(len(xs))
        x, y = xs[j] / SS, ys[j] / SS
        pts = [(x, y)]
        a = rng.uniform(0, 2 * math.pi)
        for k in range(rng.integers(3, 7)):
            a += rng.uniform(-0.8, 0.8)
            L = rng.uniform(8, 22)
            x, y = x + math.cos(a) * L, y + math.sin(a) * L
            pts.append((x, y))
        line = cv.line(pts, 3.2, 0.8) * m
        cv.glow(pts[0][0], pts[0][1], 26, lava, 0.12)
        cv.fill(line, C(lava))
        cv.fill(cv.line(pts, 1.2, 0.4) * m, C(hot))

# ================================================================ Nhul: jellyfish beings of the void
def nhul(cv, x, y, s=1.0, sp=None):
    sp = sp or {}
    P = _P(x, y, s)
    col = sp.get('col', '#b685ff')
    dark = sp.get('dark', '#2e175e')
    lightc = sp.get('light', '#f0e0ff')
    glow = sp.get('glow', '#e0b0ff')
    cv.glow(x, y, 240 * s, col, 0.3)
    # trailing tentacles
    rng = np.random.default_rng(sp.get('seed', 9))
    nt = sp.get('tentacles', 9)
    for i in range(nt):
        t = i / (nt - 1) - 0.5
        x0 = t * 180
        pts = [P(x0, 50)]
        cx, cy = x0, 50
        for k in range(8):
            cx += rng.uniform(-24, 24) + t * 18
            cy += rng.uniform(36, 52)
            pts.append(P(cx, cy))
        tm = cv.line(spline(pts, closed=False, n=6), 14 * s, 2 * s)
        cv.glow(*pts[-1], 18 * s, glow, 0.4)
        cv.form(tm, col, shadow=dark, light=lightc, round_=6 * s, cast=0.0, rim=0.5, line=False)
        for k in range(1, 8, 2):
            cv.glow(*pts[k], 10 * s, glow, 0.5)
    # frilled skirt under the bell
    fr = spline([P(-140, 20), P(-110, 70), P(-60, 56), P(-20, 84), P(20, 56), P(60, 84), P(110, 60), P(140, 20)], closed=True, n=8)
    cv.form(cv.mask(fr), col, shadow=dark, light=lightc, round_=20 * s, cast=0.3, rim=0.5)
    # the bell: translucent dome with an inner glow
    bell = spline([P(-150, 30), P(-140, -70), P(-80, -150), P(0, -170), P(80, -150), P(140, -70), P(150, 30), P(80, 44), P(0, 50), P(-80, 44)], closed=True, n=10)
    bm = cv.mask(bell)
    cv.form(bm, col, shadow=dark, light=lightc, round_=70 * s, gloss=0.9, cast=0.4, rim=0.7)
    cv.glow(x, y - 40 * s, 120 * s, glow, 0.35, m=bm)
    for i in range(12):
        sx, sy = P(rng.uniform(-120, 120), rng.uniform(-130, 20))
        r = rng.uniform(3, 7) * s
        cv.glow(sx, sy, r * 3, glow, 0.6)
        cv.fill(cv.mask(ell(sx, sy, r, r)) * bm, C('#ffffff'), 0.7)
    if sp.get('hood'):
        hd = spline([P(-170, 60), P(-170, -90), P(-90, -200), P(0, -220), P(90, -200), P(170, -90), P(170, 60), P(120, 0), P(110, -100), P(0, -150), P(-110, -100), P(-120, 0)], closed=True, n=10)
        cv.form(cv.mask(hd), sp['hood'], round_=50 * s, cast=0.6, cast_off=(4, 10), rim=0.5)
    if sp.get('tophat'):
        cv.form(cv.mask(ell(*P(0, -160), 110 * s, 20 * s)), sp['tophat'], round_=12, cast=0.5)
        cv.form(cv.mask([P(-62, -162), P(-56, -290), P(56, -290), P(62, -162)]), sp['tophat'], round_=40 * s, cast=0.3)
        cv.sparkles(14, (x - 50 * s, y - 280 * s, x + 50 * s, y - 170 * s), ['#ffffff', '#ffe0a0'], r=(0.6, 1.6), k=1.0)
    if sp.get('crown'):
        for k in range(7):
            a = -1.1 + k * 0.37
            tip = P(math.sin(a) * 130, -150 - math.cos(a) * 80)
            cv.form(cv.mask([P(math.sin(a) * 100 - 10, -150 + abs(a) * 40), tip, P(math.sin(a) * 100 + 10, -150 + abs(a) * 40)]), sp['crown'], round_=6, gloss=0.7, cast=0.3)
            cv.glow(*tip, 16 * s, sp['crown'], 0.5)
    # eyes: two soft glowing ovals (closed for monks)
    for sgn in (-1, 1):
        ex, ey = P(sgn * 44, -40)
        if sp.get('closed'):
            cv.fill(cv.line(spline([P(sgn * 24, -40), P(sgn * 44, -32), P(sgn * 64, -40)], closed=False, n=6), 3 * s), C(lightc))
        else:
            cv.glow(ex, ey, 30 * s, glow, 0.8)
            cv.fill(cv.mask(ell(ex, ey, 14 * s, 18 * s)), C('#ffffff'))
            cv.fill(cv.mask(ell(ex, ey + 2 * s, 7 * s, 10 * s)), C(sp.get('eye', '#4a1a8a')))
            cv.fill(cv.mask(ell(ex - 4 * s, ey - 6 * s, 3.5 * s, 3.5 * s)), C('#ffffff'))
    return {'hand_l': P(-120, 220), 'hand_r': P(120, 220), 'chest': P(0, 60), 'top': P(0, -170)}
