"""Renders Vórtice's magic effects as flipbook sheets (8x6 = 48 frames of 256x256).
Sheets are drawn for additive blending on black. 'Tint' sheets are greyscale: the game colours them
per species and keeps the hottest parts white."""
import math, random, sys
import numpy as np
from PIL import Image

S = 256
COLS, ROWS = 8, 6
N = COLS * ROWS
ax = (np.arange(S) + 0.5) / S * 2 - 1
X, Y = np.meshgrid(ax, ax)
R = np.sqrt(X * X + Y * Y)
A = np.arctan2(Y, X)

def blur(img, r):
    """Approximate gaussian blur: three box blurs (works on HxW or HxWx3)."""
    r = int(max(1, r))
    out = img.astype(np.float32)
    for _ in range(3):
        for axis in (0, 1):
            pad = [(0, 0)] * out.ndim
            pad[axis] = (r + 1, r)
            p = np.pad(out, pad, mode='constant')
            c = np.cumsum(p, axis=axis)
            hi = np.take(c, range(2 * r + 1, c.shape[axis]), axis=axis)
            lo = np.take(c, range(0, c.shape[axis] - 2 * r - 1), axis=axis)
            out = (hi - lo) / (2 * r + 1)
    return out

def noise(seed, cells, size=S):
    rnd = np.random.RandomState(seed)
    small = rnd.rand(cells, cells).astype(np.float32)
    im = Image.fromarray((small * 255).astype(np.uint8)).resize((size, size), Image.BICUBIC)
    return np.asarray(im).astype(np.float32) / 255.0

def fbm(seed, t=0.0):
    n = noise(seed, 5) * 0.5 + noise(seed + 1, 11) * 0.3 + noise(seed + 2, 23) * 0.2
    return n

def splat(buf, x, y, v, rad=1):
    """Add a small soft dot at normalised coords (-1..1)."""
    px = (x + 1) / 2 * S; py = (y + 1) / 2 * S
    xi, yi = int(px), int(py)
    for dy in range(-rad, rad + 1):
        for dx in range(-rad, rad + 1):
            xx, yy = xi + dx, yi + dy
            if 0 <= xx < S and 0 <= yy < S:
                d = math.hypot(xx + 0.5 - px, yy + 0.5 - py) / (rad + 0.5)
                if d < 1:
                    buf[yy, xx] += v * (1 - d * d)

def streak(buf, x0, y0, x1, y1, v, rad=1):
    n = int(max(abs(x1 - x0), abs(y1 - y0)) * S / 2) + 2
    for i in range(n):
        t = i / (n - 1)
        splat(buf, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, v * (0.35 + 0.65 * t), rad)

def ease_out(t):
    return 1 - (1 - t) ** 3

def tone(c, k=1.0):
    return 1 - np.exp(-np.maximum(c, 0) * k)

def gauss(r0, w):
    return np.exp(-((R - r0) / max(w, 1e-4)) ** 2)

def to_rgb(g, col):
    return np.stack([g * col[0], g * col[1], g * col[2]], axis=-1)

def save_sheet(name, frames):
    sheet = np.zeros((ROWS * S, COLS * S, 3), np.float32)
    for i, f in enumerate(frames):
        if f.ndim == 2:
            f = np.stack([f] * 3, axis=-1)
        r, c = divmod(i, COLS)
        sheet[r * S:(r + 1) * S, c * S:(c + 1) * S] = f
    img = Image.fromarray((np.clip(sheet, 0, 1) * 255).astype(np.uint8))
    img.save(f"{OUT}/{name}.png", optimize=True)
    # a contact strip to look at
    prev = img.resize((COLS * 64, ROWS * 64), Image.BILINEAR)
    prev.save(f"{PREV}/{name}_prev.png")
    print("[vfx]", name)

