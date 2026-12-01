"""A posable 2D skeleton for card illustrations: every character can take any pose (running, kneeling, swinging,
seen from behind...). A pose is a dict of joint positions in card pixels; limbs are tapered capsules with volume,
drawn far-side first so the near arm and leg overlap correctly.

Joints: head, neck, chest, pelvis, sh_l/sh_r (shoulders), el_l/el_r, wr_l/wr_r, hip_l/hip_r, kn_l/kn_r, an_l/an_r.
'_l' is the character's left (screen right when facing us)."""
import math
import numpy as np
from pt import *

def capsule(p0, p1, r0, r1, n=10):
    """Tapered limb outline between two joints."""
    (x0, y0), (x1, y1) = p0, p1
    a = math.atan2(y1 - y0, x1 - x0)
    nx, ny = -math.sin(a), math.cos(a)
    pts = []
    for k in range(n + 1):
        t = math.pi / 2 + math.pi * k / n
        pts.append((x0 + math.cos(a + t) * r0, y0 + math.sin(a + t) * r0))
    for k in range(n + 1):
        t = -math.pi / 2 + math.pi * k / n
        pts.append((x1 + math.cos(a + t) * r1, y1 + math.sin(a + t) * r1))
    return pts

def bulge(p0, p1, r0, rmid, r1, n=8):
    """A limb with a muscle bulge in the middle (forearm, calf, thigh)."""
    (x0, y0), (x1, y1) = p0, p1
    a = math.atan2(y1 - y0, x1 - x0)
    nx, ny = -math.sin(a), math.cos(a)
    L = math.hypot(x1 - x0, y1 - y0)
    side1, side2 = [], []
    for k in range(n + 1):
        t = k / n
        r = r0 * (1 - t) ** 2 + 2 * rmid * t * (1 - t) + r1 * t * t
        cx, cy = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        side1.append((cx + nx * r, cy + ny * r))
        side2.append((cx - nx * r, cy - ny * r))
    cap0 = [(x0 - math.cos(a) * r0 * 0.7, y0 - math.sin(a) * r0 * 0.7)]
    cap1 = [(x1 + math.cos(a) * r1 * 0.7, y1 + math.sin(a) * r1 * 0.7)]
    return spline(cap0 + side1 + cap1 + side2[::-1], closed=True, n=3)

def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)

