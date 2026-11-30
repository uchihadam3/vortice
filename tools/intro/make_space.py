"""Space textures for the opening: an equirectangular sky (nebula + stars), the planet Auren (colour + clouds)
and a moon. Output dir: argv[1] (assets/intro)."""
import sys, os
import numpy as np
from PIL import Image, ImageFilter

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(42)

def dirs(w, h):
    lon = (np.arange(w) + 0.5) / w * 2 * np.pi - np.pi
    lat = np.pi / 2 - (np.arange(h) + 0.5) / h * np.pi
    lon, lat = np.meshgrid(lon, lat)
    return np.stack([np.cos(lat) * np.sin(lon), np.sin(lat), np.cos(lat) * np.cos(lon)], -1)

def hash3(i):
    x = (i[..., 0] * 73856093) ^ (i[..., 1] * 19349663) ^ (i[..., 2] * 83492791)
    x = (x ^ (x >> 13)) * 1274126177
    x = x ^ (x >> 16)
    return (x & 0xFFFF) / 65535.0

def vnoise(p):
    i = np.floor(p).astype(np.int64)
    f = p - i
    f = f * f * (3 - 2 * f)
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[..., 0] if dx else 1 - f[..., 0]) * (f[..., 1] if dy else 1 - f[..., 1]) * (f[..., 2] if dz else 1 - f[..., 2])
                out = out + w * hash3(i + np.array([dx, dy, dz]))
    return out

def fbm(p, oct=6, lac=2.03, gain=0.5):
    v = 0; a = 0.5; s = 0
    for k in range(oct):
        v = v + a * vnoise(p + k * 17.3); s += a
        p = p * lac; a *= gain
    return v / s

def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)

# ---------------------------------------------------------------- sky
W, H = 4096, 2048
d = dirs(1024, 512)
n1 = fbm(d * 2.2 + 3.0, 6)
n2 = fbm(d * 4.5 + 11.0, 5)
n3 = fbm(d * 9.0 + 5.0, 4)
axis = np.array([0.3, 1.0, -0.2]); axis /= np.linalg.norm(axis)
band = np.exp(-((d @ axis) * 2.3) ** 2)
neb = np.zeros(d.shape)
neb += np.array([0.05, 0.015, 0.11]) * (0.4 + band[..., None])
neb += np.array([0.34, 0.10, 0.46])[None, None] * (smooth(0.42, 0.85, n1) * band)[..., None]
neb += np.array([0.70, 0.32, 0.14])[None, None] * (smooth(0.55, 0.9, n2) * band * 0.55)[..., None]
neb += np.array([0.15, 0.35, 0.55])[None, None] * (smooth(0.6, 0.95, n3) * band * 0.35)[..., None]
dark = smooth(0.5, 0.8, fbm(d * 6.0 + 21.0, 4)) * band
neb *= (1 - 0.7 * dark)[..., None]
sky = Image.fromarray((np.clip(neb, 0, 1) ** 0.95 * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
sky = np.asarray(sky).astype(np.float32) / 255
# stars: many faint, some bright with a soft halo; denser inside the galactic band
dd = dirs(W, H)
bandf = np.exp(-((dd @ axis) * 2.3) ** 2)
star = np.zeros((H, W, 3), np.float32)
cols = [np.array(c) for c in ([1.0, 0.95, 0.88], [0.8, 0.88, 1.0], [1.0, 0.8, 0.6], [1.0, 1.0, 1.0])]
for k in range(26000):
    y = int(rng.uniform(0, 1) ** 1.0 * H)
    y = int(np.arccos(rng.uniform(-1, 1)) / np.pi * H)  # uniform on the sphere
    x = int(rng.uniform(0, W))
    y = min(H - 1, y)
    if rng.uniform() > 0.35 + 0.65 * bandf[y, x]:
        continue
    b = rng.uniform(0.15, 1.0) ** 3
    star[y, x] += cols[rng.integers(4)] * b * 1.6
big = np.zeros_like(star)
for k in range(260):
    y = int(np.arccos(rng.uniform(-1, 1)) / np.pi * H); x = int(rng.uniform(0, W)); y = min(H - 1, y)
    big[y, x] += cols[rng.integers(4)] * rng.uniform(0.8, 1.0)
halo = np.asarray(Image.fromarray((np.clip(big, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))).astype(np.float32) / 255
core = np.asarray(Image.fromarray((np.clip(big, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))).astype(np.float32) / 255
sky = sky * 1.35 + star + halo * 6.0 + core * 0.9
Image.fromarray((np.clip(sky, 0, 1) * 255).astype(np.uint8)).save(f"{OUT}/sky.png", optimize=True)
print("sky")

# ---------------------------------------------------------------- planet Auren
PW, PH = 2048, 1024
pd = dirs(PW, PH)
h = fbm(pd * 2.6 + 4.0, 7)
dry = fbm(pd * 7.0, 5)
green = fbm(pd * 5.0 + 9.0, 5)
lat = np.abs(pd[..., 1])
sea_deep = np.array([0.06, 0.03, 0.20]); sea_shallow = np.array([0.22, 0.18, 0.55])
col = sea_deep + (sea_shallow - sea_deep) * smooth(0.25, 0.5, h)[..., None]
land = np.array([0.93, 0.64, 0.28]) + (np.array([0.55, 0.24, 0.14]) - np.array([0.93, 0.64, 0.28])) * dry[..., None]
land = land + (np.array([0.32, 0.55, 0.34]) - land) * (smooth(0.55, 0.72, green) * 0.65)[..., None]
landmask = smooth(0.5, 0.515, h)
col = col + (land - col) * landmask[..., None]
coast = smooth(0.47, 0.5, h) * (1 - landmask)
col = col + np.array([0.25, 0.45, 0.6]) * (coast * 0.5)[..., None]
ice = smooth(0.94, 0.975, lat + (fbm(pd * 8.0, 3) - 0.5) * 0.06)
col = col + (np.array([0.92, 0.94, 1.0]) - col) * ice[..., None]
Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)).save(f"{OUT}/auren.png", optimize=True)
cl = smooth(0.5, 0.78, fbm(pd * np.array([4.2, 7.5, 4.2]) + 30.0, 7))
cl = np.clip(cl * (0.6 + 0.4 * smooth(0.0, 0.5, 1 - lat)), 0, 1)
# night lights on land, in clusters (the cities of Auren)
cities = (hash3(np.floor(pd * 260).astype(np.int64)) > 0.985) * landmask * smooth(0.45, 0.7, fbm(pd * 12.0 + 2.0, 3))
rgba = np.stack([cl, cities, np.zeros_like(cl), np.ones_like(cl)], -1)
Image.fromarray((rgba * 255).astype(np.uint8)).save(f"{OUT}/auren_fx.png", optimize=True)
print("planet")

# ---------------------------------------------------------------- moon
MW, MH = 1024, 512
md = dirs(MW, MH)
m = 0.55 + 0.3 * fbm(md * 3.0, 5) + 0.15 * fbm(md * 14.0, 4)
crat = np.zeros(m.shape)
for k in range(90):
    c = rng.normal(size=3); c /= np.linalg.norm(c)
    r = rng.uniform(0.03, 0.16)
    dist = np.arccos(np.clip(md @ c, -1, 1))
    ring = np.exp(-((dist - r) / (r * 0.18)) ** 2) * 0.25 - (dist < r) * 0.12
    crat += ring
m = np.clip(m + crat, 0, 1)
Image.fromarray((m * 255).astype(np.uint8)).save(f"{OUT}/moon.png", optimize=True)
print("moon")