# ---------------------------------------------------------------- impact (tint)
def impact():
    rnd = random.Random(1)
    sparks = [(rnd.uniform(0, math.tau), rnd.uniform(0.6, 1.6), rnd.uniform(0.4, 1.0)) for _ in range(70)]
    rays = [(rnd.uniform(0, math.tau), rnd.uniform(0.5, 1.0), rnd.uniform(0.02, 0.06)) for _ in range(22)]
    nz = fbm(3)
    frames = []
    for i in range(N):
        t = i / (N - 1)
        g = np.zeros((S, S), np.float32)
        # white flash
        g += 3.0 * math.exp(-t * 9) * np.exp(-(R / (0.1 + 0.35 * t)) ** 2)
        # shock ring, broken by noise
        rr = 0.08 + 0.85 * ease_out(min(1, t * 1.4))
        ring = gauss(rr, 0.035 + 0.05 * t) * (1 - t) ** 1.4 * 2.2
        g += ring * (0.55 + 0.6 * np.roll(nz, int(t * 40), axis=1))
        # second, thinner ring
        rr2 = 0.05 + 0.6 * ease_out(min(1, t * 1.9))
        g += gauss(rr2, 0.015) * max(0, 1 - t * 1.6) * 1.6
        # rays
        if t < 0.55:
            k = 1 - t / 0.55
            for (a, ln, w) in rays:
                da = np.angle(np.exp(1j * (A - a)))
                L = ln * ease_out(min(1, t * 3)) * 0.9
                g += np.exp(-(da / w) ** 2) * np.clip(1 - R / max(L, 0.01), 0, 1) * (R > 0.05) * k * 1.3
        # sparks with drag
        sp = np.zeros((S, S), np.float32)
        for (a, v, b) in sparks:
            d = v * (t * (1 - 0.55 * t)) * 0.75
            x, y = math.cos(a) * d, math.sin(a) * d
            tail = 0.05 + 0.05 * v * (1 - t)
            if d < 1.0:
                streak(sp, x - math.cos(a) * tail, y - math.sin(a) * tail, x, y, b * (1 - t) ** 1.2 * 1.4, 1)
        g += blur(sp, 1) * 1.4 + blur(sp, 4) * 0.8
        g = blur(g, 1) + blur(g, 6) * 0.5
        frames.append(tone(g, 1.3))
    save_sheet("impact", frames)

# ---------------------------------------------------------------- claws (tint)
def claws():
    rnd = random.Random(2)
    frames = []
    for i in range(N):
        t = i / (N - 1)
        g = np.zeros((S, S), np.float32)
        for k in range(3):
            off = (k - 1) * 0.22
            # an arc swiping diagonally: points along a curve, head travels fast
            head = ease_out(min(1, t / 0.28))
            fade = 1.0 if t < 0.3 else max(0, 1 - (t - 0.3) / 0.6)
            width = 0.022 + 0.03 * (t if t > 0.3 else 0)
            buf = np.zeros((S, S), np.float32)
            n = 90
            for j in range(n):
                u = j / (n - 1)
                if u > head:
                    break
                x = -0.75 + 1.5 * u + off * 0.7
                y = -0.7 + 1.4 * u - 0.35 * math.sin(u * math.pi) + off
                taper = math.sin(u * math.pi) ** 0.6
                splat(buf, x, y, taper * 1.2, 2)
            g += (blur(buf, 1 + int(width * 40)) * 1.8 + blur(buf, 7) * 0.8) * fade
        # sparks thrown off the slash
        sp = np.zeros((S, S), np.float32)
        if t > 0.12:
            for s in range(40):
                r2 = random.Random(s)
                u = r2.random()
                x0 = -0.75 + 1.5 * u; y0 = -0.7 + 1.4 * u - 0.35 * math.sin(u * math.pi)
                a = math.atan2(1.4, 1.5) + math.pi / 2 * (1 if r2.random() < 0.5 else -1) + r2.uniform(-0.6, 0.6)
                d = (t - 0.12) * r2.uniform(0.4, 1.2)
                streak(sp, x0 + math.cos(a) * d * 0.8, y0 + math.sin(a) * d * 0.8, x0 + math.cos(a) * d, y0 + math.sin(a) * d, (1 - t) * 1.2, 1)
        g += blur(sp, 1) * 1.2
        frames.append(tone(g, 1.4))
    save_sheet("claws", frames)

