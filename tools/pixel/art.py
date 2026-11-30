"""Shading tools on top of px.Canvas: lit volumes, rim light, skies and sparkles shared by every card."""
import math, random
from px import *

def _norm(v):
    l = math.sqrt(sum(a * a for a in v)) or 1.0
    return tuple(a / l for a in v)

def _pick(ramp, lit, x, y, band=0.18):
    """Map light (-1..1) to a ramp colour; a thin dithered band between steps keeps it pixel-art."""
    f = (lit * 0.5 + 0.5) * (len(ramp) - 1)
    i = int(f)
    fr = f - i
    th = (BAYER[y % 4][x % 4] + 0.5) / 16.0
    if fr > 1 - band and th < (fr - (1 - band)) / band:
        i += 1
    return ramp[max(0, min(len(ramp) - 1, i))]

def ball(C, cx, cy, rx, ry, ramp, L=(0.6, -0.5, 0.6), layer=0, cond=None, band=0.18):
    """A shaded ellipsoid lit from L (x right, y down, z towards the viewer)."""
    L = _norm(L)
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            dx = (x + 0.5 - cx) / rx; dy = (y + 0.5 - cy) / ry
            d2 = dx * dx + dy * dy
            if d2 <= 1 and (cond is None or cond(x, y, dx, dy)):
                nz = math.sqrt(1 - d2)
                lit = dx * L[0] + dy * L[1] + nz * L[2]
                C.set(x, y, _pick(ramp, lit, x, y, band), layer)

def capsule(C, x0, y0, x1, y1, r0, r1, ramp, L=(0.6, -0.5, 0.6), layer=0, cond=None):
    """A shaded tapered cylinder (arms, legs, tentacles, staffs)."""
    L = _norm(L)
    vx, vy = x1 - x0, y1 - y0
    ln2 = vx * vx + vy * vy or 1
    rmax = max(r0, r1)
    for y in range(int(min(y0, y1) - rmax) - 1, int(max(y0, y1) + rmax) + 2):
        for x in range(int(min(x0, x1) - rmax) - 1, int(max(x0, x1) + rmax) + 2):
            px_, py_ = x + 0.5, y + 0.5
            t = max(0, min(1, ((px_ - x0) * vx + (py_ - y0) * vy) / ln2))
            qx, qy = x0 + vx * t, y0 + vy * t
            r = r0 + (r1 - r0) * t
            dx, dy = (px_ - qx) / r, (py_ - qy) / r
            d2 = dx * dx + dy * dy
            if d2 <= 1 and (cond is None or cond(x, y)):
                nz = math.sqrt(1 - d2)
                lit = dx * L[0] + dy * L[1] + nz * L[2]
                C.set(x, y, _pick(ramp, lit, x, y), layer)

def shade_poly(C, pts, ramp, L=(0.6, -0.5, 0.6), layer=0, bulge=0.6):
    """A flat-ish shape shaded as a soft pillow: centre faces the viewer, edges turn away."""
    L = _norm(L)
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    cx = sum(xs) / len(xs); cy = sum(ys) / len(ys)
    hw = (max(xs) - min(xs)) / 2 or 1; hh = (max(ys) - min(ys)) / 2 or 1
    from px import _inside
    for y in range(int(min(ys)), int(max(ys)) + 1):
        for x in range(int(min(xs)), int(max(xs)) + 1):
            if _inside(x + 0.5, y + 0.5, pts):
                dx = (x + 0.5 - cx) / hw * bulge; dy = (y + 0.5 - cy) / hh * bulge
                d2 = min(0.99, dx * dx + dy * dy)
                nz = math.sqrt(1 - d2)
                lit = dx * L[0] + dy * L[1] + nz * L[2]
                C.set(x, y, _pick(ramp, lit, x, y), layer)

def rim(C, layer, dx, dy, col, k=0.6, width=1):
    """Light the edge of a layer that faces (dx, dy)."""
    pts = []
    for y in range(C.h):
        for x in range(C.w):
            if C.mask[y][x] != layer:
                continue
            nx, ny = x + dx * width, y + dy * width
            if not (0 <= nx < C.w and 0 <= ny < C.h) or C.mask[ny][nx] != layer:
                pts.append((x, y))
    for x, y in pts:
        C.px[y][x] = mix(C.px[y][x], col, k)

def ramp(*hexes):
    return [hexc(h) for h in hexes]

def sparkles(C, n, area, cols, seed=1, only_bg=True, cross=0.15):
    rnd = random.Random(seed)
    x0, y0, x1, y1 = area
    for _ in range(n):
        x = rnd.randint(x0, x1); y = rnd.randint(y0, y1)
        if only_bg and 0 <= y < C.h and 0 <= x < C.w and C.mask[y][x]:
            continue
        c = rnd.choice(cols)
        C.set(x, y, c)
        if rnd.random() < cross:
            for ddx, ddy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                xx, yy = x + ddx, y + ddy
                if 0 <= xx < C.w and 0 <= yy < C.h and not C.mask[yy][xx]:
                    C.px[yy][xx] = mix(C.px[yy][xx], c, 0.5)

def eyes(C, x, y, iris, layer, look=1, size=2, white=(240, 232, 226)):
    """A small expressive eye: white, iris, pupil and a catch-light."""
    C.rect(x - size, y, x + size, y + 1, white, layer)
    C.rect(x + look - 1, y, x + look, y + 1, iris, layer)
    C.set(x + look, y, (10, 8, 18), layer)
    C.set(x + look - 1, y, mix(iris, (255, 255, 255), 0.6), layer)

def finish(C, layers=(1, 2, 3), rim_dir=None, rim_col=None, rim_k=0.55, out_dark=(8, 4, 16), out_k=0.72):
    for l in layers:
        if rim_dir and rim_col:
            rim(C, l, rim_dir[0], rim_dir[1], rim_col, rim_k)
    for l in layers:
        C.outline(l, lambda c: mix(c, out_dark, out_k))

def vignette(C, k=0.35):
    for y in range(C.h):
        for x in range(C.w):
            dx = (x - C.w / 2) / (C.w / 2); dy = (y - C.h / 2) / (C.h / 2)
            d = (dx * dx + dy * dy) ** 0.5
            if d > 0.8:
                th = (BAYER[y % 4][x % 4] + 0.5) / 16.0
                if (d - 0.8) * 2.5 * k > th * 0.6:
                    C.px[y][x] = mix(C.px[y][x], (6, 3, 12), min(0.6, (d - 0.8) * k * 2))

def save(C, path):
    C.image(4).save(path)
