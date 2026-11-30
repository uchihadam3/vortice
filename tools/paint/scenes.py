"""Painted backgrounds for the card illustrations, one function per place on Auren."""
import math
import numpy as np
from pt import *

def moons(cv, big=(380, 120, 48), small=(120, 70, 16)):
    bx, by, br = big
    cv.glow(bx, by, br * 2.6, '#c8b0ff', 0.35)
    m = cv.mask(ell(bx, by, br, br))
    old = cv.key.copy()
    cv.key = np.array([-0.7, -0.4, 0.6]); cv.key /= np.linalg.norm(cv.key)
    cv.form(m, '#d8ccf0', shadow='#7a6aa8', light='#f6f0ff', round_=br, cast=0.0, line=False, rim=0.0, bands=(0.25, 0.6))
    tex = cv.noise(18, 4, seed=3)
    cv.multiply(m * np.clip((tex - 0.5) * 3, 0, 1), C('#8a7ab0'), 0.5)
    sx, sy, sr = small
    cv.glow(sx, sy, sr * 3, '#80ffe0', 0.3)
    cv.form(cv.mask(ell(sx, sy, sr, sr)), '#8ae8d8', shadow='#2a7a8a', light='#e0fff8', round_=sr, cast=0.0, line=False, rim=0.0)
    cv.key = old

def clouds(cv, y0, y1, col, k=0.5, seed=1, scale=60):
    n = cv.noise(scale, 5, seed=seed)
    band = sstep(y0, (y0 + y1) / 2, cv.yy) * (1 - sstep((y0 + y1) / 2, y1, cv.yy))
    cv.fill(np.clip((n - 0.48) * 3.2, 0, 1) * band, C(col), k)

def harbour(cv, horizon=430, sun_x=300):
    """Porto Âmbar at sunset: violet sky melting into amber, two moons, ships, the city and a glittering sea."""
    cv.vgrad(['#1a1238', '#3a1e58', '#7a3a6a', '#d8644a', '#ffa84a', '#ffd88a'], 0, horizon)
    cv.glow(sun_x, horizon, 260, '#ffb050', 0.6)
    cv.glow(sun_x, horizon, 90, '#fff0b0', 0.8)
    cv.sparkles(70, (0, 0, 512, 230), ['#ffffff', '#e0d8ff'], r=(0.4, 1.2), k=0.7, cross=0.1)
    moons(cv)
    clouds(cv, 200, 330, '#ffb070', 0.35, seed=4, scale=70)
    clouds(cv, 260, 400, '#8a3a6a', 0.45, seed=9, scale=50)
    # distant city on the far shore: domes and towers with warm windows
    city = cv.noise(40, 2, seed=5)
    sil = []
    x = 0
    rng = cv.rng
    pts = [(0, horizon)]
    while x < 512:
        w = rng.uniform(14, 34)
        h = rng.uniform(16, 60)
        if rng.uniform() < 0.25:
            pts += [(x, horizon - h * 0.5), (x + w / 2, horizon - h * 1.4), (x + w, horizon - h * 0.5)]
        else:
            pts += [(x, horizon - h), (x + w, horizon - h)]
        x += w
    pts += [(512, horizon)]
    cm = cv.mask(pts)
    cv.fill(cm, C('#3a1e3a'))
    cv.vgrad(['#4a2440', '#2a1428'], horizon - 80, horizon, m=cm)
    win = (cv.noise(2.2, 1, seed=8) > 0.86) * cm * (cv.yy < horizon - 6) * (cv.yy > horizon - 50)
    cv.fill(win.astype(np.float32), C('#ffc870'), 0.8)
    # sea with the sunset reflected in long horizontal glints
    sea = (cv.yy > horizon).astype(np.float32)
    cv.vgrad(['#c86a4a', '#5a2a5a', '#1a1030'], horizon, 716, m=sea)
    for i in range(90):
        y = horizon + rng.uniform(2, 280) ** 1.0
        w = rng.uniform(10, 60) * (1 + (y - horizon) / 120)
        x = sun_x + rng.normal(0, 30 + (y - horizon) * 0.5)
        cv.fill(cv.line([(x - w / 2, y), (x + w / 2, y)], rng.uniform(1, 2.2)), C('#ffd890'), rng.uniform(0.3, 0.8))
    # ships with masts on the horizon
    for (sx, sc) in ((70, 1.0), (440, 0.7)):
        hull = [(sx - 40 * sc, horizon - 6 * sc), (sx + 40 * sc, horizon - 6 * sc), (sx + 30 * sc, horizon + 4 * sc), (sx - 32 * sc, horizon + 4 * sc)]
        cv.fill(cv.mask(hull), C('#24122a'))
        cv.fill(cv.line([(sx, horizon - 6 * sc), (sx, horizon - 90 * sc)], 2.2 * sc), C('#24122a'))
        cv.fill(cv.mask([(sx + 2 * sc, horizon - 86 * sc), (sx + 36 * sc, horizon - 20 * sc), (sx + 2 * sc, horizon - 20 * sc)]), C('#3a1e34'))
        cv.fill(cv.mask([(sx - 2 * sc, horizon - 76 * sc), (sx - 28 * sc, horizon - 24 * sc), (sx - 2 * sc, horizon - 24 * sc)]), C('#2e1830'))
        cv.glow(sx + 30 * sc, horizon - 8 * sc, 8, '#ffc060', 0.9)