# ---------------------------------------------------------------- magic circle (tint, lies flat)
def magic_circle():
    rnd = random.Random(4)
    glyph_ang = [rnd.uniform(0, math.tau) for _ in range(28)]
    frames = []
    for i in range(N):
        t = i / (N - 1)
        appear = ease_out(min(1, t / 0.3))
        fade = 1.0 if t < 0.7 else max(0, 1 - (t - 0.7) / 0.3)
        rot = t * 2.2
        g = np.zeros((S, S), np.float32)
        reveal = lambda off: ((np.mod(A + math.pi + off, math.tau)) / math.tau) < appear
        g += gauss(0.86, 0.012) * reveal(0) * 1.6
        g += gauss(0.80, 0.008) * reveal(1.5) * 1.2
        g += gauss(0.55, 0.010) * reveal(3.0) * 1.3
        g += gauss(0.30, 0.012) * reveal(4.0) * 1.2
        # rune band: ticks and blocks between 0.62 and 0.76, rotating
        band = ((R > 0.62) & (R < 0.76)).astype(np.float32)
        pat = (np.sin((A + rot) * 36) > 0.55).astype(np.float32) * ((np.sin((A + rot) * 7) > -0.3)).astype(np.float32)
        g += band * pat * reveal(2.0) * 0.9
        # hexagram rotating the other way
        hx = np.zeros((S, S), np.float32)
        for tri in range(2):
            pts = [(0.55 * math.cos(-rot * 0.8 + tri * math.pi / 3 + k * math.tau / 3), 0.55 * math.sin(-rot * 0.8 + tri * math.pi / 3 + k * math.tau / 3)) for k in range(3)]
            for k in range(3):
                (x0, y0), (x1, y1) = pts[k], pts[(k + 1) % 3]
                streak(hx, x0, y0, x0 + (x1 - x0) * appear, y0 + (y1 - y0) * appear, 0.9, 1)
        g += blur(hx, 1) * 1.4
        # small glyph dots orbiting
        gd = np.zeros((S, S), np.float32)
        for a in glyph_ang:
            aa = a + rot * 1.5
            splat(gd, 0.42 * math.cos(aa), 0.42 * math.sin(aa), 1.2 * appear, 2)
        g += blur(gd, 1)
        # center glow pulse
        g += np.exp(-(R / 0.22) ** 2) * (0.6 + 0.3 * math.sin(t * 20)) * appear
        g = (g + blur(g, 5) * 0.9) * fade
        frames.append(tone(g, 1.2))
    save_sheet("magic_circle", frames)

# ---------------------------------------------------------------- shield (blue, coloured)
def shield():
    frames = []
    # hexagon grid distance field
    s3 = math.sqrt(3)
    q = X / 0.16; r = Y / 0.16
    def hexdist(x, y):
        # distance to nearest hex cell border on a pointy grid
        gx = x; gy = y * 2 / s3
        cx = np.round(gx); cy = np.round(gy)
        best = np.full(x.shape, 9.0, np.float32)
        for ox in (-1, 0, 1):
            for oy in (-1, 0, 1):
                hx = cx + ox + ((cy + oy) % 2) * 0.5
                hy = (cy + oy) * s3 / 2
                d = np.maximum(np.abs(x - hx) * 1.0, np.abs(x - hx) * 0.5 + np.abs(y - hy) * s3 / 2)
                best = np.minimum(best, d)
        return best
    hd = hexdist(q, r)
    edge = np.exp(-((0.5 - hd) / 0.06) ** 2)
    for i in range(N):
        t = i / (N - 1)
        appear = ease_out(min(1, t / 0.18))
        fade = 1.0 if t < 0.6 else max(0, 1 - (t - 0.6) / 0.4)
        rr = 0.9 * appear
        inside = (R < rr).astype(np.float32)
        ripple = np.exp(-((R - t * 1.3) / 0.12) ** 2)
        rim = gauss(rr, 0.035) * 1.6 + np.clip((R / max(rr, 0.01)) ** 6, 0, 1) * inside * 0.7
        g = edge * inside * (0.25 + 1.4 * ripple) + rim + np.exp(-(R / 0.3) ** 2) * math.exp(-t * 10) * 1.5
        g = (g + blur(g, 5) * 0.6) * fade
        col = to_rgb(tone(g, 1.3), (0.45, 0.8, 1.0)) + to_rgb(tone(g * ripple, 2.0), (0.5, 0.3, 0.0))
        frames.append(col)
    save_sheet("shield", frames)

