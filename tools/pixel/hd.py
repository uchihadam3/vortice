"""HD pixel-art painter for Vórtice cards (v2).

Shapes are drawn as smooth vector paths at 4x supersampling, shaded with offset-mask cel shading
(the shadow is the part of a shape not covered by the same shape pushed towards the light), then
reduced to 256x358 with a limited palette and a 1px coloured outline, so curves stay clean but
the result is real pixel art. The card face shows it scaled x2 (512x716)."""
import math, random
import numpy as np
from PIL import Image, ImageDraw

W, H = 256, 358
SS = 4

def hexc(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255.0

def mixc(a, b, t):
    return a * (1 - t) + b * t

# ---------------------------------------------------------------- geometry
def bez(p0, p1, p2, p3, n=24):
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        out.append((u ** 3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t ** 3 * p3[0],
                    u ** 3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t ** 3 * p3[1]))
    return out

def path(*segs):
    """Join points and bezier segments: a segment is a point (x, y) or a 4-tuple of control points."""
    pts = []
    for s in segs:
        if len(s) == 4 and isinstance(s[0], (tuple, list)):
            b = bez(*s)
            pts.extend(b if not pts else b[1:])
        else:
            pts.append(tuple(s))
    return pts

def smooth(pts, closed=True, n=10, k=0.5):
    """Catmull-Rom through points: an easy way to draw organic shapes."""
    out = []
    m = len(pts)
    rng = range(m) if closed else range(m - 1)
    for i in rng:
        p0 = pts[(i - 1) % m] if closed or i > 0 else pts[0]
        p1 = pts[i]
        p2 = pts[(i + 1) % m]
        p3 = pts[(i + 2) % m] if closed or i + 2 < m else pts[-1]
        for j in range(n):
            t = j / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[a]) + (-p0[a] + p2[a]) * t + (2 * p0[a] - 5 * p1[a] + 4 * p2[a] - p3[a]) * t2 + (-p0[a] + 3 * p1[a] - 3 * p2[a] + p3[a]) * t3) for a in (0, 1)))
    if not closed:
        out.append(pts[-1])
    return out

def ellipse_pts(cx, cy, rx, ry, rot=0.0, n=72):
    c, s = math.cos(rot), math.sin(rot)
    return [(cx + math.cos(a) * rx * c - math.sin(a) * ry * s, cy + math.cos(a) * rx * s + math.sin(a) * ry * c)
            for a in (i / n * math.tau for i in range(n))]

