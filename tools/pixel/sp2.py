"""Species pieces for the v2 (HD) painter."""
from hd import *

# ---------------------------------------------------------------- Vael: faceted translucent crystal
def facet(A, pts, col, alpha=0.85, char=True, edge=None, ew=0.9):
    m = A.mask(pts)
    A.paint(m, col, char=char, alpha=alpha)
    if edge is not None:
        for i in range(len(pts)):
            A.paint(A.line_mask([pts[i], pts[(i + 1) % len(pts)]], ew), edge)
    return m

def crystal_head(A, cx, cy, s, tones, eye='#dcffff', look=0.0, tilt=0.0):
    """Long faceted head: lit facets towards the upper right, glowing eye slits."""
    ca, sa = math.cos(tilt), math.sin(tilt)
    def P(u, v):
        return (cx + (u * ca - v * sa) * s, cy + (u * sa + v * ca) * s)
    top, l, r = P(0, -26), P(-15, -4), P(15, -4)
    jl, jr, chin, mid = P(-10, 14), P(10, 14), P(0, 22), P(2, -2)
    brow_l, brow_r = P(-13, -9), P(13, -9)
    facet(A, [top, brow_l, l, mid], tones[2])
    facet(A, [top, mid, r, brow_r], tones[4])
    facet(A, [l, jl, chin, mid], tones[1])
    facet(A, [mid, chin, jr, r], tones[3])
    hl = mixc(tones[4], hexc('#ffffff'), 0.6)
    for a, b in ((top, mid), (mid, chin), (l, mid), (mid, r)):
        A.paint(A.line_mask([a, b], 0.8), hl)
    for a, b in ((top, brow_l), (brow_l, l), (l, jl), (jl, chin), (chin, jr), (jr, r), (r, brow_r), (brow_r, top)):
        A.paint(A.line_mask([a, b], 1.0), tones[0])
    ec = hexc(eye)
    for sx in (-1, 1):
        e0, e1 = P(sx * 4 + look, 1), P(sx * 10 + look, -1)
        A.glow((e0[0] + e1[0]) / 2, (e0[1] + e1[1]) / 2, 9 * s, ec, 0.45)
        A.paint(A.line_mask([e0, e1], 2.4 * s, 1.4 * s), ec)
        A.paint(A.line_mask([e0, e1], 0.9 * s), hexc('#ffffff'))
    A.paint(A.ell(*P(-3, -18), 1.2 * s, 1.2 * s), hexc('#ffffff'))

# ---------------------------------------------------------------- Ossari: amber chitin insects
def chitin(k=0.0):
    base = dict(base=hexc('#e0861c'), shadow=hexc('#9a4a0c'), light=hexc('#ffc458'), deep=hexc('#5a2406'))
    return {key: mixc(v, hexc('#1a0800'), k) for key, v in base.items()}

