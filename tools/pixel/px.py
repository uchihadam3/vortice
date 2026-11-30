"""Pixel-art painter for Vórtice card illustrations.
Every card is drawn at 128x179 and scaled x4 (nearest) to the 512x716 card face."""
import math, random
from PIL import Image

W, H = 128, 179
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]

def hexc(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

class Canvas:
    def __init__(self, w=W, h=H):
        self.w, self.h = w, h
        self.px = [[(0, 0, 0)] * w for _ in range(h)]
        self.mask = [[0] * w for _ in range(h)]   # 1 = character layer (gets an outline)

    def set(self, x, y, c, layer=0):
        x, y = int(x), int(y)
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c
            if layer:
                self.mask[y][x] = layer

    def get(self, x, y):
        return self.px[y][x]

    # ---- shapes
    def rect(self, x0, y0, x1, y1, c, layer=0):
        for y in range(int(y0), int(y1) + 1):
            for x in range(int(x0), int(x1) + 1):
                self.set(x, y, c, layer)

    def ellipse(self, cx, cy, rx, ry, c, layer=0, cond=None):
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                dx = (x + 0.5 - cx) / rx
                dy = (y + 0.5 - cy) / ry
                if dx * dx + dy * dy <= 1.0 and (cond is None or cond(x, y, dx, dy)):
                    self.set(x, y, c, layer)

    def poly(self, pts, c, layer=0, cond=None):
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            for x in range(int(min(xs)), int(max(xs)) + 1):
                if _inside(x + 0.5, y + 0.5, pts) and (cond is None or cond(x, y)):
                    self.set(x, y, c, layer)

    def line(self, x0, y0, x1, y1, c, layer=0):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for i in range(n + 1):
            t = i / max(1, n)
            self.set(round(x0 + (x1 - x0) * t), round(y0 + (y1 - y0) * t), c, layer)

    # ---- painting helpers
    def vgrad(self, y0, y1, stops, x0=0, x1=None, dither=True):
        """Vertical gradient with ordered dithering between palette stops."""
        x1 = self.w - 1 if x1 is None else x1
        for y in range(int(y0), int(y1) + 1):
            t = (y - y0) / max(1, (y1 - y0))
            f = t * (len(stops) - 1)
            i = min(int(f), len(stops) - 2)
            fr = f - i
            for x in range(int(x0), int(x1) + 1):
                th = (BAYER[y % 4][x % 4] + 0.5) / 16.0 if dither else 0.5
                self.set(x, y, stops[i + 1] if fr > th else stops[i])

    def glow(self, cx, cy, r, c, strength=0.6):
        """Soft additive light, quantised in steps so it still reads as pixel art."""
        for y in range(int(cy - r), int(cy + r) + 1):
            for x in range(int(cx - r), int(cx + r) + 1):
                if 0 <= x < self.w and 0 <= y < self.h:
                    d = math.hypot(x - cx, y - cy) / r
                    if d < 1:
                        k = (1 - d) ** 2 * strength
                        k = round(k * 12) / 12.0
                        th = (BAYER[y % 4][x % 4] + 0.5) / 16.0
                        if k > 0 or (1 - d) ** 2 * strength * 12 % 1 > th:
                            o = self.px[y][x]
                            self.px[y][x] = tuple(min(255, int(o[i] + c[i] * k)) for i in range(3))

    def stars(self, y1, n, seed=1, cols=((255, 255, 255), (200, 210, 255), (255, 230, 200))):
        rnd = random.Random(seed)
        for _ in range(n):
            x = rnd.randrange(self.w); y = rnd.randrange(int(y1))
            c = rnd.choice(cols)
            self.set(x, y, c)
            if rnd.random() < 0.12:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    self.set(x + dx, y + dy, mix(self.get(min(self.w-1, max(0, x + dx)), min(self.h-1, max(0, y + dy))), c, 0.5))

    def moon(self, cx, cy, r, base, dark, light, phase=(-0.5, -0.4), craters=4, seed=3):
        rnd = random.Random(seed)
        lx, ly = phase
        cr = [(cx + rnd.uniform(-r * 0.6, r * 0.6), cy + rnd.uniform(-r * 0.6, r * 0.6), rnd.uniform(r * 0.12, r * 0.25)) for _ in range(craters)]
        for y in range(int(cy - r) - 1, int(cy + r) + 2):
            for x in range(int(cx - r) - 1, int(cx + r) + 2):
                dx = (x + 0.5 - cx) / r; dy = (y + 0.5 - cy) / r
                d2 = dx * dx + dy * dy
                if d2 <= 1:
                    nz = math.sqrt(1 - d2)
                    lit = dx * lx + dy * ly + nz * 0.75
                    th = (BAYER[y % 4][x % 4] + 0.5) / 16.0
                    c = light if lit > 0.9 + th * 0.15 else (base if lit > 0.35 + th * 0.2 else dark)
                    for (qx, qy, qr) in cr:
                        if math.hypot(x - qx, y - qy) < qr:
                            c = mix(c, dark, 0.45)
                    self.set(x, y, c)

    def outline(self, layer, col_fn):
        """Draw a 1px outline around a layer, coloured from the pixel it borders (sel-out)."""
        out = []
        for y in range(self.h):
            for x in range(self.w):
                if self.mask[y][x] == layer:
                    continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < self.w and 0 <= ny < self.h and self.mask[ny][nx] == layer:
                        out.append((x, y, self.px[ny][nx]))
                        break
        for x, y, c in out:
            self.px[y][x] = col_fn(c)

    def image(self, scale=4):
        im = Image.new('RGB', (self.w, self.h))
        im.putdata([c for row in self.px for c in row])
        return im.resize((self.w * scale, self.h * scale), Image.NEAREST)

def _inside(x, y, pts):
    c = False
    j = len(pts) - 1
    for i in range(len(pts)):
        xi, yi = pts[i]; xj, yj = pts[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi + 1e-9) + xi:
            c = not c
        j = i
    return c
