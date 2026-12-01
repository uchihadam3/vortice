"""Booster pack art: a foil wrapper with crimped ends, the Vórtice logo, the species emblem and a shine.
Output: assets/ui/pack_<kind>.png (420x620)."""
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.join(os.path.dirname(__file__), '..', '..')
OUT = os.path.join(ROOT, 'assets', 'ui')
os.makedirs(OUT, exist_ok=True)
W, H = 420, 620
S = 2

PACKS = {
    'padrao': (('#2a1450', '#7a3aa8', '#f0c35a'), 'PORTO ÂMBAR'),
    'hum': (('#5a3e0c', '#c8902c', '#ffe08a'), 'HUMANOS'),
    'vae': (('#0f3654', '#3ab0d8', '#c8f8ff'), 'VAEL'),
    'oss': (('#552806', '#d8782a', '#ffd090'), 'OSSARI'),
    'mur': (('#174a20', '#4ab04a', '#c8f0a0'), 'MURK'),
    'pyr': (('#4a0804', '#e04a2a', '#ffc070'), 'PYRR'),
    'nhu': (('#22104e', '#8a5ae0', '#e8d0ff'), 'NHUL'),
}

def hexc(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)

def make(kind, cols, label):
    w, h = W * S, H * S
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dark, mid, light = (hexc(c) for c in cols)
    # foil: diagonal gradient with bands of shine
    t = (xx / w * 0.6 + yy / h * 0.4)
    band = 0.5 + 0.5 * np.sin(t * 14.0)
    base = dark[None, None] * (1 - t[..., None]) + mid[None, None] * t[..., None]
    img = base + (light - base) * (band ** 6 * 0.35)[..., None]
    # swirl of the vortex in the middle
    cx, cy = w / 2, h * 0.46
    r = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    a = np.arctan2(yy - cy, xx - cx)
    swirl = 0.5 + 0.5 * np.sin(a * 3 + np.log(r + 1) * 6)
    img += (light - img) * (swirl ** 8 * np.exp(-r / (w * 0.45)) * 0.5)[..., None]
    img += light * (np.exp(-r / (w * 0.12)) * 0.5)[..., None]
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert('RGBA')
    d = ImageDraw.Draw(im)
    # crimped ends
    for y0 in (0, h - 46 * S):
        d.rectangle([0, y0, w, y0 + 46 * S], fill=tuple(int(v) for v in dark) + (255,))
        for x in range(0, w, 10 * S):
            d.line([(x, y0), (x, y0 + 46 * S)], fill=tuple(int(v) for v in mid) + (255,), width=2 * S)
    # logo
    logo = Image.open(os.path.join(ROOT, 'assets', 'logo-vortice.png')).convert('RGBA')
    lw = int(w * 0.84)
    logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
    im.alpha_composite(logo, ((w - lw) // 2, int(h * 0.11)))
    # label
    font = ImageFont.truetype(os.path.join(ROOT, 'assets', 'fonts', 'Syne.ttf'), 30 * S)
    font.set_variation_by_axes([800])
    tw = d.textlength(label, font=font)
    ty = int(h * 0.80)
    d.rounded_rectangle([(w - tw) / 2 - 24 * S, ty - 10 * S, (w + tw) / 2 + 24 * S, ty + 44 * S], radius=26 * S, fill=tuple(int(v) for v in dark) + (230,))
    d.text(((w - tw) / 2, ty), label, font=font, fill=tuple(int(v) for v in light) + (255,))
    small = ImageFont.truetype(os.path.join(ROOT, 'assets', 'fonts', 'Figtree.ttf'), 20 * S)
    sub = '6 CARTAS'
    sw = d.textlength(sub, font=small)
    d.text(((w - sw) / 2, ty + 54 * S), sub, font=small, fill=(255, 255, 255, 220))
    # edge shading and a glossy diagonal highlight
    sh = Image.new('L', (w, h), 0)
    ImageDraw.Draw(sh).polygon([(w * 0.1, 0), (w * 0.35, 0), (w * 0.0, h * 0.55), (w * -0.25, h * 0.55)], fill=60)
    sh = sh.filter(ImageFilter.GaussianBlur(30 * S))
    white = Image.new('RGBA', (w, h), (255, 255, 255, 0))
    white.putalpha(sh)
    im.alpha_composite(white)
    mask = Image.new('L', (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=14 * S, fill=255)
    im.putalpha(mask)
    im.resize((W, H), Image.LANCZOS).save(os.path.join(OUT, 'pack_%s.png' % kind))

for k, (cols, label) in PACKS.items():
    make(k, cols, label)
print('packs ok')