class Rig:
    """Draws a body from a pose. mat: dict of part -> (base, shadow, light) colours; widths scale the build."""
    def __init__(self, cv, pose, s=1.0, mat=None, build=1.0):
        self.cv, self.j, self.s, self.build = cv, pose, s, build
        self.mat = mat or {}

    def col(self, part):
        m = self.mat.get(part) or self.mat.get('skin') or ('#e0a67c', '#a8634e', '#f8c9a0')
        return m

    def _seg(self, a, b, r0, r1, mid=None):
        j, s = self.j, self.s * self.build
        pts = bulge(j[a], j[b], r0 * s, (mid or (r0 + r1) / 2 * 1.08) * s, r1 * s) if mid else capsule(j[a], j[b], r0 * s, r1 * s)
        return self.cv.mask(pts)

    def limb(self, a, b, r0, r1, part, mid=None, rnd=None, cast=0.35, gloss=0.0, line=None):
        if a not in self.j or b not in self.j:
            return
        base, sh, li = self.col(part)
        self.cv.form(self._seg(a, b, r0, r1, mid), base, shadow=sh, light=li, round_=(rnd or r0 * 0.9) * self.s, cast=cast, cast_off=(4, 6), gloss=gloss, line=line)

    def chain(self, segs, part, rnd, cast=0.35, joint=None):
        """Several segments painted as ONE continuous shape (upper arm + elbow + forearm), so a limb
        bends smoothly instead of looking like separate puppet pieces."""
        m = None
        for (a, b, r0, r1, mid) in segs:
            mm = self._seg(a, b, r0, r1, mid)
            m = mm if m is None else np.maximum(m, mm)
        if joint:
            jx, jy = self.j[joint[0]]
            m = np.maximum(m, self.cv.mask(ell(jx, jy, joint[1] * self.s * self.build, joint[1] * self.s * self.build)))
        base, sh, li = self.col(part)
        self.cv.form(m, base, shadow=sh, light=li, round_=rnd * self.s, cast=cast, cast_off=(4, 6))
        return m

    def arm(self, side, upper=20, fore=16, wrist=10, part='sleeve', fore_part=None):
        if fore_part and fore_part != part:
            self.limb('sh_' + side, 'el_' + side, upper, upper * 0.82, part, mid=upper * 1.05)
            self.limb('el_' + side, 'wr_' + side, upper * 0.8, wrist, fore_part, mid=fore)
            return
        return self.chain([('sh_' + side, 'el_' + side, upper, upper * 0.8, upper * 1.06),
                           ('el_' + side, 'wr_' + side, upper * 0.78, wrist, fore)], part, rnd=upper * 0.95, joint=('el_' + side, upper * 0.8))

    def leg(self, side, thigh=30, calf=22, ankle=12, part='pants', boot=None):
        self.chain([('hip_' + side, 'kn_' + side, thigh, thigh * 0.7, thigh * 1.05),
                    ('kn_' + side, 'an_' + side, thigh * 0.68, ankle, calf)], part, rnd=thigh * 0.95, joint=('kn_' + side, thigh * 0.68))
        if boot and 'an_' + side in self.j:
            ax, ay = self.j['an_' + side]
            kx, ky = self.j['kn_' + side]
            d = 1 if ax >= kx else -1
            sc = self.s
            foot = spline([(ax - 14 * sc, ay - 26 * sc), (ax + 12 * sc, ay - 26 * sc), (ax + d * 34 * sc, ay + 4 * sc), (ax + d * 34 * sc, ay + 14 * sc), (ax - 16 * sc, ay + 14 * sc)], closed=True, n=6)
            base, sh, li = self.col(boot)
            self.cv.form(self.cv.mask(foot), base, shadow=sh, light=li, round_=10 * sc, cast=0.4)

    def torso(self, part='shirt', w_sh=1.0, w_waist=0.8, w_hip=0.9):
        """Chest from the shoulders to the pelvis: follows the spine, so it leans and twists with the pose."""
        j, s = self.j, self.s * self.build
        sl, sr, pel = j['sh_l'], j['sh_r'], j['pelvis']
        hl, hr = j.get('hip_l', (pel[0] + 30 * s, pel[1])), j.get('hip_r', (pel[0] - 30 * s, pel[1]))
        ch = j['chest']
        wl = lerp(sl, hl, 0.62)
        wr = lerp(sr, hr, 0.62)
        cx = (wl[0] + wr[0]) / 2
        wl = (cx + (wl[0] - cx) * w_waist, wl[1])
        wr = (cx + (wr[0] - cx) * w_waist, wr[1])
        pts = spline([j['neck'], (sl[0] + (sl[0] - ch[0]) * 0.08, sl[1] - 4 * s), lerp(sl, wl, 0.4), wl, (pel[0] + (hl[0] - pel[0]) * 1.3 * w_hip, hl[1] + 10 * s),
                      (pel[0] + (hr[0] - pel[0]) * 1.3 * w_hip, hr[1] + 10 * s), wr, lerp(sr, wr, 0.4), (sr[0] + (sr[0] - ch[0]) * 0.08, sr[1] - 4 * s)], closed=True, n=8)
        base, sh, li = self.col(part)
        self.cv.form(self.cv.mask(pts), base, shadow=sh, light=li, round_=60 * s, cast=0.4, cast_off=(5, 7))
        return pts

    def hand(self, side, part='skin', open_=False, size=1.0, ang=None):
        """A hand at the wrist: a mitten with a thumb, or open with spread fingers; pointing along the forearm."""
        j, s = self.j, self.s * size
        w, e = j['wr_' + side], j['el_' + side]
        a = math.atan2(w[1] - e[1], w[0] - e[0]) if ang is None else ang
        ca, sa = math.cos(a), math.sin(a)
        def T(u, v):
            return (w[0] + (u * ca - v * sa) * s, w[1] + (u * sa + v * ca) * s)
        base, sh, li = self.col(part)
        if open_:
            palm = spline([T(0, -11), T(20, -12), T(24, 0), T(20, 12), T(0, 11)], closed=True, n=6)
            self.cv.form(self.cv.mask(palm), base, shadow=sh, light=li, round_=9 * s, cast=0.3)
            for k, (dv, L) in enumerate(((-9, 20), (-3, 24), (3, 23), (9, 19))):
                self.cv.form(self.cv.mask(capsule(T(20, dv), T(20 + L, dv * 1.4), 3.6 * s, 2.8 * s)), base, shadow=sh, light=li, round_=3 * s, cast=0.25, line_w=1.0)
            self.cv.form(self.cv.mask(capsule(T(4, -10), T(16, -24), 4.2 * s, 3.2 * s)), base, shadow=sh, light=li, round_=3 * s, cast=0.25, line_w=1.0)
        else:
            fist = spline([T(-2, -12), T(18, -14), T(28, -6), T(28, 8), T(18, 13), T(-2, 12)], closed=True, n=6)
            self.cv.form(self.cv.mask(fist), base, shadow=sh, light=li, round_=10 * s, cast=0.3)
            for k in range(3):
                self.cv.fill(self.cv.line([T(18, -8 + k * 7), T(27, -8 + k * 7)], 1.1 * s), np.asarray(C(sh) if isinstance(sh, str) else sh), 0.6)
            self.cv.form(self.cv.mask(capsule(T(4, -12), T(16, -4), 5 * s, 4 * s)), base, shadow=sh, light=li, round_=4 * s, cast=0.3, line_w=1.0)
        return T(22, 0)