# ---------------------------------------------------------------- shared pieces
def ground_glow(cv, y, col, k=0.5):
    cv.add(sstep(y - 80, y + 40, cv.yy) * k, C(col) * 0.4)

def silhouettes(cv, base_y, col, n=8, hmin=40, hmax=160, wmin=20, wmax=60, kind='rect', seed=1):
    rng = np.random.default_rng(seed)
    x = -20
    while x < 530:
        w = rng.uniform(wmin, wmax)
        h = rng.uniform(hmin, hmax)
        if kind == 'spire':
            pts = [(x, base_y), (x + w * 0.35, base_y - h * 0.8), (x + w * 0.5, base_y - h), (x + w * 0.65, base_y - h * 0.8), (x + w, base_y)]
        elif kind == 'crystal':
            tilt = rng.uniform(-0.3, 0.3) * h
            pts = [(x, base_y), (x + w * 0.2 + tilt * 0.6, base_y - h * 0.85), (x + w * 0.5 + tilt, base_y - h), (x + w * 0.8 + tilt * 0.6, base_y - h * 0.8), (x + w, base_y)]
        elif kind == 'rock':
            pts = spline([(x, base_y), (x + w * 0.1, base_y - h * 0.6), (x + w * 0.4, base_y - h), (x + w * 0.8, base_y - h * 0.7), (x + w, base_y)], closed=True, n=6)
        else:
            pts = [(x, base_y), (x, base_y - h), (x + w, base_y - h), (x + w, base_y)]
        cv.fill(cv.mask(pts), C(col) if isinstance(col, str) else col)
        x += w * rng.uniform(0.7, 1.1)

def fog(cv, y0, y1, col, k=0.5, seed=2, scale=80):
    n = cv.noise(scale, 4, seed=seed)
    band = sstep(y0, y0 + (y1 - y0) * 0.4, cv.yy) * (1 - sstep(y1 - (y1 - y0) * 0.3, y1, cv.yy))
    cv.fill(np.clip(n * 1.4 - 0.2, 0, 1) * band, C(col), k)

def lanterns(cv, pts, col='#ffc060', r=7):
    for (x, y) in pts:
        cv.glow(x, y, r * 7, col, 0.45)
        cv.form(cv.mask(ell(x, y, r, r * 1.3)), col, shadow='#c86020', light='#fff6d0', round_=r, cast=0.0, rim=0.0, line=False)