# ---------------------------------------------------------------- poison (green, coloured)
def poison():
    rnd = random.Random(6)
    blobs = [(rnd.uniform(-0.35, 0.35), rnd.uniform(0.2, 0.5), rnd.uniform(0.15, 0.3), rnd.uniform(0, 1)) for _ in range(14)]
    bubbles = [(rnd.uniform(-0.6, 0.6), rnd.uniform(0.2, 0.8), rnd.uniform(0.03, 0.08), rnd.uniform(0, 0.6)) for _ in range(22)]
    nz1 = fbm(8); nz2 = fbm(12)
    frames = []
    for i in range(N):
        t = i / (N - 1)
        fade = min(1, t / 0.12) * (1.0 if t < 0.6 else max(0, 1 - (t - 0.6) / 0.4))
        cloud = np.zeros((S, S), np.float32)
        for (bx, sp, rad, ph) in blobs:
            by = 0.45 - t * sp * 1.6
            d = np.sqrt((X - bx - 0.08 * math.sin(t * 6 + ph * 6)) ** 2 + (Y - by) ** 2) / (rad * (1 + t * 0.8))
            cloud += np.exp(-d * d * 2)
        tex = np.roll(nz1, int(-t * 60), axis=0) * 0.6 + np.roll(nz2, int(t * 30), axis=1) * 0.4
        cloud = cloud * (0.4 + tex)
        g = np.zeros((S, S), np.float32)
        for (bx, by0, br, t0) in bubbles:
            if t > t0:
                tt = t - t0
                by = by0 - tt * 0.9
                rr = br * (1 + tt * 0.6)
                pop = 1.0 if tt < 0.3 else max(0, 1 - (tt - 0.3) * 6)
                g += np.exp(-((np.sqrt((X - bx) ** 2 + (Y - by) ** 2) - rr) / 0.012) ** 2) * pop * 1.2
        green = to_rgb(tone(cloud * fade * 0.9, 1.0), (0.35, 1.0, 0.25)) + to_rgb(tone(cloud * fade, 0.4) ** 3, (0.6, 0.0, 0.8)) * 0.35
        green += to_rgb(tone(blur(g, 1) * fade, 1.4), (0.75, 1.0, 0.55))
        frames.append(green)
    save_sheet("poison", frames)

