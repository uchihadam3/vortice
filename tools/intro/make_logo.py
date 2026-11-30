"""Vórtice game logo: gold lettering with a violet glow and a spiral emblem. Output: assets/logo-vortice.png"""
import math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

W, H = 1800, 760
S = 2  # supersampling
font = ImageFont.truetype("assets/fonts/Syne.ttf", 300 * S)
font.set_variation_by_axes([800])
sub = ImageFont.truetype("assets/fonts/Syne.ttf", 54 * S)
sub.set_variation_by_axes([700])

def text_mask(txt, fnt, spacing=0):
    w = sum(fnt.getbbox(ch)[2] for ch in txt) + spacing * (len(txt) - 1) + 40 * S
    h = fnt.size * 2
    m = Image.new("L", (int(w), int(h)), 0)
    d = ImageDraw.Draw(m)
    x = 20 * S
    for ch in txt:
        d.text((x, fnt.size * 0.35), ch, font=fnt, fill=255)
        x += fnt.getbbox(ch)[2] + spacing
    return m.crop(m.getbbox())

title = text_mask("VÓRTICE", font, spacing=10 * S)
if title.size[0] > 1400 * S:
    title = title.resize((1400 * S, int(title.size[1] * 1400 * S / title.size[0])), Image.LANCZOS)
tw, th = title.size
canvas = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
cx = W * S // 2
ty = int(H * S * 0.30)
tx = cx - tw // 2

# --- spiral emblem behind the title
em = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
ed = ImageDraw.Draw(em)
ec = (cx, ty + th // 2)
for arm in range(3):
    pts = []
    for i in range(400):
        t = i / 400
        a = arm * 2 * math.pi / 3 + t * 3.4 * math.pi
        r = (40 + t * 520) * S
        pts.append((ec[0] + math.cos(a) * r * 1.35, ec[1] + math.sin(a) * r * 0.55))
    for i in range(len(pts) - 1):
        t = i / len(pts)
        col = (int(182 + (240 - 182) * t), int(133 + (195 - 133) * t), int(255 + (90 - 255) * t), int(255 * (1 - t) ** 0.6))
        ed.line([pts[i], pts[i + 1]], fill=col, width=int((18 - 13 * t) * S))
ed.ellipse([ec[0] - 90 * S, ec[1] - 50 * S, ec[0] + 90 * S, ec[1] + 50 * S], fill=(255, 230, 160, 200))
em = em.filter(ImageFilter.GaussianBlur(3 * S))
glow = em.filter(ImageFilter.GaussianBlur(30 * S))
canvas = Image.alpha_composite(canvas, glow)
canvas = Image.alpha_composite(canvas, glow)
canvas = Image.alpha_composite(canvas, em)

# --- title: vertical gold gradient, darker bevel at the bottom, light top edge
grad = np.zeros((th, tw, 3), np.float32)
ys = np.linspace(0, 1, th)[:, None]
top = np.array([255, 244, 200]); mid = np.array([246, 196, 84]); bot = np.array([170, 92, 24])
g = np.where(ys < 0.5, top + (mid - top) * (ys / 0.5), mid + (bot - mid) * ((ys - 0.5) / 0.5))
grad[:] = g[:, None, :] if g.ndim == 2 else g
grad = np.broadcast_to(g.reshape(th, 1, 3), (th, tw, 3)).astype(np.uint8)
gold = Image.fromarray(grad, "RGB").convert("RGBA")
mask = title
# inner highlight: mask shifted down subtracted gives a top rim
rim = ImageChops.subtract(mask, ImageChops.offset(mask, 0, 6 * S))
shade = ImageChops.subtract(mask, ImageChops.offset(mask, 0, -8 * S))
layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
# dark outline + violet glow
outline = mask.filter(ImageFilter.MaxFilter(17))
og = Image.new("RGBA", outline.size, (34, 10, 60, 255)); og.putalpha(outline)
vg = Image.new("RGBA", outline.size, (170, 110, 255, 255)); vg.putalpha(outline.filter(ImageFilter.GaussianBlur(26 * S)).point(lambda v: int(v * 0.85)))
layer.paste(vg, (tx, ty), vg)
canvas = Image.alpha_composite(canvas, layer)
layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
layer.paste(og, (tx, ty), og)
canvas = Image.alpha_composite(canvas, layer)
gold.putalpha(mask)
layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
layer.paste(gold, (tx, ty), gold)
canvas = Image.alpha_composite(canvas, layer)
for m, col in [(rim, (255, 255, 240, 230)), (shade, (110, 50, 10, 170))]:
    c = Image.new("RGBA", m.size, col); c.putalpha(m.point(lambda v, a=col[3]: v * a // 255))
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0)); layer.paste(c, (tx, ty), c)
    canvas = Image.alpha_composite(canvas, layer)

# --- sparkles
rng = np.random.default_rng(7)
sp = Image.new("RGBA", canvas.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sp)
for fx, fy, fr in [(0.035, 0.08, 34), (0.965, 0.1, 28), (0.62, 0.02, 20)]:
    x = tx + fx * tw; y = ty + fy * th
    r = fr * S
    sd.polygon([(x, y - r), (x + r * 0.16, y - r * 0.16), (x + r, y), (x + r * 0.16, y + r * 0.16), (x, y + r), (x - r * 0.16, y + r * 0.16), (x - r, y), (x - r * 0.16, y - r * 0.16)], fill=(255, 250, 225, 235))
canvas = Image.alpha_composite(canvas, sp.filter(ImageFilter.GaussianBlur(S)))

# --- subtitle with thin rules either side
st = text_mask("O JOGO DE CARTAS DE AUREN", sub, spacing=8 * S)
sw, sh = st.size
sy = ty + th + 70 * S
c = Image.new("RGBA", st.size, (236, 226, 250, 255)); c.putalpha(st)
layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0)); layer.paste(c, (cx - sw // 2, sy), c)
d = ImageDraw.Draw(layer)
for side in (-1, 1):
    x0 = cx + side * (sw // 2 + 30 * S); x1 = cx + side * (sw // 2 + 230 * S)
    d.line([(x0, sy + sh // 2), (x1, sy + sh // 2)], fill=(240, 195, 90, 220), width=3 * S)
    d.regular_polygon((x0, sy + sh // 2, 9 * S), 4, fill=(240, 195, 90, 255))
canvas = Image.alpha_composite(canvas, layer)

out = canvas.resize((W, H), Image.LANCZOS)
out = out.crop(out.getbbox())
out.save(sys.argv[1] if len(sys.argv) > 1 else "assets/logo-vortice.png")
print(out.size)