# ---------------------------------------------------------------- places
def market(cv, night=False):
    """Porto Âmbar's market street at dusk: striped awnings, hanging lanterns, warm windows."""
    cv.vgrad(['#2a1840', '#5a2a50', '#c8604a', '#f0a050'] if not night else ['#0a0818', '#1a1030', '#3a1e40', '#5a2a3a'], 0, 460)
    cv.sparkles(40, (0, 0, 512, 180), ['#ffffff'], r=(0.4, 1.0), k=0.6, cross=0.05)
    silhouettes(cv, 470, '#3a1e34', hmin=120, hmax=260, wmin=60, wmax=110, seed=3)
    rng = np.random.default_rng(4)
    for i in range(40):
        x, y = rng.uniform(0, 512), rng.uniform(260, 450)
        cv.fill(cv.mask([(x, y), (x + 7, y), (x + 7, y + 10), (x, y + 10)]), C('#ffc870'), rng.uniform(0.4, 0.9))
    for k, (x0, col) in enumerate(((-20, '#c83a3a'), (330, '#2a8a8a'))):
        for i in range(6):
            stripe = [(x0 + i * 34, 380), (x0 + i * 34 + 34, 380), (x0 + i * 34 + 40, 430), (x0 + i * 34 + 6, 430)]
            cv.form(cv.mask(stripe), col if i % 2 == 0 else '#f0e6d0', round_=10, cast=0.3, line_w=1.0)
    cv.fill((cv.yy > 470).astype(np.float32), C('#2a1a24'))
    cv.vgrad(['#4a2a2a', '#1a1018'], 470, 716, m=(cv.yy > 470).astype(np.float32))
    lanterns(cv, [(70, 340), (160, 300), (360, 310), (450, 350)])

def neon_alley(cv):
    cv.vgrad(['#06040e', '#0c0818', '#160c26', '#1e1030', '#140a22'], 0, 716)
    cv.glow(256, 300, 260, '#ff3aa8', 0.25)
    for x0, x1 in ((0, 90), (420, 512)):
        cv.fill(cv.mask([(x0, 0), (x1, 0), (x1, 716), (x0, 716)]), C('#140e20'))
        for k in range(10):
            cv.fill(cv.line([(x0, 40 + k * 70), (x1, 40 + k * 70)], 2), C('#241a34'))
    for (x, y, w, h, col) in ((20, 160, 50, 80, '#ff3aa8'), (440, 120, 50, 40, '#3ae8ff'), (430, 260, 60, 30, '#ffd040')):
        cv.glow(x + w / 2, y + h / 2, max(w, h) * 1.6, col, 0.5)
        r = cv.mask([(x, y), (x + w, y), (x + w, y + h), (x, y + h)]) - cv.mask([(x + 4, y + 4), (x + w - 4, y + 4), (x + w - 4, y + h - 4), (x + 4, y + h - 4)])
        cv.fill(np.clip(r, 0, 1), C(col))
    rng = np.random.default_rng(5)
    for i in range(160):
        x, y = rng.uniform(0, 512), rng.uniform(0, 716)
        cv.fill(cv.line([(x, y), (x - 3, y + 16)], 1.0), C('#8a9ac8'), 0.35)
    fog(cv, 500, 716, '#3a1e5a', 0.4)