def stroke_pts(line, w0, w1=None, cap=True):
    """Polygon around a polyline whose width goes from w0 to w1 (limbs, tentacles, hair, cloth folds)."""
    w1 = w0 if w1 is None else w1
    n = len(line)
    L, R = [], []
    for i, p in enumerate(line):
        a = line[max(0, i - 1)]; b = line[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        l = math.hypot(dx, dy) or 1
        nx, ny = -dy / l, dx / l
        w = (w0 + (w1 - w0) * i / max(1, n - 1)) / 2
        L.append((p[0] + nx * w, p[1] + ny * w)); R.append((p[0] - nx * w, p[1] - ny * w))
    return L + R[::-1]

# ---------------------------------------------------------------- canvas
class Art:
    def __init__(self, seed=1):
        self.img = np.zeros((H * SS, W * SS, 3), np.float32)
        self.char = np.zeros((H * SS, W * SS), np.float32)   # 1 where the character is (outlined)
        self.rnd = random.Random(seed)
        ys, xs = np.mgrid[0:H * SS, 0:W * SS]
        self.X = (xs + 0.5) / SS
        self.Y = (ys + 0.5) / SS

    def mask(self, pts):
        im = Image.new('L', (W * SS, H * SS), 0)
        ImageDraw.Draw(im).polygon([(x * SS, y * SS) for x, y in pts], fill=255)
        return np.asarray(im).astype(np.float32) / 255.0

    def ell(self, cx, cy, rx, ry, rot=0.0):
        return self.mask(ellipse_pts(cx, cy, rx, ry, rot))

    def line_mask(self, line, w0, w1=None):
        m = self.mask(stroke_pts(line, w0, w1))
        # round caps
        w1 = w0 if w1 is None else w1
        m = np.maximum(m, self.ell(line[0][0], line[0][1], w0 / 2, w0 / 2))
        m = np.maximum(m, self.ell(line[-1][0], line[-1][1], w1 / 2, w1 / 2))
        return m

    @staticmethod
    def shift(m, dx, dy):
        dx = int(round(dx * SS)); dy = int(round(dy * SS))
        out = np.zeros_like(m)
        h, w = m.shape
        ys = slice(max(0, dy), h + min(0, dy)); yd = slice(max(0, -dy), h + min(0, -dy))
        xs = slice(max(0, dx), w + min(0, dx)); xd = slice(max(0, -dx), w + min(0, -dx))
        out[ys, xs] = m[yd, xd]
        return out

    def paint(self, m, col, char=False, alpha=1.0):
        a = (m * alpha)[..., None]
        self.img = self.img * (1 - a) + np.asarray(col, np.float32) * a
        if char:
            self.char = np.maximum(self.char, m * (1 if alpha > 0.5 else 0))

    def shade(self, m, base, shadow, light=None, L=(-1, -1), s=5.0, h=2.5, char=True, deep=None, ds=11.0, clip=None):
        """Cel-shade a shape: base, a shadow crescent away from the light, a lit edge towards it."""
        if clip is not None:
            m = m * clip
        self.paint(m, base, char)
        sh = m * (1 - self.shift(m, L[0] * s, L[1] * s))
        self.paint(sh, shadow, False)
        if deep is not None:
            dsh = m * (1 - self.shift(m, L[0] * ds, L[1] * ds))
            self.paint(dsh, deep, False)
        if light is not None:
            hl = m * (1 - self.shift(m, -L[0] * h, -L[1] * h))
            self.paint(hl, light, False)
        return m

    def vgrad(self, stops, y0=0, y1=H):
        t = np.clip((self.Y - y0) / max(1, (y1 - y0)), 0, 1)
        f = t * (len(stops) - 1)
        i = np.clip(f.astype(int), 0, len(stops) - 2)
        fr = (f - i)[..., None]
        S = np.stack([hexc(c) if isinstance(c, str) else c for c in stops])
        col = S[i] * (1 - fr) + S[i + 1] * fr
        sel = ((self.Y >= y0) & (self.Y < y1))[..., None]
        self.img = np.where(sel, col, self.img)

    def rgrad(self, cx, cy, r, inner, outer, m=None):
        t = np.clip(np.sqrt((self.X - cx) ** 2 + (self.Y - cy) ** 2) / r, 0, 1)[..., None]
        col = inner * (1 - t) + outer * t
        if m is None:
            self.img = col
        else:
            a = m[..., None]
            self.img = self.img * (1 - a) + col * a

    def glow(self, cx, cy, r, col, k=0.6):
        d = np.sqrt((self.X - cx) ** 2 + (self.Y - cy) ** 2) / r
        g = np.clip(1 - d, 0, 1) ** 2 * k
        self.img = self.img + np.asarray(col, np.float32) * g[..., None]

    def glow_mask(self, m, r, col, k=0.6):
        b = _blur(m, int(r * SS))
        self.img = self.img + np.asarray(col, np.float32) * (b * k)[..., None]

    def dots(self, n, area, cols, r=(0.5, 1.2), only_bg=True, cross=0.2):
        x0, y0, x1, y1 = area
        for _ in range(n):
            x = self.rnd.uniform(x0, x1); y = self.rnd.uniform(y0, y1)
            if only_bg and self.char[min(H * SS - 1, int(y * SS)), min(W * SS - 1, int(x * SS))] > 0.5:
                continue
            c = self.rnd.choice(cols)
            rr = self.rnd.uniform(*r)
            self.paint(self.ell(x, y, rr, rr), hexc(c) if isinstance(c, str) else c)
            if self.rnd.random() < cross:
                self.paint(self.line_mask([(x - rr * 3, y), (x + rr * 3, y)], 0.5), hexc(c) if isinstance(c, str) else c)
                self.paint(self.line_mask([(x, y - rr * 3), (x, y + rr * 3)], 0.5), hexc(c) if isinstance(c, str) else c)

    def save(self, path, colors=96, outline=(0.04, 0.02, 0.07), out_k=0.78):
        img = np.clip(self.img, 0, 1)
        small = Image.fromarray((img * 255).astype(np.uint8)).resize((W, H), Image.BOX)
        cm = Image.fromarray((self.char * 255).astype(np.uint8)).resize((W, H), Image.BOX)
        q = small.quantize(colors=colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert('RGB')
        a = np.asarray(q).astype(np.float32) / 255.0
        cmask = np.asarray(cm).astype(np.float32) / 255.0 > 0.5
        # 1px sel-out outline outside the character, coloured from the pixel it touches
        out = a.copy()
        oc = np.asarray(outline, np.float32)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nb = np.roll(np.roll(cmask, dy, axis=0), dx, axis=1)
            nbcol = np.roll(np.roll(a, dy, axis=0), dx, axis=1)
            edge = nb & ~cmask
            out[edge] = mixc(nbcol[edge], oc, out_k)
        Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).resize((W * 2, H * 2), Image.NEAREST).save(path)

def _blur(m, r):
    r = max(1, r)
    out = m.astype(np.float32)
    for _ in range(2):
        for axis in (0, 1):
            pad = [(0, 0)] * out.ndim
            pad[axis] = (r + 1, r)
            p = np.pad(out, pad)
            c = np.cumsum(p, axis=axis)
            hi = np.take(c, range(2 * r + 1, c.shape[axis]), axis=axis)
            lo = np.take(c, range(0, c.shape[axis] - 2 * r - 1), axis=axis)
            out = (hi - lo) / (2 * r + 1)
    return out

# ---------------------------------------------------------------- shared character pieces
def anime_eye(A, ex, ey, iris, w=10, h=7, look=2, lash='#2a140e', closed=False, half=False):
    """A large expressive eye: white, two-tone iris, pupil, two catch-lights, a thick upper lash line."""
    lashc = hexc(lash)
    if closed:
        A.paint(A.line_mask(smooth([(ex - w, ey), (ex, ey + 3), (ex + w, ey)], closed=False), 2.0), lashc)
        return
    top = ey - h * (0.35 if half else 1.0)
    eye = A.mask(smooth([(ex - w, ey + 1), (ex - w * 0.4, top), (ex + w * 0.6, top), (ex + w, ey), (ex + w * 0.4, ey + h), (ex - w * 0.5, ey + h)], n=6))
    A.paint(eye, hexc('#ffffff'))
    ic = hexc(iris) if isinstance(iris, str) else iris
    A.paint(A.ell(ex + look, ey, w * 0.6, h) * eye, ic * 0.7)
    A.paint(A.ell(ex + look, ey + h * 0.25, w * 0.55, h * 0.6) * eye, np.minimum(ic * 1.25, 1))
    A.paint(A.ell(ex + look, ey, w * 0.3, h * 0.5) * eye, hexc('#0c0a14'))
    A.paint(A.ell(ex + look + w * 0.25, ey - h * 0.4, w * 0.18, w * 0.18) * eye, hexc('#ffffff'))
    A.paint(A.ell(ex + look - w * 0.2, ey + h * 0.35, w * 0.09, w * 0.09) * eye, hexc('#ffffff'))
    A.paint(A.line_mask(smooth([(ex - w - 1, ey + 1), (ex - w * 0.4, top - 1), (ex + w * 0.7, top - 1), (ex + w + 1, ey - 2)], closed=False), 2.4), lashc)

def hand(A, x, y, ang, skin, L, size=1.0, grip=True, fingers=4):
    """A hand seen from the back: palm, curled (grip) or open fingers and a thumb, rotated by ang."""
    ca, sa = math.cos(ang), math.sin(ang)
    def P(u, v):
        return (x + (u * ca - v * sa) * size, y + (u * sa + v * ca) * size)
    palm = A.mask(smooth([P(-7, -5), P(7, -6), P(9, 4), P(0, 8), P(-8, 4)], n=6))
    A.shade(palm, **skin, L=L, s=2.2 * size, h=1.0)
    for k in range(fingers):
        u = -5.5 + k * 3.7
        if grip:
            pts = [P(u, -4), P(u + 0.5, -11), P(u + 1, -13), P(u + 1.5, -9)]
        else:
            pts = [P(u, -4), P(u - (1.5 - k), -11), P(u - (2 - k) * 1.3, -17 + abs(k - 1.5))]
        f = A.line_mask(smooth(pts, closed=False), 3.6 * size, 3.0 * size)
        A.shade(f, **skin, L=L, s=1.4 * size, h=0.8)
        tip = pts[-1]
        A.paint(A.ell(tip[0], tip[1], 1.0 * size, 0.8 * size), skin['light'])
    th = A.line_mask(smooth([P(7, 0), P(12, -3), P(13, -8)], closed=False), 4.0 * size, 3.2 * size)
    A.shade(th, **skin, L=L, s=1.4 * size, h=0.8)

def rimlight(A, dx, dy, col, k=0.55):
    rim = A.char * (1 - A.shift(A.char, dx, dy))
    A.paint(rim, hexc(col) if isinstance(col, str) else col, alpha=k)

def sky_stars(A, n, y1, cols=('#ffffff', '#c8c0ff')):
    for _ in range(n):
        x, y = A.rnd.uniform(0, W), A.rnd.uniform(0, y1)
        A.paint(A.ell(x, y, 0.6, 0.6), hexc(A.rnd.choice(cols)), alpha=A.rnd.uniform(0.4, 1))

def fist(A, x, y, skin, L, size=1.0, ang=0.0, thumb_side=1):
    """A hand gripping a rod, seen from the front: four finger pads side by side, thumb over the top."""
    ca, sa = math.cos(ang), math.sin(ang)
    def P(u, v):
        return (x + (u * ca - v * sa) * size, y + (u * sa + v * ca) * size)
    back = A.mask(smooth([P(-8, -7), P(8, -7), P(9, 6), P(-9, 6)], n=4))
    A.shade(back, **skin, L=L, s=2.0 * size, h=1.0)
    for k in range(4):
        u = -6 + k * 4
        pad = A.mask(smooth([P(u - 2, -2), P(u + 2, -2), P(u + 2.2, 6), P(u, 8), P(u - 2.2, 6)], n=4))
        A.shade(pad, **skin, L=L, s=1.2 * size, h=0.7)
        A.paint(A.line_mask([P(u - 1.6, 2.5), P(u + 1.6, 2.5)], 0.6 * size), skin['shadow'])
    th = A.line_mask(smooth([P(-8 * thumb_side, -4), P(-2 * thumb_side, -8), P(4 * thumb_side, -7)], closed=False), 4.2 * size, 3.4 * size)
    A.shade(th, **skin, L=L, s=1.4 * size, h=0.8)
    A.paint(A.ell(*P(4 * thumb_side, -7), 1.1 * size, 0.9 * size), skin['light'])
