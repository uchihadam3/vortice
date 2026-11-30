"""Vórtice card painter (v3): high-resolution cel-painted illustrations, 512x716, drawn with code.

Every shape is a vector path rasterised at 2x and given *volume*: the distance to its edge becomes a dome-shaped
height map, its normals are lit by a key light, a coloured rim light and a soft ambient, then the light is split
into painted tones (shadow / mid / light) with soft edges, like the cel-painted art of modern card games.
Shapes cast soft shadows on what is below them and get a thin coloured line on their edge."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

W, H = 512, 716
SS = 2
IW, IH = W * SS, H * SS

def C(h, a=None):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255.0

def mix(a, b, t):
    return a * (1 - t) + b * t

def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)

def hue_shift(c, warm):
    """Shadows lean cool/violet, lights lean warm: the painter's trick that makes colours feel alive."""
    if warm > 0:
        return np.clip(c + np.array([0.06, 0.03, -0.04]) * warm, 0, 1)
    return np.clip(c + np.array([-0.03, -0.02, 0.07]) * -warm, 0, 1)

# ---------------------------------------------------------------- geometry
def bez(p0, p1, p2, p3, n=28):
    t = np.linspace(0, 1, n + 1)[:, None]
    u = 1 - t
    p0, p1, p2, p3 = (np.array(p, np.float32) for p in (p0, p1, p2, p3))
    return list(map(tuple, u ** 3 * p0 + 3 * u * u * t * p1 + 3 * u * t * t * p2 + t ** 3 * p3))

def spline(pts, closed=True, n=12):
    """Catmull-Rom through points: smooth organic outlines from a few control points."""
    out = []
    m = len(pts)
    rng = range(m) if closed else range(m - 1)
    for i in rng:
        p0 = pts[(i - 1) % m] if (closed or i > 0) else pts[0]
        p1, p2 = pts[i], pts[(i + 1) % m]
        p3 = pts[(i + 2) % m] if (closed or i + 2 < m) else pts[-1]
        for j in range(n):
            t = j / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * (2 * p1[a] + (-p0[a] + p2[a]) * t + (2 * p0[a] - 5 * p1[a] + 4 * p2[a] - p3[a]) * t2
                                    + (-p0[a] + 3 * p1[a] - 3 * p2[a] + p3[a]) * t3) for a in (0, 1)))
    if not closed:
        out.append(tuple(pts[-1]))
    return out

def ell(cx, cy, rx, ry, rot=0.0, n=96):
    c, s = math.cos(rot), math.sin(rot)
    return [(cx + rx * math.cos(a) * c - ry * math.sin(a) * s, cy + rx * math.cos(a) * s + ry * math.sin(a) * c)
            for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]

def mirror(pts, cx):
    return [(2 * cx - x, y) for x, y in pts]

def sym(half, cx):
    """A symmetric shape from its left half (listed top to bottom)."""
    return half + mirror(half[::-1], cx)

# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, seed=1):
        self.img = np.zeros((IH, IW, 3), np.float32)
        self.rng = np.random.default_rng(seed)
        self.key = np.array([-0.55, -0.55, 0.63])     # key light (x right, y down, z to viewer)
        self.key /= np.linalg.norm(self.key)
        self.key_col = C('#fff1dc')
        self.rim = np.array([0.9, -0.2])              # rim light comes from this side (screen xy)
        self.rim_col = C('#ff9a50')
        self.amb_col = C('#4a3a6a')
        yy, xx = np.mgrid[0:IH, 0:IW]
        self.yy, self.xx = yy / SS, xx / SS

    # -- masks
    def mask(self, pts):
        im = Image.new('L', (IW, IH), 0)
        ImageDraw.Draw(im).polygon([(x * SS, y * SS) for x, y in pts], fill=255)
        return np.asarray(im, np.float32) / 255.0

    def emask(self, cx, cy, rx, ry, rot=0.0):
        return self.mask(ell(cx, cy, rx, ry, rot))

    def line(self, pts, w0, w1=None, cap=True):
        """A tapering stroke as a mask (hair strands, folds, whiskers, tentacles)."""
        w1 = w0 if w1 is None else w1
        im = Image.new('L', (IW, IH), 0)
        d = ImageDraw.Draw(im)
        n = len(pts)
        for i in range(n - 1):
            t = i / max(1, n - 2)
            w = (w0 * (1 - t) + w1 * t) * SS
            (x0, y0), (x1, y1) = pts[i], pts[i + 1]
            d.line([(x0 * SS, y0 * SS), (x1 * SS, y1 * SS)], fill=255, width=max(1, int(round(w))))
            if cap:
                r = w / 2
                d.ellipse([x1 * SS - r, y1 * SS - r, x1 * SS + r, y1 * SS + r], fill=255)
        return np.asarray(im, np.float32) / 255.0

    # -- flat painting
    def fill(self, m, col, a=1.0):
        a = np.clip(m * a, 0, 1)[..., None]
        self.img = self.img * (1 - a) + np.asarray(col, np.float32) * a

    def add(self, m, col, k=1.0):
        self.img = np.clip(self.img + m[..., None] * np.asarray(col, np.float32) * k, 0, 1.5)

    def multiply(self, m, col, k=1.0):
        a = np.clip(m * k, 0, 1)[..., None]
        self.img = self.img * (1 - a) + self.img * np.asarray(col, np.float32) * a

    def vgrad(self, stops, y0=0, y1=H, m=None):
        t = np.clip((self.yy - y0) / max(1, y1 - y0), 0, 1)
        n = len(stops) - 1
        idx = np.minimum((t * n).astype(int), n - 1)
        f = (t * n - idx)[..., None]
        cols = np.array([C(s) if isinstance(s, str) else s for s in stops], np.float32)
        g = cols[idx] * (1 - f) + cols[idx + 1] * f
        if m is None:
            self.img = g
        else:
            a = m[..., None]
            self.img = self.img * (1 - a) + g * a

    def glow(self, cx, cy, r, col, k=0.6, m=None):
        d = np.sqrt((self.xx - cx) ** 2 + (self.yy - cy) ** 2) / r
        g = np.exp(-d * d * 2.2) * k
        if m is not None:
            g = g * m
        self.add(g, C(col) if isinstance(col, str) else col)

    def rays(self, cx, cy, n, col, k=0.25, spread=0.5, ang0=math.pi / 2, length=700):
        a = np.arctan2(self.yy - cy, self.xx - cx)
        d = np.sqrt((self.xx - cx) ** 2 + (self.yy - cy) ** 2)
        g = np.zeros_like(d)
        for i in range(n):
            ai = ang0 + (self.rng.uniform() - 0.5) * spread * 2
            w = self.rng.uniform(0.01, 0.05)
            g += np.exp(-((np.angle(np.exp(1j * (a - ai)))) / w) ** 2) * self.rng.uniform(0.4, 1.0)
        g *= np.exp(-d / length)
        self.add(np.clip(g, 0, 1), C(col) if isinstance(col, str) else col, k)

    def noise(self, scale, octaves=4, seed=0):
        """Smooth value noise over the canvas (clouds, fog, fabric, rock)."""
        out = np.zeros((IH, IW), np.float32)
        amp, tot = 1.0, 0.0
        rng = np.random.default_rng(seed)
        for o in range(octaves):
            gw, gh = max(2, int(W / scale * 2 ** o)), max(2, int(H / scale * 2 ** o))
            g = rng.random((gh + 1, gw + 1)).astype(np.float32)
            im = Image.fromarray((g * 255).astype(np.uint8)).resize((IW, IH), Image.BICUBIC)
            out += np.asarray(im, np.float32) / 255 * amp
            tot += amp
            amp *= 0.5
        return out / tot

    # -- volume painting
    def form(self, m, base, round_=40.0, shadow=None, light=None, bands=(0.32, 0.62), soft=0.08, line=None,
             line_w=1.6, rim=0.55, cast=0.45, cast_off=(7, 9), gloss=0.0, tex=None, tex_k=0.0, flat=False, ao=0.35):
        """Paint a shape with volume. round_: how far (px) the dome rises from the edge; bands: where the
        shadow/mid and mid/light tones split; soft: edge softness of the tones. Works only inside the shape's
        bounding box (plus room for its cast shadow), so many small shapes stay fast."""
        base = C(base) if isinstance(base, str) else np.asarray(base, np.float32)
        shadow = hue_shift(base * 0.5, -1.0) if shadow is None else (C(shadow) if isinstance(shadow, str) else np.asarray(shadow, np.float32))
        light = hue_shift(np.minimum(1, base * 1.22 + 0.06), 0.8) if light is None else (C(light) if isinstance(light, str) else np.asarray(light, np.float32))
        ys, xs = np.nonzero(m > 0.02)
        if len(xs) == 0:
            return
        pad = int((abs(cast_off[0]) + abs(cast_off[1]) + 20) * SS)
        y0, y1 = max(0, ys.min() - pad), min(IH, ys.max() + pad + 1)
        x0, x1 = max(0, xs.min() - pad), min(IW, xs.max() + pad + 1)
        mm = m[y0:y1, x0:x1]
        img = self.img[y0:y1, x0:x1]
        mb = mm > 0.5
        if cast > 0:
            sh = ndimage.shift(mm, (cast_off[1] * SS, cast_off[0] * SS), order=0)
            sh = ndimage.gaussian_filter(sh, 6 * SS) * (1 - mm)
            a = np.clip(sh * cast, 0, 1)[..., None]
            img = img * (1 - a) + img * (self.amb_col * 0.6) * a
        d = ndimage.distance_transform_edt(mb) / SS
        r = max(1e-3, round_)
        h = np.sqrt(np.clip(1 - (1 - np.clip(d / r, 0, 1)) ** 2, 0, 1)) * r
        h = ndimage.gaussian_filter(h, 1.5 * SS)
        gy, gx = np.gradient(h * SS)
        n = np.stack([-gx, -gy, np.full_like(gx, 1.0)], -1)
        n /= np.linalg.norm(n, axis=-1, keepdims=True)
        diff = np.clip(n @ self.key, 0, 1)
        if flat:
            diff = np.full_like(diff, 0.6)
        if tex is not None:
            diff = np.clip(diff + (tex[y0:y1, x0:x1] - 0.5) * tex_k, 0, 1)
        t1 = sstep(bands[0] - soft, bands[0] + soft, diff)
        t2 = sstep(bands[1] - soft, bands[1] + soft, diff)
        col = mix(shadow, base, t1[..., None])
        col = mix(col, light, t2[..., None])
        edge = 1 - np.clip(d / (r * 0.5 + 1e-3), 0, 1)
        col = col * (1 - ao * edge[..., None] * (1 - t2[..., None]))
        rimv = np.clip((n[..., :2] @ self.rim) * 2.2 - 0.25, 0, 1) * (edge ** 0.8)
        col = col + self.rim_col * (rimv * rim)[..., None]
        if gloss > 0:
            hv = self.key + np.array([0, 0, 1.0])
            spec = np.clip(n @ (hv / np.linalg.norm(hv)), 0, 1) ** 40
            col = col + spec[..., None] * gloss
        a = mm[..., None]
        img = img * (1 - a) + col * a
        if line is not False:
            lc = (shadow * 0.45) if line is None else (C(line) if isinstance(line, str) else np.asarray(line, np.float32))
            er = ndimage.binary_erosion(mb, iterations=max(1, int(line_w * SS)))
            la = ((mb & ~er).astype(np.float32) * mm * 0.9)[..., None]
            img = img * (1 - la) + lc * la
        self.img[y0:y1, x0:x1] = img

    def mform(self, m, trio, **kw):
        """form() with a (base, shadow, light) colour triple."""
        self.form(m, trio[0], shadow=trio[1], light=trio[2], **kw)

    def strokes(self, m, n, col, length=(6, 18), w=(0.8, 1.6), ang=(-0.6, 0.6), a=0.5):
        """Painterly hatching inside a mask: fabric weave, fur, grass, rock grain."""
        ys, xs = np.nonzero(m > 0.5)
        if len(xs) == 0:
            return
        im = Image.new('L', (IW, IH), 0)
        dr = ImageDraw.Draw(im)
        for i in self.rng.integers(0, len(xs), n):
            x, y = xs[i], ys[i]
            an = self.rng.uniform(*ang) - math.pi / 2
            L = self.rng.uniform(*length) * SS
            dr.line([(x, y), (x + math.cos(an) * L, y + math.sin(an) * L)], fill=255, width=max(1, int(self.rng.uniform(*w) * SS)))
        s = np.asarray(im, np.float32) / 255 * m
        self.fill(s, C(col) if isinstance(col, str) else col, a)

    def sparkles(self, n, area, cols, r=(0.6, 2.2), k=1.0, cross=0.25):
        x0, y0, x1, y1 = area
        for i in range(n):
            x, y = self.rng.uniform(x0, x1), self.rng.uniform(y0, y1)
            rr = self.rng.uniform(*r)
            col = C(cols[self.rng.integers(len(cols))])
            self.glow(x, y, rr * 3.0, col, 0.35 * k)
            self.fill(self.emask(x, y, rr, rr), col, 0.9 * k)
            if self.rng.uniform() < cross:
                for (dx, dy) in ((1, 0), (0, 1)):
                    self.fill(self.line([(x - dx * rr * 4, y - dy * rr * 4), (x + dx * rr * 4, y + dy * rr * 4)], 0.7, 0.7), col, 0.6 * k)

    # -- finishing
    def vignette(self, k=0.45, col='#0a0612'):
        d = np.sqrt(((self.xx - W / 2) / (W * 0.62)) ** 2 + ((self.yy - H * 0.45) / (H * 0.62)) ** 2)
        self.multiply(np.clip(d - 0.35, 0, 1) ** 1.4, C(col), k * 2.2)

    def grade(self, shadows='#1a1030', highlights='#fff0d8', k=0.25, contrast=1.08, sat=1.08):
        lum = self.img @ np.array([0.3, 0.59, 0.11], np.float32)
        tint = mix(C(shadows), C(highlights), np.clip(lum, 0, 1)[..., None])
        img = mix(self.img, self.img * tint * 1.6, k)
        img = (img - 0.5) * contrast + 0.5
        g = (img @ np.array([0.3, 0.59, 0.11], np.float32))[..., None]
        self.img = np.clip(g + (img - g) * sat, 0, 1)

    def save(self, path, bloom=0.35, grain=0.025):
        img = self.img
        # bloom: bright parts glow softly, like light on a painted card
        lum = img @ np.array([0.3, 0.59, 0.11], np.float32)
        hi = np.clip(lum - 0.72, 0, 1)[..., None] * img
        img = img + ndimage.gaussian_filter(hi, (10 * SS, 10 * SS, 0)) * bloom * 2.5
        # fine paper grain
        img = img + (self.rng.random((IH, IW, 1)).astype(np.float32) - 0.5) * grain
        im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
        im = im.resize((W, H), Image.LANCZOS)
        im = im.filter(ImageFilter.UnsharpMask(radius=1.2, percent=40, threshold=2))
        im.save(path)
        return im