def fog_dock(cv):
    cv.vgrad(['#0e1626', '#1e2a40', '#3a4a64', '#5a6a80'], 0, 500)
    cv.glow(90, 170, 120, '#ffe8b0', 0.5)
    cv.form(cv.mask([(70, 120), (110, 120), (116, 330), (64, 330)]), '#3a4458', round_=20, cast=0.0, rim=0.2)
    cv.form(cv.mask([(60, 100), (120, 100), (110, 130), (70, 130)]), '#ffe8a0', round_=8, cast=0.0, rim=0.0)
    cv.rays(90, 112, 3, '#fff0c0', 0.35, spread=0.6, ang0=0.15)
    fog(cv, 200, 520, '#8a9ab0', 0.55, seed=6)
    sea = (cv.yy > 470).astype(np.float32)
    cv.vgrad(['#4a5a70', '#1a2232'], 470, 716, m=sea)
    for x in (30, 140, 380, 480):
        cv.form(cv.mask([(x - 8, 420), (x + 8, 420), (x + 8, 716), (x - 8, 716)]), '#2a2420', round_=8, cast=0.3)
    fog(cv, 420, 716, '#9aaac0', 0.35, seed=7)

def storm_sea(cv):
    cv.vgrad(['#0a1020', '#1a2a40', '#2a3a50', '#3a4a5a'], 0, 520)
    clouds(cv, 0, 300, '#4a5a70', 0.6, seed=12, scale=60)
    cv.fill(cv.line(spline([(300, 0), (280, 80), (320, 130), (290, 220)], closed=False, n=8), 3.0, 1.0), C('#e0f0ff'), 0.9)
    cv.glow(300, 120, 140, '#a0c8ff', 0.4)
    rng = np.random.default_rng(8)
    for i in range(220):
        x, y = rng.uniform(0, 512), rng.uniform(0, 716)
        cv.fill(cv.line([(x, y), (x - 8, y + 22)], 1.0), C('#a0b0c8'), 0.3)
    sea = (cv.yy > 480).astype(np.float32)
    cv.vgrad(['#2a4a5a', '#0a1a24'], 480, 716, m=sea)
    for i in range(12):
        x = rng.uniform(0, 512)
        cv.fill(cv.mask(ell(x, 490 + rng.uniform(0, 40), rng.uniform(30, 70), 8)), C('#c8e0e8'), 0.5)

def crystal_cave(cv, col='#5fd6f0', deep='#04101e'):
    cv.vgrad([deep, '#082038', '#0e3050', '#0a2038'], 0, 716)
    cv.glow(256, 330, 280, col, 0.25)
    silhouettes(cv, 716, '#0a2a44', hmin=200, hmax=420, wmin=40, wmax=90, kind='crystal', seed=11)
    rng = np.random.default_rng(12)
    for i in range(14):
        x, y = rng.uniform(0, 512), rng.uniform(380, 716)
        h = rng.uniform(60, 180)
        w = h * rng.uniform(0.25, 0.4)
        t = rng.uniform(-0.4, 0.4)
        pts = [(x - w / 2, y), (x - w * 0.3 + t * h * 0.4, y - h * 0.8), (x + t * h * 0.5, y - h), (x + w * 0.3 + t * h * 0.4, y - h * 0.8), (x + w / 2, y)]
        cv.glow(x, y - h / 2, h, col, 0.15)
        cv.form(cv.mask(pts), col, shadow='#0a4060', light='#e0ffff', round_=w * 0.4, gloss=0.6, cast=0.3, rim=0.3)
    cv.sparkles(70, (0, 0, 512, 716), ['#e0ffff', '#9ff0ff', '#ffffff'], r=(0.5, 1.6), k=0.8)

def aurora(cv):
    cv.vgrad(['#020818', '#06183a', '#0a2a4a', '#123a50'], 0, 520)
    cv.sparkles(90, (0, 0, 512, 400), ['#ffffff', '#c0e0ff'], r=(0.4, 1.2), k=0.8, cross=0.08)
    n = cv.noise(90, 3, seed=21)
    for k, col in enumerate(('#40ffb0', '#60c0ff', '#c080ff')):
        y = 140 + k * 60 + (n - 0.5) * 120 + np.sin(cv.xx / 80 + k) * 30
        band = np.exp(-((cv.yy - y) / 26) ** 2) * (0.6 + 0.4 * np.sin(cv.xx / 13 + k * 2))
        cv.add(band, C(col), 0.35)
    ice = (cv.yy > 520).astype(np.float32)
    cv.vgrad(['#a0c8e0', '#3a5a7a'], 520, 716, m=ice)
    silhouettes(cv, 540, '#1a3048', hmin=30, hmax=110, wmin=30, wmax=70, kind='crystal', seed=22)

