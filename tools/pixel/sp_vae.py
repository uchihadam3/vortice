"""Vael look: translucent faceted crystal, inner light, sharp highlights."""
from art import *
from px import _inside

def glass(C, pts, col, alpha, layer, edge=None):
    """A translucent facet: mixes its colour over what is behind it."""
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        for x in range(int(min(xs)), int(max(xs)) + 1):
            if 0 <= x < C.w and 0 <= y < C.h and _inside(x + 0.5, y + 0.5, pts):
                C.px[y][x] = mix(C.px[y][x], col, alpha)
                C.mask[y][x] = layer
    if edge:
        for i in range(len(pts)):
            a, b = pts[i], pts[(i + 1) % len(pts)]
            C.line(a[0], a[1], b[0], b[1], edge, layer)

def crystal_head(C, cx, cy, s, ramp_, layer, eye=(220, 255, 255), look=0):
    """A long faceted head: three tones by facet, glowing eye slits."""
    top = (cx, cy - 18 * s); l = (cx - 11 * s, cy - 2 * s); r = (cx + 11 * s, cy - 2 * s)
    jl = (cx - 7 * s, cy + 11 * s); jr = (cx + 7 * s, cy + 11 * s); chin = (cx, cy + 16 * s)
    mid = (cx + 1 * s, cy - 1 * s)
    glass(C, [top, l, mid], ramp_[2], 0.85, layer)
    glass(C, [top, mid, r], ramp_[4], 0.85, layer)
    glass(C, [l, jl, chin, mid], ramp_[1], 0.85, layer)
    glass(C, [mid, chin, jr, r], ramp_[3], 0.85, layer)
    for a, b in ((top, mid), (mid, chin), (l, mid), (mid, r)):
        C.line(a[0], a[1], b[0], b[1], mix(ramp_[4], (255, 255, 255), 0.5), layer)
    for a, b in ((top, l), (l, jl), (jl, chin), (chin, jr), (jr, r), (r, top)):
        C.line(a[0], a[1], b[0], b[1], ramp_[0], layer)
    for ex in (-1, 1):
        x0 = cx + ex * 5 * s + look
        C.line(x0 - 2 * s, cy + 1 * s, x0 + 2 * s, cy + 2 * s * (-ex * 0.2), eye, layer)
        C.glow(x0, cy + 1 * s, 5 * s, eye, 0.35)
    C.set(cx, cy - 12 * s, (255, 255, 255), layer)