def bug_head(A, cx, cy, s, ch, L, eye='#3ae08a', look=0.0, mand=True, ant=True, crest=None):
    ec = hexc(eye)
    if ant:
        for sx in (-1, 1):
            a = A.line_mask(smooth([(cx + sx * 6 * s, cy - 12 * s), (cx + sx * 14 * s, cy - 30 * s), (cx + sx * 26 * s, cy - 38 * s)], closed=False), 2.6 * s, 1.4 * s)
            A.shade(a, **ch, L=L, s=1.2, h=0.6)
            A.shade(A.ell(cx + sx * 26 * s, cy - 38 * s, 2.6 * s, 2.6 * s), **ch, L=L, s=1, h=0.6)
    head = A.mask(smooth([(cx - 17 * s, cy - 6 * s), (cx - 10 * s, cy - 17 * s), (cx + 10 * s, cy - 17 * s), (cx + 17 * s, cy - 6 * s), (cx + 13 * s, cy + 9 * s), (cx + 6 * s, cy + 18 * s), (cx - 6 * s, cy + 18 * s), (cx - 13 * s, cy + 9 * s)], n=8))
    A.shade(head, **ch, L=L, s=4 * s, h=1.8 * s, ds=9 * s)
    A.paint(A.line_mask([(cx, cy - 16 * s), (cx, cy - 6 * s)], 1.0 * s), ch['shadow'])
    A.paint(A.line_mask(smooth([(cx - 9 * s, cy - 7 * s), (cx, cy - 5 * s), (cx + 9 * s, cy - 7 * s)], closed=False), 1.0 * s), ch['shadow'])
    for sx in (-1, 1):
        ex, ey = cx + sx * 10 * s + look, cy - 1 * s
        e = A.ell(ex, ey, 7 * s, 8.5 * s, rot=sx * 0.25)
        A.shade(e, ec * 0.85, ec * 0.4, np.minimum(ec * 1.35, 1), L=(-0.6, -1), s=2.5 * s, h=1.4 * s, char=True)
        for fy in np.arange(ey - 7 * s, ey + 8 * s, 2.2 * s):
            for fx in np.arange(ex - 6 * s, ex + 7 * s, 2.2 * s):
                A.paint(A.ell(fx, fy, 0.45 * s, 0.45 * s) * e, ec * 0.35, alpha=0.7)
        A.paint(A.ell(ex - sx * 2 * s - 1.5 * s, ey - 3.5 * s, 1.6 * s, 1.2 * s), hexc('#ffffff'))
    if mand:
        for sx in (-1, 1):
            m = A.line_mask(smooth([(cx + sx * 5 * s, cy + 14 * s), (cx + sx * 10 * s, cy + 22 * s), (cx + sx * 3 * s, cy + 28 * s)], closed=False), 4 * s, 1.2 * s)
            A.shade(m, **ch, L=L, s=1.4 * s, h=0.8)

def plates(A, cx, y0, y1, w0, w1, ch, L, n=4):
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        ya, yb = y0 + (y1 - y0) * t0, y0 + (y1 - y0) * t1
        wa, wb = w0 + (w1 - w0) * t0, w0 + (w1 - w0) * t1
        m = A.mask(smooth([(cx - wa, ya), (cx + wa, ya), (cx + wb, yb), (cx, yb + 2), (cx - wb, yb)], n=5))
        A.shade(m, **ch, L=L, s=3, h=1.4)

# ---------------------------------------------------------------- Murk: frog folk
def frog(base):
    b = hexc(base)
    return dict(base=b, shadow=mixc(b, hexc('#06140a'), 0.45), light=mixc(b, hexc('#e8ffd0'), 0.35), deep=mixc(b, hexc('#020806'), 0.7))

