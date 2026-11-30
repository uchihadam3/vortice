"""Recruta Vael (v2): a crystal soldier with a tower shield and spear on an ice field under auroras."""
import sys, math
sys.path.insert(0, sys.argv[1])
from sp2 import *

A = Art(seed=101)
C = hexc
L = (0.6, -1)
tones = [C('#1e4a6a'), C('#3e86aa'), C('#76c2dc'), C('#b2e6f4'), C('#eafeff')]
cry = dict(base=tones[2], shadow=tones[1], light=tones[4], deep=tones[0])
steel = dict(base=C('#2e4e62'), shadow=C('#1a3040'), light=C('#5a8aa8'), deep=C('#0c1822'))
A.vgrad(['#020614', '#061028', '#0a1a3a', '#12284a', '#1c3a5a'], 0, 240)
sky_stars(A, 110, 160)
# aurora curtains
for (col, amp, y0, ph) in (('#3affb0', 18, 50, 0), ('#3ad8ff', 14, 80, 2), ('#c06aff', 12, 36, 4)):
    yc = y0 + np.sin(A.X * 0.035 + ph) * amp + np.sin(A.X * 0.09 + ph) * 5
    t = np.clip((A.Y - yc) / 60, 0, 1)
    m = ((A.Y > yc) & (A.Y < yc + 60)) * (1 - t) * (0.55 + 0.45 * np.sin(A.X * 0.25 + ph) ** 2)
    A.img = A.img + C(col) * (m * 0.45)[..., None]
for (x0, h, w) in ((0, 70, 90), (60, 100, 96), (140, 80, 80), (200, 110, 80)):
    A.shade(A.mask([(x0, 240), (x0 + w / 2, 240 - h), (x0 + w, 240)]), C('#2a4a6a'), C('#1a3048'), C('#3a6a8a'), L=(-1, -0.6), s=10, h=3, char=False)
    A.paint(A.mask([(x0 + w / 2, 240 - h), (x0 + w / 2 + 12, 240 - h + 20), (x0 + w / 2 - 4, 240 - h + 16)]), C('#d8f0ff'))
A.vgrad(['#7aaccc', '#94c4dc', '#6a9ac0', '#4a7aa0'], 240, H)
for _ in range(20):
    x, y = A.rnd.uniform(0, W), A.rnd.uniform(246, H)
    pts = [(x, y)]
    for _j in range(6):
        pts.append((pts[-1][0] + A.rnd.uniform(1, 6), pts[-1][1] + A.rnd.uniform(-1, 3)))
    A.paint(A.line_mask(pts, 0.8), C('#3a6a90'))
# ---------------------------------------------------------------- the soldier
cx = 136
for sx in (-1, 1):
    A.shade(A.line_mask([(cx + sx * 18, 280), (cx + sx * 28, H)], 14, 11), **steel, L=L, s=3, h=1.5)
torso = A.mask(smooth([(cx - 46, 290), (cx - 50, 232), (cx - 24, 210), (cx + 24, 210), (cx + 50, 232), (cx + 46, 290)], n=8))
A.shade(torso, **steel, L=L, s=7, h=2.5, ds=16)
for y in (254, 272):
    A.paint(A.line_mask(smooth([(cx - 44, y), (cx, y + 4), (cx + 44, y)], closed=False), 1.4), steel['deep'])
A.glow(cx, 232, 18, C('#9ae8ff'), 0.45)
facet(A, [(cx - 12, 222), (cx + 12, 222), (cx, 246)], tones[3], edge=tones[4])
for sx in (-1, 1):
    A.shade(A.ell(cx + sx * 50, 226, 18, 13, rot=sx * 0.25), **steel, L=L, s=4, h=2)
# spear upright in the right hand
A.paint(A.line_mask([(cx + 78, H), (cx + 92, 36)], 3.2), C('#7a5a3a'))
A.paint(A.line_mask([(cx + 79, H), (cx + 93, 36)], 1.0), C('#b89a6a'))
A.glow(cx + 94, 28, 24, C('#bff4ff'), 0.45)
facet(A, [(cx + 94, 4), (cx + 103, 30), (cx + 94, 44), (cx + 86, 30)], tones[4], edge=C('#ffffff'))
A.shade(A.line_mask([(cx + 56, 236), (cx + 74, 262), (cx + 82, 270)], 13, 11), **steel, L=L, s=3, h=1.5)
fist(A, cx + 84, 268, cry, L, size=1.1, ang=-1.4, thumb_side=1)
# tower shield on the left arm
sh = [(cx - 106, 222), (cx - 46, 214), (cx - 42, 296), (cx - 74, 330), (cx - 104, 296)]
shm = A.mask(sh)
A.shade(shm, C('#3e6e8a'), C('#24485e'), C('#7aaac4'), L=L, s=6, h=2.5, deep=C('#122a3a'), ds=14)
for i in range(len(sh)):
    A.paint(A.line_mask([sh[i], sh[(i + 1) % len(sh)]], 2.0), C('#c8e8f8'))
A.glow(cx - 74, 262, 30, C('#9ae8ff'), 0.45)
facet(A, [(cx - 74, 232), (cx - 58, 264), (cx - 74, 300), (cx - 90, 264)], tones[3], alpha=0.95, edge=tones[4])
facet(A, [(cx - 74, 232), (cx - 58, 264), (cx - 74, 264)], tones[4], alpha=0.9)
# neck and crystal head under a crested helmet
facet(A, [(cx - 8, 184), (cx + 8, 184), (cx + 10, 212), (cx - 10, 212)], tones[2], edge=tones[0])
crystal_head(A, cx, 170, 1.4, tones, eye='#c8faff', look=-1.5)
helm = A.mask(smooth([(cx - 26, 152), (cx - 24, 130), (cx, 118), (cx + 24, 130), (cx + 26, 152), (cx, 144)], n=8))
A.shade(helm, **steel, L=L, s=4, h=2)
A.paint(A.line_mask(smooth([(cx - 26, 152), (cx, 145), (cx + 26, 152)], closed=False), 1.6), steel['light'])
for k in range(11):
    x = cx - 15 + k * 3
    facet(A, [(x - 2, 122), (x, 104 - math.sin(k / 10 * math.pi) * 14), (x + 2, 122)], tones[4], alpha=0.9, edge=tones[1], ew=0.5)
rimlight(A, 1.6, -2.4, '#7affd0', 0.45)
for _ in range(110):
    x, y = A.rnd.uniform(0, W), A.rnd.uniform(0, H)
    A.paint(A.ell(x, y, 0.8, 0.8), C('#ffffff') if A.rnd.random() < 0.5 else C('#c8e8ff'))
A.save(sys.argv[2], colors=100)