def light_tower(cv):
    cv.vgrad(['#060a24', '#101a48', '#24306a', '#5a4a8a'], 0, 716)
    cv.sparkles(80, (0, 0, 512, 500), ['#ffffff', '#d0e0ff'], r=(0.4, 1.2), k=0.8, cross=0.1)
    tx = 400
    cv.form(cv.mask([(tx - 30, 716), (tx - 18, 120), (tx + 18, 120), (tx + 30, 716)]), '#8ad8ff', shadow='#2a5a8a', light='#e8ffff', round_=24, gloss=0.6, cast=0.0)
    cv.glow(tx, 110, 140, '#bff8ff', 0.8)
    cv.rays(tx, 110, 6, '#d0faff', 0.3, spread=3.2, ang0=0.0, length=500)
    silhouettes(cv, 716, '#0c1430', hmin=60, hmax=180, wmin=30, wmax=60, kind='crystal', seed=31)

def hive(cv):
    """The amber hive of the Ossari: honeycomb walls glowing from within."""
    cv.vgrad(['#1a0a02', '#3a1a06', '#5a2a08', '#2a1404'], 0, 716)
    r = 34
    for row in range(-1, 14):
        for col in range(-1, 10):
            x = col * r * 1.73 + (row % 2) * r * 0.866
            y = row * r * 1.5
            hexp = [(x + r * 0.92 * math.cos(math.pi / 6 + k * math.pi / 3), y + r * 0.92 * math.sin(math.pi / 6 + k * math.pi / 3)) for k in range(6)]
            m = cv.mask(hexp)
            lit = 0.5 + 0.5 * math.sin(x * 0.03 + y * 0.02)
            cv.form(m, mix(C('#8a4a10'), C('#f0a030'), lit * 0.8), shadow='#3a1a04', light='#ffd070', round_=20, cast=0.0, rim=0.1, line='#1a0a02', line_w=2.5)
            if (row * 7 + col * 3) % 5 == 0:
                cv.glow(x, y, r * 1.3, '#ffb040', 0.35)
    cv.vignette(0.5, '#0a0400')

def mine(cv):
    cv.vgrad(['#0a0604', '#1e140c', '#2a1c10', '#140c06'], 0, 716)
    rock = cv.noise(30, 5, seed=41)
    cv.multiply(np.clip(rock * 1.3 - 0.2, 0, 1), C('#5a4030'), 0.6)
    tun = cv.mask(spline([(150, 520), (170, 300), (256, 230), (342, 300), (362, 520)], closed=True, n=10))
    cv.fill(tun, C('#060402'))
    cv.glow(256, 380, 90, '#ffc070', 0.35, m=tun)
    for i in range(7):
        y = 520 + i * 30
        cv.fill(cv.line([(256 - 20 - i * 30, y), (256 + 20 + i * 30, y)], 4 + i), C('#4a3020'))
    cv.fill(cv.line([(240, 520), (40, 716)], 5), C('#8a8a90'))
    cv.fill(cv.line([(272, 520), (472, 716)], 5), C('#8a8a90'))
    rng = np.random.default_rng(42)
    for i in range(10):
        x, y = rng.uniform(0, 512), rng.uniform(100, 600)
        cv.glow(x, y, 30, '#40ffd0', 0.4)
        cv.form(cv.mask([(x - 6, y + 8), (x, y - 12), (x + 6, y + 8)]), '#40ffd0', light='#e0fff8', round_=5, cast=0.0, gloss=0.5)
    lanterns(cv, [(90, 200), (430, 230)], '#ffc070')