# ---------------------------------------------------------------- victory (gold, coloured, lies flat)
def victory():
    rnd = random.Random(9)
    stars = [(rnd.uniform(0, math.tau), rnd.uniform(0.2, 0.95), rnd.uniform(0, 1), rnd.uniform(0.6, 1.4)) for _ in range(40)]
    frames = []
    for i in range(N):
        t = i / (N - 1)
        appear = ease_out(min(1, t / 0.25))
        fade = 1.0 if t < 0.65 else max(0, 1 - (t - 0.65) / 0.35)
        rays = (np.cos(A * 12 + t * 3) * 0.5 + 0.5) ** 6 + (np.cos(A * 7 - t * 2) * 0.5 + 0.5) ** 8 * 0.7
        g = rays * np.exp(-R * 2.2) * appear * 1.6
        g += gauss(0.2 + 0.75 * ease_out(t), 0.03) * (1 - t) * 1.8
        g += gauss(0.1 + 0.5 * ease_out(t), 0.02) * (1 - t) * 1.2
        g += np.exp(-(R / 0.25) ** 2) * (1.2 + 0.4 * math.sin(t * 25))
        sp = np.zeros((S, S), np.float32)
        for (a, d, ph, sz) in stars:
            tw = max(0, math.sin((t * 3 + ph) * math.pi)) ** 2
            x, y = math.cos(a) * d * appear, math.sin(a) * d * appear
            L = 0.05 * sz * tw
            streak(sp, x - L, y, x + L, y, 1.2 * tw, 0)
            streak(sp, x, y - L, x, y + L, 1.2 * tw, 0)
        g += blur(sp, 1) * 2.0
        g = (g + blur(g, 6) * 0.6) * fade
        col = to_rgb(tone(g, 1.1), (1.0, 0.78, 0.35)) + to_rgb(tone(g, 0.5) ** 4, (0.0, 0.2, 0.55))
        frames.append(col)
    save_sheet("victory", frames)

# ---------------------------------------------------------------- buff: rising chevrons and sparkles (tint)
def buff():
    rnd = random.Random(13)
    parts = [(rnd.uniform(-0.6, 0.6), rnd.uniform(0, 1), rnd.uniform(0.5, 1.2)) for _ in range(45)]
    frames = []
    for i in range(N):
        t = i / (N - 1)
        fade = min(1, t / 0.1) * (1.0 if t < 0.65 else max(0, 1 - (t - 0.65) / 0.35))
        g = np.zeros((S, S), np.float32)
        for k in range(3):
            cy = 0.6 - ((t * 1.4 + k / 3) % 1) * 1.4
            ch = np.zeros((S, S), np.float32)
            streak(ch, -0.35, cy + 0.25, 0, cy, 1.0, 2)
            streak(ch, 0, cy, 0.35, cy + 0.25, 1.0, 2)
            life = 1 - abs((cy + 0.1) / 0.75)
            g += blur(ch, 1) * max(0, life) * 1.6
        sp = np.zeros((S, S), np.float32)
        for (x, ph, v) in parts:
            y = 0.9 - ((t * v + ph) % 1) * 1.8
            splat(sp, x * (1 - 0.3 * (0.9 - y)), y, 1.0, 1)
        g += blur(sp, 1) * 1.5
        g += np.exp(-((X / 0.5) ** 2 + ((Y - 0.7) / 0.18) ** 2)) * 0.8
        g = (g + blur(g, 5) * 0.6) * fade
        frames.append(tone(g, 1.3))
    save_sheet("buff", frames)