def frog_head(A, cx, cy, s, sk, L, iris='#ffc828', look=0.0, mood='smile', lids=0.0, spots=True):
    belly = dict(base=mixc(sk['light'], hexc('#fff8d8'), 0.4), shadow=sk['light'], light=hexc('#fffff0'))
    head = A.mask(smooth([(cx - 24 * s, cy + 2 * s), (cx - 20 * s, cy - 10 * s), (cx, cy - 14 * s), (cx + 20 * s, cy - 10 * s), (cx + 24 * s, cy + 2 * s), (cx + 16 * s, cy + 14 * s), (cx, cy + 17 * s), (cx - 16 * s, cy + 14 * s)], n=8))
    A.shade(head, **sk, L=L, s=5 * s, h=2 * s, ds=11 * s)
    chin = A.mask(smooth([(cx - 18 * s, cy + 5 * s), (cx, cy + 3 * s), (cx + 18 * s, cy + 5 * s), (cx + 12 * s, cy + 14 * s), (cx, cy + 17 * s), (cx - 12 * s, cy + 14 * s)], n=6))
    A.shade(chin, **belly, L=L, s=2 * s, h=1)
    if spots:
        for _ in range(8):
            x, y = cx + A.rnd.uniform(-18, 18) * s, cy + A.rnd.uniform(-11, 0) * s
            A.paint(A.ell(x, y, 1.8 * s, 1.3 * s) * head, sk['shadow'])
    ic = hexc(iris)
    for sx in (-1, 1):
        x, y = cx + sx * 13 * s, cy - 12 * s
        bulge = A.ell(x, y, 9 * s, 9 * s)
        A.shade(bulge, **sk, L=L, s=2.4 * s, h=1.2 * s)
        eye = A.ell(x + look * 0.5, y - 0.6 * s, 6.6 * s, 6.6 * s)
        A.shade(eye, ic, ic * 0.55, np.minimum(ic * 1.3, 1), L=(-0.5, -1), s=1.6 * s, h=1.0 * s)
        A.paint(A.ell(x + look * 0.5, y - 0.5 * s, 4.6 * s, 1.5 * s), hexc('#0c0806'))
        A.paint(A.ell(x + look * 0.5 - 2.2 * s, y - 3.4 * s, 1.6 * s, 1.6 * s), hexc('#ffffff'))
        if lids > 0:
            lid = A.ell(x, y - 0.6 * s, 7.4 * s, 7.4 * s) * (A.Y < y - 7 * s + lids * 13 * s)
            A.shade(lid, **sk, L=L, s=1.5 * s, h=0.8)
            A.paint(A.line_mask([(x - 6.6 * s, y - 7 * s + lids * 13 * s), (x + 6.6 * s, y - 7 * s + lids * 13 * s)], 1.2 * s), sk['deep'])
    m = []
    if mood == 'smile':
        m = [(cx - 18 * s, cy + 3 * s), (cx, cy + 9 * s), (cx + 18 * s, cy + 3 * s)]
    elif mood == 'grin':
        g = A.mask(smooth([(cx - 18 * s, cy + 2 * s), (cx, cy + 6 * s), (cx + 18 * s, cy + 2 * s), (cx, cy + 13 * s)], n=6))
        A.paint(g, hexc('#5a1414'))
        A.paint(A.mask(smooth([(cx - 15 * s, cy + 3.5 * s), (cx, cy + 7 * s), (cx + 15 * s, cy + 3.5 * s), (cx, cy + 8 * s)], n=4)), hexc('#f4eee4'))
        m = [(cx - 18 * s, cy + 2 * s), (cx, cy + 6 * s), (cx + 18 * s, cy + 2 * s)]
    elif mood == 'sly':
        m = [(cx - 18 * s, cy + 4 * s), (cx + 4 * s, cy + 7 * s), (cx + 18 * s, cy)]
    else:
        m = [(cx - 18 * s, cy + 5 * s), (cx + 18 * s, cy + 5 * s)]
    A.paint(A.line_mask(smooth(m, closed=False), 1.4 * s), sk['deep'])
    for sx in (-1, 1):
        A.paint(A.ell(cx + sx * 3.5 * s, cy - 5 * s, 0.9 * s, 0.7 * s), sk['deep'])
    A.paint(A.line_mask(smooth([(cx - 10 * s, cy - 9 * s), (cx - 3 * s, cy - 11 * s)], closed=False), 1.4 * s), sk['light'])

# ---------------------------------------------------------------- Pyrr: obsidian with lava
ROCK = dict(base=hexc('#2e2428'), shadow=hexc('#16101a'), light=hexc('#4e4044'), deep=hexc('#08060a'))
LAVA = [hexc('#6a1004'), hexc('#c8300a'), hexc('#ff6a10'), hexc('#ffb040'), hexc('#fff0a0')]

def cracks(A, region, n, seed=1, width=1.2, glow=0.35):
    """Glowing lava veins wandering inside a region mask."""
    import random as _r
    rnd = _r.Random(seed)
    ys, xs = np.nonzero(region[::SS, ::SS] > 0.5)
    if len(xs) == 0:
        return
    for _ in range(n):
        i = rnd.randrange(len(xs))
        x, y = xs[i] + 0.5, ys[i] + 0.5
        a = rnd.uniform(0, math.tau)
        pts = [(x, y)]
        for _j in range(rnd.randint(5, 11)):
            a += rnd.uniform(-0.7, 0.7)
            x += math.cos(a) * 2.6; y += math.sin(a) * 2.6
            if not (0 <= x < W and 0 <= y < H) or region[int(y * SS), int(x * SS)] < 0.5:
                break
            pts.append((x, y))
        if len(pts) > 2:
            m = A.line_mask(pts, width * 1.8, 0.4) * region
            A.glow_mask(m, 2.0, LAVA[2], glow)
            A.paint(m, LAVA[2])
            A.paint(A.line_mask(pts, width * 0.7, 0.2) * region, LAVA[3])

