"""Bring a generated illustration into the game: download it, cut away any frame the generator drew,
crop to the card shape (512x716) keeping the upper part, give it the collection's colour grade and save it
as assets/art/<id>_raw.png. Usage: python3 tools/art/ingest.py <card_id> <url or file> [collection]"""
import sys, os, io, subprocess
import numpy as np
from PIL import Image, ImageEnhance

W, H = 512, 716

def load(src):
    if src.startswith('http'):
        data = subprocess.run(['curl', '-sSL', '--retry', '3', src], capture_output=True, check=True).stdout
        return Image.open(io.BytesIO(data)).convert('RGB')
    return Image.open(src).convert('RGB')

def trim_frame(im):
    """The generator sometimes paints a card frame: walk in from each edge while the strip is flat or
    near-black/near-white, then step a little further in."""
    a = np.asarray(im).astype(np.float32)
    h, w, _ = a.shape
    def flat(strip):
        lum = strip.mean(axis=-1)
        return strip.std() < 14 or lum.mean() < 22 or lum.mean() > 238
    t, b, l, r = 0, h, 0, w
    lim_y, lim_x = int(h * 0.12), int(w * 0.12)
    while t < lim_y and flat(a[t:t + 2, l:r]): t += 2
    while h - b < lim_y and flat(a[b - 2:b, l:r]): b -= 2
    while l < lim_x and flat(a[t:b, l:l + 2]): l += 2
    while w - r < lim_x and flat(a[t:b, r - 2:r]): r -= 2
    if t or l or w - r or h - b:
        # a frame was found: also drop its bright inner line
        pad = 14
        t, l = min(t + pad, lim_y + pad), min(l + pad, lim_x + pad)
        b, r = max(b - pad, h - lim_y - pad), max(r - pad, w - lim_x - pad)
    return im.crop((l, t, r, b))

def to_card(im):
    w, h = im.size
    target = W / H
    if w / h > target:
        nw = int(h * target)
        x0 = (w - nw) // 2
        im = im.crop((x0, 0, x0 + nw, h))
    else:
        nh = int(w / target)
        y0 = int((h - nh) * 0.25)   # keep more of the top, where faces are
        im = im.crop((0, y0, w, y0 + nh))
    return im.resize((W, H), Image.LANCZOS)

GRADES = {
    # Porto Âmbar: warm amber light, rich but not oversaturated
    'porto_ambar': dict(warm=(1.04, 1.0, 0.94), sat=1.06, con=1.04),
}

def grade(im, col):
    g = GRADES.get(col)
    if not g:
        return im
    a = np.asarray(im).astype(np.float32) / 255
    a = np.clip(a * np.array(g['warm']), 0, 1)
    im = Image.fromarray((a * 255).astype(np.uint8))
    im = ImageEnhance.Color(im).enhance(g['sat'])
    return ImageEnhance.Contrast(im).enhance(g['con'])

if __name__ == '__main__':
    cid, src = sys.argv[1], sys.argv[2]
    col = sys.argv[3] if len(sys.argv) > 3 else 'porto_ambar'
    root = os.path.join(os.path.dirname(__file__), '..', '..')
    im = grade(to_card(trim_frame(load(src))), col)
    out = os.path.join(root, 'assets', 'art', cid + '_raw.png')
    im.save(out)
    os.makedirs(os.path.join(root, 'tools', 'art', 'src'), exist_ok=True)
    # remember which cards already have their final (generated) art
    gl = os.path.join(root, 'tools', 'art', 'generated.txt')
    done = open(gl).read().split() if os.path.exists(gl) else []
    if cid not in done:
        with open(gl, 'a') as f:
            f.write(cid + '\n')
    print('ok', cid, im.size)