def swamp(cv, night=True):
    cv.vgrad(['#020a08', '#06201a', '#0e3a2a', '#1a4a30'] if night else ['#1a3a3a', '#3a6a4a', '#8aa860', '#c0c880'], 0, 500)
    cv.glow(360, 140, 50, '#e0ffd0', 0.6)
    cv.form(cv.mask(ell(360, 140, 30, 30)), '#e8f8d8', shadow='#8ab8a0', round_=30, cast=0.0, rim=0.0, line=False)
    silhouettes(cv, 500, '#0a2018', hmin=150, hmax=330, wmin=16, wmax=40, kind='rock', seed=51)
    fog(cv, 330, 560, '#4a8a6a', 0.45, seed=52)
    water = (cv.yy > 500).astype(np.float32)
    cv.vgrad(['#1a4a3a', '#061810'], 500, 716, m=water)
    rng = np.random.default_rng(53)
    for i in range(7):
        x, y = rng.uniform(0, 512), rng.uniform(530, 700)
        cv.form(cv.mask(ell(x, y, 40, 11)), '#3a8a3a', shadow='#164a1e', light='#80d060', round_=8, cast=0.4)
        if i % 2 == 0:
            cv.form(cv.mask(ell(x + 8, y - 8, 9, 7)), '#ff9ad8', light='#ffe0f4', round_=6, cast=0.2)
    for i in range(14):
        x = rng.uniform(0, 512)
        cv.fill(cv.line(spline([(x, 716), (x + rng.uniform(-10, 10), 560), (x + rng.uniform(-20, 20), 470)], closed=False, n=6), 3, 1), C('#0e2a1a'))
    cv.sparkles(40, (0, 250, 512, 650), ['#e0ff80', '#c0ff60', '#fff0a0'], r=(0.8, 2.0), k=0.9)

def forge(cv):
    cv.vgrad(['#0a0202', '#1a0604', '#2a0a04', '#120402'], 0, 716)
    cv.glow(256, 560, 320, '#ff6020', 0.55)
    for x in (40, 470):
        cv.form(cv.mask([(x - 40, 716), (x - 34, 80), (x + 34, 80), (x + 40, 716)]), '#2a1a18', shadow='#0a0404', round_=30, cast=0.0, rim=0.6)
    rng = np.random.default_rng(61)
    for i in range(80):
        x, y = rng.uniform(0, 512), rng.uniform(100, 716)
        cv.glow(x, y, 6, '#ffa040', 0.6)
    fog(cv, 380, 716, '#ff5020', 0.18, seed=62)

def volcano(cv):
    cv.vgrad(['#0a0204', '#2a0604', '#6a1404', '#c83a0a', '#ff7a20'], 0, 470)
    clouds(cv, 40, 300, '#3a1010', 0.7, seed=71, scale=60)
    cone = cv.mask([(60, 470), (200, 210), (300, 210), (460, 470)])
    cv.form(cone, '#2a1210', shadow='#0a0404', round_=60, cast=0.0, rim=0.7)
    cv.glow(250, 210, 120, '#ff8020', 0.8)
    cv.fill(cv.line(spline([(240, 215), (230, 300), (250, 380), (230, 470)], closed=False, n=8), 8, 14), C('#ff7020'))
    cv.fill(cv.line(spline([(260, 215), (290, 300), (280, 400), (320, 470)], closed=False, n=8), 6, 10), C('#ffa040'))
    ground = (cv.yy > 470).astype(np.float32)
    cv.vgrad(['#3a1008', '#0a0302'], 470, 716, m=ground)
    rng = np.random.default_rng(72)
    for i in range(16):
        x0, y0 = rng.uniform(0, 512), rng.uniform(480, 716)
        cv.fill(cv.line(spline([(x0, y0), (x0 + rng.uniform(20, 60), y0 + rng.uniform(-10, 10)), (x0 + rng.uniform(60, 120), y0 + rng.uniform(-10, 20))], closed=False, n=6), 2.5, 1), C('#ff6a20'), 0.9)
    cv.sparkles(60, (0, 0, 512, 716), ['#ffa040', '#ffd080', '#ff6020'], r=(0.6, 1.8), k=0.9)