def ember_eyes(A, pts, col='#ffb030', r=3.0):
    c = hexc(col)
    for (x, y) in pts:
        A.glow(x, y, r * 4, c, 0.5)
        A.paint(A.ell(x, y, r * 1.3, r * 0.8), c)
        A.paint(A.ell(x - r * 0.3, y - r * 0.2, r * 0.5, r * 0.35), hexc('#fff8d0'))

# ---------------------------------------------------------------- Nhul: void jellyfish
def bell(A, cx, cy, rx, ry, base, alpha=0.82, eyes=True, look=0.0, eye='#fff4ff', spots=12, lid=False):
    b = hexc(base) if isinstance(base, str) else base
    m = A.ell(cx, cy, rx, ry) * (A.Y < cy + ry * 0.3)
    d = np.sqrt(((A.X - cx) / rx) ** 2 + ((A.Y - cy) / ry) ** 2)
    inner = mixc(b, hexc('#1a0030'), 0.35)
    edge = mixc(b, hexc('#fff0ff'), 0.6)
    t = np.clip(d, 0, 1) ** 2
    col = inner[None, None, :] * (1 - t[..., None]) + edge[None, None, :] * t[..., None]
    a = (m * alpha)[..., None]
    A.img = A.img * (1 - a) + col * a
    A.char = np.maximum(A.char, m)
    # scalloped rim
    pts = [(cx - rx + k * (2 * rx / 30), cy + ry * 0.3 + math.sin(k * 1.1) * 1.6) for k in range(31)]
    A.paint(A.line_mask(pts, 1.6), edge)
    A.glow(cx, cy - ry * 0.25, rx * 0.8, mixc(b, hexc('#ffffff'), 0.4), 0.35)
    for _ in range(spots):
        ang = A.rnd.uniform(math.pi * 1.05, math.pi * 1.95); r = A.rnd.uniform(0.3, 0.85)
        A.paint(A.ell(cx + math.cos(ang) * rx * r, cy + math.sin(ang) * ry * r, 1.0, 1.0), hexc('#fff0ff'))
    hl = A.mask(smooth([(cx - rx * 0.7, cy - ry * 0.35), (cx - rx * 0.4, cy - ry * 0.8), (cx - rx * 0.1, cy - ry * 0.9), (cx - rx * 0.45, cy - ry * 0.6)], n=6))
    A.paint(hl, hexc('#ffffff'), alpha=0.5)
    if eyes:
        ec = hexc(eye)
        for sx in (-1, 1):
            x, y = cx + sx * rx * 0.3 + look, cy - ry * 0.02
            if lid:
                A.paint(A.line_mask(smooth([(x - 4, y), (x, y + 2.4), (x + 4, y)], closed=False), 1.4), hexc('#3a1a6a'))
            else:
                A.glow(x, y, 10, ec, 0.4)
                A.paint(A.ell(x, y, 3, 4), ec)
                A.paint(A.ell(x + 0.6, y + 0.6, 1.6, 2.4), hexc('#2a0a4a'))
                A.paint(A.ell(x - 0.8, y - 1.6, 0.9, 0.9), hexc('#ffffff'))
    return m

def tentacles(A, cx, y0, n, length, spread, col, sway=6.0, width=2.2, phase=0.0, alpha=0.85):
    c = hexc(col) if isinstance(col, str) else col
    for k in range(n):
        x0 = cx + (k - (n - 1) / 2) * spread
        Lk = length * A.rnd.uniform(0.7, 1.1)
        ph = A.rnd.uniform(0, math.tau) + phase
        pts = [(x0 + math.sin(t * 6 + ph) * sway * t + (k - (n - 1) / 2) * t * 3, y0 + t * Lk) for t in (j / 30 for j in range(31))]
        A.paint(A.line_mask(pts, width, 0.4), c, alpha=alpha)
        for j in range(3, 31, 6):
            A.paint(A.ell(pts[j][0], pts[j][1], 0.8, 0.8), hexc('#fff0ff'))
