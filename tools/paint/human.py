"""Human figures for card portraits: head, face, hair, neck, shoulders and torso with believable proportions.

Coordinates are card pixels (512x716). A figure is placed by its head centre (hx, hy) and a scale s
(s=1: head 116 px wide, 150 px from crown to chin, which frames a waist-up portrait). The face can turn
a little (turn -1..1) so it does not look like a passport photo."""
import math
import numpy as np
from pt import *

SKINS = {
    'pale': ('#f2c9a8', '#c98a74', '#ffe4cc'),
    'warm': ('#e0a67c', '#a8634e', '#f8c9a0'),
    'tan': ('#c08058', '#7e4436', '#e0a478'),
    'brown': ('#8a5638', '#52301f', '#b07a54'),
    'deep': ('#5e3a28', '#341e16', '#8a5a40'),
}

class Figure:
    def __init__(self, cv, hx, hy, s=1.0, turn=0.0, skin='warm'):
        self.cv, self.hx, self.hy, self.s, self.turn = cv, hx, hy, s, turn
        self.skin = SKINS[skin] if isinstance(skin, str) else skin

    def P(self, x, y):
        """Point in head space: x in head-widths from the face centre line, y in head-heights from the head centre."""
        s = self.s
        # turning moves the face features toward one side and narrows the far side
        if x * self.turn > 0:
            x = x * (1 - abs(self.turn) * 0.25)
        x = x + self.turn * 0.12 * (1 - abs(y) * 0.6)
        return (self.hx + x * 116 * s, self.hy + y * 150 * s)

    # ------------------------------------------------------------ body
    def neck(self):
        cv, P = self.cv, self.P
        sk = self.skin
        pts = spline([P(-0.25, 0.3), P(-0.25, 0.52), P(-0.32, 0.72), P(0.32, 0.72), P(0.25, 0.52), P(0.25, 0.3)], closed=True, n=8)
        m = cv.mask(pts)
        cv.form(m, sk[0], round_=22 * self.s, shadow=sk[1], light=sk[2], cast=0.0, bands=(0.4, 0.75))
        # shadow under the jaw
        cv.multiply(cv.mask(ell(*P(0.0, 0.36), 50 * self.s, 22 * self.s)) * m, C('#5a3040'), 0.55)

    def torso(self, coat, coat_dark=None, coat_light=None, width=1.0, collar=True):
        """Shoulders and chest: trapezius slope from the neck, round deltoids, arms hanging out of frame."""
        cv, P, s = self.cv, self.P, self.s
        w = width
        half = [(-0.24, 0.52), (-0.52, 0.68), (-0.9 * w, 0.8), (-1.18 * w, 0.92), (-1.3 * w, 1.12), (-1.33 * w, 1.6), (-1.3 * w, 2.6)]
        left = spline([P(*q) for q in half], closed=False, n=10)
        right = spline([P(-x, y) for x, y in half], closed=False, n=10)
        m = cv.mask(left + right[::-1])
        cv.form(m, coat, shadow=coat_dark, light=coat_light, round_=80 * s, bands=(0.3, 0.66), cast=0.0)
        # the arms: a crease from the armpit down separates them from the chest
        for sgn in (-1, 1):
            arm = spline([P(sgn * 0.86, 0.9), P(sgn * 1.2, 0.93), P(sgn * 1.33, 1.2), P(sgn * 1.32, 2.6), P(sgn * 0.98, 2.6), P(sgn * 0.92, 1.4)], closed=True, n=10)
            ma = cv.mask(arm) * m
            cv.form(ma, coat, shadow=coat_dark, light=coat_light, round_=40 * s, bands=(0.3, 0.66), cast=0.35, cast_off=(-sgn * 4, 2))
        if collar:
            for sgn in (-1, 1):
                col = spline([P(sgn * 0.2, 0.42), P(sgn * 0.34, 0.5), P(sgn * 0.42, 0.72), P(sgn * 0.2, 0.8), P(sgn * 0.12, 0.62)], closed=True, n=8)
                cv.form(cv.mask(col), coat, shadow=coat_dark, light=coat_light, round_=12 * s, cast=0.4, cast_off=(-sgn * 2, 4))
        return m

    # ------------------------------------------------------------ head
    def head(self, jaw=1.0, chin=1.0):
        cv, P = self.cv, self.P
        sk = self.skin
        j = jaw
        pts = spline([P(0, -0.5), P(0.36, -0.44), P(0.5, -0.2), P(0.5, 0.02), P(0.44 * j, 0.22), P(0.3 * j, 0.36),
                      P(0.13 * chin, 0.47), P(0, 0.5), P(-0.13 * chin, 0.47), P(-0.3 * j, 0.36), P(-0.44 * j, 0.22),
                      P(-0.5, 0.02), P(-0.5, -0.2), P(-0.36, -0.44)], closed=True, n=10)
        m = cv.mask(pts)
        # ears
        for sgn in (-1, 1):
            e = spline([P(sgn * 0.47, -0.04), P(sgn * 0.58, -0.08), P(sgn * 0.6, 0.06), P(sgn * 0.53, 0.18), P(sgn * 0.46, 0.16)], closed=True, n=8)
            cv.form(cv.mask(e), sk[0], shadow=sk[1], light=sk[2], round_=8, cast=0.25, cast_off=(-sgn * 2, 2))
            cv.fill(cv.line(spline([P(sgn * 0.5, -0.02), P(sgn * 0.55, 0.04), P(sgn * 0.52, 0.12)], closed=False, n=6), 1.4, 1.0), C(sk[1]), 0.6)
        cv.form(m, sk[0], shadow=sk[1], light=sk[2], round_=46 * self.s, bands=(0.36, 0.7), cast=0.35, cast_off=(5, 8), line_w=1.4)
        self.head_m = m
        # cheek blush and eye sockets give the face its structure
        for sgn in (-1, 1):
            cv.add(cv.mask(ell(*P(sgn * 0.27, 0.16), 17 * self.s, 9 * self.s)) * m, C('#ff6a5a'), 0.08)
            cv.multiply(cv.mask(ell(*P(sgn * 0.21, -0.03), 26 * self.s, 13 * self.s)) * m, C(sk[1]), 0.22)
        return m

    def eyes(self, iris='#3a6aa8', look=(0.0, 0.0), lid=0.0, brow=0.0, lash='#2a1610', brow_col='#3a2418', size=1.0, angry=0.0):
        """Eyes with a dark upper lid line, iris gradient, pupil, two highlights; brows above."""
        cv, P, s = self.cv, self.P, self.s * size
        for sgn in (-1, 1):
            cx, cy = P(sgn * 0.2, 0.0)
            ew, eh = 15 * s, 8.5 * s
            # eye white (almond)
            alm = spline([(cx - ew, cy + 1), (cx - ew * 0.4, cy - eh), (cx + ew * 0.5, cy - eh * 0.95), (cx + ew, cy - 1 * s),
                          (cx + ew * 0.4, cy + eh * 0.7), (cx - ew * 0.45, cy + eh * 0.75)], closed=True, n=8)
            if sgn > 0:
                alm = mirror(alm, cx)
            mw = cv.mask(alm)
            cv.fill(mw, C('#f4ecea'))
            cv.multiply(cv.mask(ell(cx, cy - eh * 0.6, ew, eh * 0.6)) * mw, C('#b8a0b0'), 0.6)
            # iris + pupil
            ix, iy = cx + look[0] * ew * 0.35, cy + look[1] * eh * 0.3 + 0.5 * s
            mi = cv.mask(ell(ix, iy, 7.6 * s, 8.4 * s)) * mw
            cv.fill(mi, C(iris))
            cv.fill(cv.mask(ell(ix, iy + 2.2 * s, 6.4 * s, 5.0 * s)) * mi, np.minimum(1, C(iris) * 1.45 + 0.08), 0.8)
            cv.fill(cv.mask(ell(ix, iy - 3.5 * s, 7.6 * s, 4.0 * s)) * mi, C(iris) * 0.45, 0.8)
            cv.fill(cv.mask(ell(ix, iy, 3.2 * s, 3.6 * s)) * mi, C('#0a0608'))
            cv.fill(cv.mask(ell(ix - 2.6 * s, iy - 2.8 * s, 2.0 * s, 1.8 * s)) * mw, C('#ffffff'))
            cv.fill(cv.mask(ell(ix + 2.4 * s, iy + 2.6 * s, 1.0 * s, 0.9 * s)) * mw, C('#ffffff'), 0.8)
            # lid (sleepy/narrow eyes cover the top)
            if lid > 0:
                cv.fill(cv.mask(ell(cx, cy - eh * (1.4 - lid), ew * 1.15, eh)) * cv.mask(ell(cx, cy, ew * 1.2, eh * 1.6)), C(self.skin[0]) * 0.92)
            # upper lash line, thick and tapering outward
            top = spline([(cx - ew * 1.05, cy + 1.5 * s), (cx - ew * 0.4, cy - eh * (1.0 - lid * 0.8)), (cx + ew * 0.5, cy - eh * (0.95 - lid * 0.8)), (cx + ew * 1.15, cy - 1.5 * s)], closed=False, n=8)
            if sgn > 0:
                top = mirror(top, cx)
            cv.fill(cv.line(top, 2.8 * s, 1.4 * s), C(lash))
            low = [(cx - ew * 0.6, cy + eh * 0.78), (cx + ew * 0.7, cy + eh * 0.5)]
            if sgn > 0:
                low = mirror(low, cx)
            cv.fill(cv.line(low, 0.9 * s, 0.5 * s), C(self.skin[1]), 0.7)
            # brow
            by = cy - eh - 10 * s - brow * 4 * s
            bp = [(cx - ew * 1.1, by + 3 * s + angry * 4 * s), (cx - ew * 0.2, by - 2.5 * s + angry * 1 * s), (cx + ew * 1.05, by + 1 * s - angry * 3 * s)]
            if sgn > 0:
                bp = mirror(bp, cx)
            cv.fill(cv.line(spline(bp, closed=False, n=8), 5.4 * s, 2.6 * s), C(brow_col) * 0.6)
            cv.fill(cv.line(spline(bp, closed=False, n=8), 4.2 * s, 1.8 * s), C(brow_col))

    def nose(self, size=1.0):
        cv, P, s = self.cv, self.P, self.s * size
        tip = P(0.02, 0.2)
        sk = self.skin
        far = 1 if self.turn <= 0 else -1
        # bridge light, shadow along the far side, the tip and nostrils
        cv.fill(cv.line(spline([P(-0.02, -0.02), P(-0.01, 0.1), P(0.0, 0.17)], closed=False, n=6), 3.0 * s, 4.0 * s), C(sk[2]), 0.45)
        side = spline([P(far * 0.05, -0.02), P(far * 0.08, 0.1), P(far * 0.11, 0.2), P(far * 0.06, 0.245)], closed=False, n=6)
        cv.fill(cv.line(side, 3.0 * s, 1.6 * s), C(sk[1]), 0.55)
        cv.fill(cv.mask(ell(tip[0], tip[1] + 1 * s, 9 * s, 7 * s)), C(sk[2]), 0.25)
        cv.fill(cv.mask(ell(tip[0] - 7 * s, tip[1] + 4 * s, 3.6 * s, 2.0 * s)), C(sk[1]) * 0.85, 0.6)
        cv.fill(cv.mask(ell(tip[0] + 7 * s, tip[1] + 4 * s, 3.6 * s, 2.0 * s)), C(sk[1]) * 0.85, 0.6)
        cv.fill(cv.line(spline([P(-0.1, 0.25), P(0.0, 0.27), P(0.1, 0.25)], closed=False, n=5), 1.6 * s, 1.2 * s), C(sk[1]), 0.5)

    def planes(self):
        """Painted face planes: the far cheek in shadow, cheekbone shadow, jaw line, temple shade."""
        cv, P, s = self.cv, self.P, self.s
        m = self.head_m
        sk = self.skin
        far = 1 if self.turn <= 0 else -1
        cv.multiply(cv.mask(spline([P(far * 0.3, -0.3), P(far * 0.52, -0.1), P(far * 0.48, 0.25), P(far * 0.22, 0.48), P(far * 0.3, 0.2), P(far * 0.36, -0.05)], closed=True, n=8)) * m, C(sk[1]), 0.35)
        for sgn in (-1, 1):
            cv.multiply(cv.mask(ell(*P(sgn * 0.33, 0.2), 16 * s, 7 * s, rot=-sgn * 0.5)) * m, C(sk[1]), 0.25)
        cv.multiply(cv.mask(ell(*P(0.0, 0.42), 34 * s, 9 * s)) * m, C(sk[1]), 0.3)

    def mouth(self, smile=0.3, open_=0.0, lip='#b85a5a', width=1.0):
        cv, P, s = self.cv, self.P, self.s
        mx, my = P(0.0, 0.335)
        w = 22 * s * width
        c = smile * 6 * s
        line = spline([(mx - w, my - c), (mx - w * 0.4, my + 1 * s), (mx, my + 1.5 * s), (mx + w * 0.4, my + 1 * s), (mx + w, my - c)], closed=False, n=8)
        if open_ > 0:
            m = cv.mask(line + [(mx + w * 0.5, my + open_ * 10 * s), (mx - w * 0.5, my + open_ * 10 * s)])
            cv.fill(m, C('#3a1418'))
            cv.fill(cv.mask(ell(mx, my + 1 * s, w * 0.6, 3 * s)) * m, C('#f4ecea'))
        cv.fill(cv.line(line, 2.4 * s, 2.0 * s), C(self.skin[1]) * 0.6)
        cv.fill(cv.mask(ell(mx, my + 7 * s, w * 0.55, 3.2 * s)), C(lip), 0.35)
        cv.fill(cv.mask(ell(mx, my + 7.5 * s, w * 0.3, 1.6 * s)), C(self.skin[2]), 0.4)

    def shirt_collar(self, col='#eee8e0', dark='#9a90a8'):
        cv, P, s = self.cv, self.P, self.s
        for sgn in (-1, 1):
            c = spline([P(sgn * 0.02, 0.62), P(sgn * 0.27, 0.44), P(sgn * 0.33, 0.58), P(sgn * 0.26, 0.76)], closed=True, n=8)
            cv.form(cv.mask(c), col, shadow=dark, round_=8 * s, cast=0.4, cast_off=(-sgn * 2, 3))

    def hair(self, style, col, dark=None, light=None):
        """Hair as big shapes plus strand strokes. Styles: short, swept, long, bun, spiky, bald, cap."""
        cv, P, s = self.cv, self.P, self.s
        base = C(col)
        dark = C(dark) if dark else base * 0.45
        light = C(light) if light else np.minimum(1, base * 1.5 + 0.1)
        if style == 'short':
            pts = spline([P(-0.53, 0.02), P(-0.56, -0.3), P(-0.38, -0.56), P(0, -0.64), P(0.38, -0.57), P(0.56, -0.3), P(0.53, 0.0),
                          P(0.46, -0.18), P(0.25, -0.3), P(0.0, -0.33), P(-0.28, -0.28), P(-0.46, -0.16)], closed=True, n=10)
        elif style == 'swept':
            pts = spline([P(-0.54, 0.06), P(-0.6, -0.32), P(-0.4, -0.6), P(0.05, -0.68), P(0.45, -0.58), P(0.6, -0.3), P(0.55, 0.05),
                          P(0.47, -0.14), P(0.32, -0.26), P(0.05, -0.34), P(-0.18, -0.24), P(-0.36, -0.36), P(-0.47, -0.12)], closed=True, n=10)
        elif style == 'long':
            pts = spline([P(-0.56, 0.75), P(-0.66, 0.1), P(-0.58, -0.4), P(-0.3, -0.62), P(0.1, -0.66), P(0.48, -0.5), P(0.64, -0.1),
                          P(0.62, 0.75), P(0.46, 0.7), P(0.48, 0.0), P(0.36, -0.28), P(0.05, -0.36), P(-0.32, -0.24), P(-0.48, 0.0), P(-0.44, 0.7)], closed=True, n=10)
        elif style == 'spiky':
            pts = [P(-0.55, 0.02), P(-0.74, -0.34), P(-0.5, -0.4), P(-0.62, -0.72), P(-0.3, -0.6), P(-0.2, -0.92), P(0.02, -0.66),
                   P(0.22, -0.95), P(0.3, -0.62), P(0.62, -0.78), P(0.52, -0.42), P(0.76, -0.3), P(0.54, 0.02), P(0.44, -0.2),
                   P(0.2, -0.3), P(0.06, -0.22), P(-0.14, -0.32), P(-0.36, -0.22), P(-0.46, -0.12)]
        elif style == 'bun':
            cv.form(cv.mask(ell(*P(0.0, -0.66), 34 * s, 26 * s)), base, shadow=dark, light=light, round_=20 * s, cast=0.3)
            pts = spline([P(-0.53, 0.02), P(-0.55, -0.32), P(-0.34, -0.56), P(0, -0.6), P(0.34, -0.56), P(0.55, -0.32), P(0.53, 0.02),
                          P(0.45, -0.22), P(0.2, -0.38), P(-0.2, -0.38), P(-0.45, -0.22)], closed=True, n=10)
        else:
            return
        m = cv.mask(pts)
        cv.form(m, base, shadow=dark, light=light, round_=34 * s, bands=(0.35, 0.72), cast=0.5, cast_off=(4, 7))
        cv.strokes(m, 70, dark, length=(10 * s, 28 * s), w=(0.8, 1.6), ang=(-0.35, 0.35), a=0.35)
        cv.strokes(m * cv.mask(ell(*P(-0.2, -0.42), 50 * s, 26 * s)), 26, light, length=(8 * s, 20 * s), w=(0.8, 1.4), ang=(-0.5, 0.3), a=0.5)
        return m

    def beard(self, col, light=None, full=True):
        cv, P, s = self.cv, self.P, self.s
        base = C(col)
        light = C(light) if light else np.minimum(1, base * 1.2 + 0.08)
        pts = spline([P(-0.48, 0.05), P(-0.47, 0.26), P(-0.3, 0.5), P(-0.1, 0.64), P(0.0, 0.67), P(0.1, 0.64), P(0.3, 0.5), P(0.47, 0.26), P(0.48, 0.05),
                      P(0.4, 0.2), P(0.24, 0.3), P(0.12, 0.27), P(0.0, 0.29), P(-0.12, 0.27), P(-0.24, 0.3), P(-0.4, 0.2)], closed=True, n=10)
        m = cv.mask(pts)
        cv.form(m, base, shadow=base * 0.55, light=light, round_=26 * s, bands=(0.34, 0.68), cast=0.35, cast_off=(3, 6))
        cv.strokes(m, 160, base * 0.6, length=(6 * s, 14 * s), w=(0.7, 1.2), ang=(-0.3, 0.3), a=0.4)
        cv.strokes(m, 90, light, length=(5 * s, 12 * s), w=(0.6, 1.0), ang=(-0.3, 0.3), a=0.45)
        # moustache
        for sgn in (-1, 1):
            mu = spline([P(sgn * 0.02, 0.26), P(sgn * 0.16, 0.24), P(sgn * 0.28, 0.32), P(sgn * 0.3, 0.37), P(sgn * 0.16, 0.31), P(sgn * 0.03, 0.31)], closed=True, n=8)
            cv.form(cv.mask(mu), base, shadow=base * 0.6, light=light, round_=8 * s, cast=0.4, cast_off=(1, 3))
        return m