def basalt(cv):
    cv.vgrad(['#1a0e10', '#3a1a1a', '#6a2a1a', '#a04a2a'], 0, 716)
    rng = np.random.default_rng(81)
    for i in range(9):
        x = i * 64 - 20 + rng.uniform(-10, 10)
        top = rng.uniform(180, 420)
        cv.form(cv.mask([(x, 716), (x, top + 10), (x + 30, top), (x + 60, top + 10), (x + 60, 716)]), '#2a1e20', shadow='#0e0808', light='#5a3a34', round_=24, cast=0.3, rim=0.5)
    fog(cv, 420, 716, '#ff6a30', 0.2, seed=82)
    cv.sparkles(40, (0, 0, 512, 716), ['#ff9040', '#ffd080'], r=(0.6, 1.6), k=0.8)

def void(cv, eclipse=False):
    """The void of the Nhul: deep violet space, nebula ribbons, a cold eclipse."""
    cv.vgrad(['#000002', '#06021a', '#120630', '#1a0a3a', '#0a0420'], 0, 716)
    n = cv.noise(70, 5, seed=91)
    cv.add(np.clip(n - 0.45, 0, 1) * 1.6, C('#6a2aa8'), 0.6)
    cv.add(np.clip(cv.noise(40, 4, seed=92) - 0.55, 0, 1) * 2, C('#2a6ab0'), 0.4)
    cv.sparkles(150, (0, 0, 512, 716), ['#ffffff', '#e0c0ff', '#a0d0ff'], r=(0.3, 1.3), k=0.9, cross=0.1)
    if eclipse:
        cv.glow(330, 170, 140, '#d0a0ff', 0.7)
        ring = cv.mask(ell(330, 170, 66, 66)) - cv.mask(ell(330, 170, 60, 60))
        cv.add(np.clip(ring, 0, 1), C('#fff0ff'), 0.9)
        cv.fill(cv.mask(ell(330, 170, 61, 61)), C('#04000a'))

def abyss(cv):
    cv.vgrad(['#02000a', '#080420', '#0e0838', '#04020e'], 0, 716)
    cv.rays(256, -40, 7, '#7a5aff', 0.25, spread=0.5, ang0=math.pi / 2, length=600)
    rng = np.random.default_rng(101)
    for i in range(60):
        x, y = rng.uniform(0, 512), rng.uniform(0, 716)
        r = rng.uniform(2, 7)
        cv.glow(x, y, r * 3, '#9a7aff', 0.25)
        cv.fill(cv.mask(ell(x, y, r, r)) - cv.mask(ell(x - r * 0.2, y - r * 0.2, r * 0.75, r * 0.75)), C('#c0b0ff'), 0.4)

def throne(cv, col='#ffc040'):
    cv.vgrad(['#140802', '#3a1a06', '#6a3a10', '#2a1404'], 0, 716)
    cv.rays(256, -60, 9, '#ffd080', 0.35, spread=0.45, ang0=math.pi / 2, length=700)
    for x in (70, 442):
        cv.form(cv.mask([(x - 30, 716), (x - 26, 120), (x + 26, 120), (x + 30, 716)]), '#7a4a18', shadow='#2a1404', light='#e0a040', round_=26, cast=0.0, rim=0.4)
        cv.form(cv.mask(ell(x, 116, 36, 14)), '#c08030', round_=12, gloss=0.4, cast=0.2)
    cv.sparkles(50, (0, 0, 512, 716), ['#ffd080', '#ffffff'], r=(0.5, 1.5), k=0.8)