# ---------------------------------------------------------------- shatter: shards flying out (tint)
def shatter():
    rnd = random.Random(21)
    shards = []
    for k in range(26):
        a = rnd.uniform(0, math.tau)
        shards.append((a, rnd.uniform(0.4, 1.3), rnd.uniform(0.04, 0.1), rnd.uniform(-8, 8), rnd.uniform(0, math.tau)))
    frames = []
    for i in range(N):
        t = i / (N - 1)
        img = Image.new('L', (S, S), 0)
        from PIL import ImageDraw
        dr = ImageDraw.Draw(img)
        for (a, v, sz, spin, a0) in shards:
            d = v * t * (1 - 0.4 * t) * 0.8
            cx, cy = math.cos(a) * d, math.sin(a) * d + 0.6 * t * t
            ang = a0 + spin * t
            pts = []
            for j in range(3):
                aa = ang + j * math.tau / 3 + (0.4 if j == 1 else 0)
                pts.append(((cx + math.cos(aa) * sz + 1) / 2 * S, (cy + math.sin(aa) * sz * 0.7 + 1) / 2 * S))
            glint = 0.5 + 0.5 * math.sin(ang * 2)
            val = int(255 * (1 - t) ** 0.8 * (0.35 + 0.65 * glint))
            dr.polygon(pts, fill=val // 3, outline=val)
        g = np.asarray(img).astype(np.float32) / 255.0
        g += 2.5 * math.exp(-t * 10) * np.exp(-(R / 0.25) ** 2)
        g = g * 1.2 + blur(g, 4) * 0.7
        frames.append(tone(g, 1.4))
    save_sheet("shatter", frames)

# ---------------------------------------------------------------- flames: tongues of fire rising (tint) — Fúria
def flames():
    frames = []
    base = [noise(40 + k, c) for k, c in enumerate((6, 12, 24))]
    for i in range(N):
        t = i / (N - 1)
        fade = min(1, t / 0.12) * (1.0 if t < 0.6 else max(0, 1 - (t - 0.6) / 0.4))
        sh = int(t * S * 1.6)
        n = np.roll(base[0], -sh, axis=0) * 0.5 + np.roll(base[1], -sh * 2, axis=0) * 0.3 + np.roll(base[2], -sh * 3, axis=0) * 0.2
        h = (Y + 1) / 2                       # 0 top .. 1 bottom
        width = 0.15 + 0.55 * h
        body = np.clip(1 - np.abs(X) / width, 0, 1) ** 1.2
        g = body * np.clip(n * 1.8 - (1 - h) * 1.3, 0, 2) * (0.4 + h)
        g += np.exp(-((X / 0.35) ** 2 + ((Y - 0.8) / 0.2) ** 2)) * 1.2
        g = (g + blur(g, 4) * 0.6) * fade
        frames.append(tone(g, 1.5))
    save_sheet("flames", frames)

# ---------------------------------------------------------------- mirror: a pane of glass flips and glints (tint) — Espelho
def mirror():
    frames = []
    for i in range(N):
        t = i / (N - 1)
        fade = min(1, t / 0.1) * max(0, 1 - max(0, t - 0.6) / 0.4)
        w = abs(math.cos(t * math.pi * 2.0)) * 0.55 + 0.05
        pane = (np.abs(X) < w) * (np.abs(Y) < 0.75)
        edge = pane & ~((np.abs(X) < w - 0.03) & (np.abs(Y) < 0.72))
        g = pane * 0.25 + edge * 1.4
        sweep = np.exp(-((X + Y * 0.5 - (t * 3 - 1.5)) / 0.08) ** 2) * pane * 2.0
        g = g + sweep
        g += 2.0 * math.exp(-((t - 0.5) / 0.06) ** 2) * np.exp(-(R / 0.25) ** 2)
        g = (g + blur(g.astype(np.float32), 5) * 0.6) * fade
        frames.append(tone(g, 1.3))
    save_sheet("mirror", frames)

# ---------------------------------------------------------------- swarm: motes spiral in and burst (tint) — Enxame
def swarm():
    rnd = random.Random(31)
    motes = [(rnd.uniform(0, math.tau), rnd.uniform(0.5, 1.1), rnd.uniform(2, 5), rnd.uniform(0.6, 1.0)) for _ in range(90)]
    frames = []
    for i in range(N):
        t = i / (N - 1)
        sp = np.zeros((S, S), np.float32)
        for (a, r0, spd, b) in motes:
            r = r0 * (1 - ease_out(min(1, t * 1.3))) + (0.6 * max(0, t - 0.75) * r0 * 3)
            aa = a + spd * t
            splat(sp, math.cos(aa) * r * 0.9, math.sin(aa) * r * 0.9, b * (1 if t < 0.85 else (1 - t) / 0.15), 1)
        g = blur(sp, 1) * 1.6 + blur(sp, 5) * 0.8
        g += 2.5 * math.exp(-((t - 0.78) / 0.05) ** 2) * np.exp(-(R / 0.3) ** 2)
        frames.append(tone(g, 1.4))
    save_sheet("swarm", frames)

# ---------------------------------------------------------------- beam: a column of light falls from above (tint) — Bênção, Reforço, Vórtice
def beam():
    frames = []
    for i in range(N):
        t = i / (N - 1)
        fade = min(1, t / 0.08) * max(0, 1 - max(0, t - 0.55) / 0.45)
        drop = ease_out(min(1, t * 2.5))
        col = np.exp(-(X / (0.18 + 0.05 * math.sin(t * 20))) ** 2) * (Y < -1 + drop * 2.0)
        g = col * 1.4 + np.exp(-(X / 0.05) ** 2) * (Y < -1 + drop * 2.0) * 1.5
        for k in range(3):
            rr = ((t * 1.5 + k / 3) % 1)
            g += np.exp(-(((X / 0.6) ** 2 + ((Y - 0.75) / 0.15) ** 2) ** 0.5 - rr) ** 2 / 0.003) * (1 - rr) * 1.2 * (t > 0.2)
        g = (g + blur(g.astype(np.float32), 6) * 0.7) * fade
        frames.append(tone(g, 1.3))
    save_sheet("beam", frames)

# ---------------------------------------------------------------- speed: streaks rush past (tint) — Iniciativa, Emboscada
def speed():
    rnd = random.Random(41)
    lines = [(rnd.uniform(-0.8, 0.8), rnd.uniform(0.3, 0.9), rnd.uniform(0, 1), rnd.uniform(0.4, 1.0)) for _ in range(36)]
    frames = []
    for i in range(N):
        t = i / (N - 1)
        fade = min(1, t / 0.1) * max(0, 1 - max(0, t - 0.6) / 0.4)
        sp = np.zeros((S, S), np.float32)
        for (y, ln, ph, b) in lines:
            x1 = ((t * 2.2 + ph) % 1.6) * 2 - 1.3
            streak(sp, x1 - ln, y, x1, y, b, 1)
        g = (blur(sp, 1) * 1.5 + blur(sp, 4) * 0.5) * fade
        frames.append(tone(g, 1.4))
    save_sheet("speed", frames)

# ---------------------------------------------------------------- silence: rings of quiet spread and the air goes still (tint) — Silêncio
def silence():
    frames = []
    for i in range(N):
        t = i / (N - 1)
        g = np.zeros((S, S), np.float32)
        for k in range(4):
            rr = ease_out(min(1, max(0, t * 1.4 - k * 0.12))) * 0.95
            if rr > 0:
                g += gauss(rr, 0.02 + 0.03 * rr) * (1 - rr) * 1.6
        g += np.exp(-(R / 0.12) ** 2) * math.exp(-t * 4) * 2.0
        g = g + blur(g, 4) * 0.5
        frames.append(tone(g, 1.3))
    save_sheet("silence", frames)

# ---------------------------------------------------------------- bond: two orbs joined by a pulsing arc (tint) — Vínculo
def bond():
    frames = []
    for i in range(N):
        t = i / (N - 1)
        fade = min(1, t / 0.1) * max(0, 1 - max(0, t - 0.6) / 0.4)
        sp = np.zeros((S, S), np.float32)
        for k in range(60):
            u = k / 59
            x = -0.6 + 1.2 * u
            y = -math.sin(u * math.pi) * 0.45 + math.sin(u * 12 - t * 20) * 0.03
            splat(sp, x, y, 0.8 + 0.6 * math.sin(u * 6 - t * 14), 1)
        g = blur(sp, 1) * 1.4 + blur(sp, 5) * 0.6
        for x0 in (-0.6, 0.6):
            g += np.exp(-(((X - x0) ** 2 + Y ** 2) / 0.012)) * (1.6 + 0.6 * math.sin(t * 18))
        frames.append(tone(g * fade, 1.3))
    save_sheet("bond", frames)

if __name__ == '__main__':
    OUT = sys.argv[1]
    PREV = sys.argv[2]
    which = sys.argv[3:] or ['impact', 'claws', 'magic_circle', 'shield', 'poison', 'victory', 'buff', 'shatter']
    for w in which:
        globals()[w]()
