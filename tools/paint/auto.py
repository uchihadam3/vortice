"""Provisional code-painted art for every card that has no final illustration yet.
Each card gets its own scene, palette, accessories and framing from its species, archetype and id, so no two
look the same. Final art from the generator (tools/art/ingest.py) replaces these later.
Usage: python3 tools/paint/auto.py [card ids...]   (no ids: every card without art)"""
import sys, os, json, hashlib, math
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from pt import *
from human import Figure
import scenes as S
from species import vael, ossari, murk, pyrr, nhul

ROOT = os.path.join(os.path.dirname(__file__), '..', '..')
CARDS = {c['id']: c for c in json.load(open(os.path.join(ROOT, 'data', 'cards', 'porto_ambar.json')))}

def H(cid, k, n):
    h = int(hashlib.md5((cid + str(k)).encode()).hexdigest(), 16)
    return h % n

def pick(cid, k, seq):
    return seq[H(cid, k, len(seq))]

def hsv(h, s, v):
    i = int(h * 6) % 6
    f = h * 6 - int(h * 6)
    p, q, t = v * (1 - s), v * (1 - f * s), v * (1 - (1 - f) * s)
    r, g, b = [(v, t, p), (q, v, p), (p, v, t), (p, q, v), (t, p, v), (v, p, q)][i]
    return '#%02x%02x%02x' % (int(r * 255), int(g * 255), int(b * 255))

SCENES = {
    'hum': {'guarda': ['fog_dock', 'storm_sea', 'harbour'], 'mercadores': ['market', 'harbour', 'neon_alley'], 'capitaes': ['storm_sea', 'harbour', 'fog_dock']},
    'vae': {'*': ['crystal_cave', 'aurora', 'light_tower']},
    'oss': {'*': ['hive', 'mine', 'throne']},
    'mur': {'*': ['swamp']},
    'pyr': {'*': ['forge', 'volcano', 'basalt']},
    'nhu': {'*': ['void', 'abyss', 'void_e']},
}

def scene(cv, name, cid):
    if name == 'void_e':
        S.void(cv, eclipse=True)
    elif name == 'swamp':
        S.swamp(cv, night=H(cid, 9, 3) != 0)
    else:
        getattr(S, name)(cv)

def human(cv, c):
    cid = c['id']
    fem = H(cid, 1, 2) == 0
    skin = pick(cid, 2, ['pale', 'warm', 'tan', 'brown', 'deep'])
    coat = hsv(H(cid, 3, 100) / 100, 0.55, 0.42)
    hx = 256 + (H(cid, 4, 60) - 30)
    f = Figure(cv, hx, 300 + H(cid, 5, 30), s=1.12 + H(cid, 6, 20) / 100, turn=(H(cid, 7, 70) - 35) / 100, skin=skin)
    f.torso(coat, width=0.86 if fem else 1.0, collar=c.get('arq') != 'mercadores')
    P = f.P
    if c.get('arq') == 'guarda':
        for sgn in (-1, 1):
            cv.form(cv.mask(ell(*P(sgn * 1.0, 0.98), 52, 30, rot=sgn * 0.3)), '#9aa4b0', shadow='#3a4050', light='#e8f0f8', round_=20, gloss=0.7, cast=0.5)
    if c.get('arq') == 'mercadores':
        sc = hsv(H(cid, 8, 100) / 100, 0.7, 0.75)
        cv.form(cv.mask(spline([P(-0.5, 0.6), P(0, 0.9), P(0.5, 0.6), P(0.55, 0.8), P(0, 1.1), P(-0.55, 0.8)], closed=True, n=8)), sc, round_=14, cast=0.5)
    f.neck()
    f.shirt_collar()
    f.head(jaw=0.9 if fem else 1.05, chin=0.85 if fem else 1.0)
    f.planes()
    eye = pick(cid, 10, ['#3a6aa8', '#5a8a3a', '#7a4a2a', '#2a2a2a', '#8a6ad8', '#c08a2a'])
    f.eyes(iris=eye, look=((H(cid, 11, 10) - 5) / 10, 0), lid=H(cid, 12, 3) / 10, angry=H(cid, 13, 6) / 10,
           lash='#140a08', brow_col='#2a1810', size=1.15 if fem else 1.05)
    f.nose(size=0.85 if fem else 1.05)
    f.mouth(smile=(H(cid, 14, 8) - 2) / 10, lip='#c05a6a' if fem else '#a8645a', width=0.8 if fem else 0.95)
    hc = pick(cid, 15, ['#1a1214', '#4a2a1a', '#8a5a2a', '#d8b060', '#c04a20', '#e8e4e0', '#3a2a5a'])
    style = pick(cid, 16, ['long', 'bun', 'swept'] if fem else ['short', 'swept', 'spiky', 'short'])
    f.hair(style, hc)
    if not fem and H(cid, 17, 4) == 0:
        f.beard(hc)

def paint(cid):
    c = CARDS[cid]
    cv = Canvas(seed=H(cid, 0, 10000))
    if c['t'] != 'ser':
        return support(cv, c)
    sp = c['s']
    opts = SCENES[sp].get(c.get('arq'), SCENES[sp].get('*'))
    scene(cv, pick(cid, 20, opts), cid)
    x = 256 + (H(cid, 21, 50) - 25)
    y = 290 + H(cid, 22, 40)
    s = 0.95 + H(cid, 23, 20) / 100
    seed = H(cid, 24, 1000)
    if sp == 'hum':
        human(cv, c)
    elif sp == 'vae':
        hue = pick(cid, 25, [('#5fd6f0', '#0e4a6a', '#e8ffff', '#bff8ff'), ('#9ad8ff', '#1a3a7a', '#f0f8ff', '#d0e8ff'),
                             ('#c8a0ff', '#3a1a6a', '#f4e8ff', '#e0c8ff'), ('#80f0d0', '#0e5a4a', '#e8fff8', '#c0fff0')])
        if cid in ('selene',):
            hue = ('#3a3a5a', '#0a0a1a', '#8a8ab0', '#c0b0ff')
        if cid in ('prismatico',):
            hue = ('#ff9ad8', '#6a1a5a', '#fff0fa', '#ffd0f0')
        vael(cv, x, y, s, {'col': hue[0], 'dark': hue[1], 'light': hue[2], 'glow': hue[3], 'seed': seed,
                           'halo': H(cid, 26, 3) == 0, 'crown': '#ffe080' if c['r'] in 'RL' and H(cid, 27, 2) else None,
                           'veil': '#1a1030' if cid == 'selene' else None})
    elif sp == 'oss':
        oss_col = pick(cid, 25, [('#e08a2c', '#5a2a08', '#ffd080'), ('#c86a1a', '#4a1a04', '#ffb060'), ('#d8a030', '#5a3a08', '#fff0a0'), ('#a85a2a', '#3a1404', '#e8a070')])
        ossari(cv, x, y, s, {'col': oss_col[0], 'dark': oss_col[1], 'light': oss_col[2], 'seed': seed,
                             'eye': pick(cid, 26, ['#40d0a0', '#40a0ff', '#ff4a6a', '#a0ff40', '#ffd040']),
                             'goggles': c.get('arq') == 'mineradores' and H(cid, 27, 2) == 0,
                             'arms4': cid in ('general', 'cuidadora') or H(cid, 28, 5) == 0,
                             'crown': c['r'] in 'RL' and H(cid, 29, 2) == 0,
                             'armor': '#6a5a4a' if cid in ('general', 'guarda_favo', 'colosso_oss') else None})
    elif sp == 'mur':
        mc = pick(cid, 25, [('#5ab85a', '#1e5a28', '#b8f08a'), ('#3a9a6a', '#0e4a2a', '#90e0b0'), ('#8ab840', '#3a5a10', '#d0f080'), ('#4a8a8a', '#143a3a', '#90d0d0')])
        hat = c.get('arq') == 'ladroes' and H(cid, 26, 2) == 0
        murk(cv, x, y + 20, s, {'col': mc[0], 'dark': mc[1], 'light': mc[2], 'seed': seed, 'fat': 1.0 + H(cid, 27, 25) / 100,
                                'tophat': pick(cid, 28, ['#2a1a2a', '#3a2010', '#1a2a3a']) if hat else None,
                                'vest': hsv(H(cid, 29, 100) / 100, 0.5, 0.5) if c.get('arq') == 'ladroes' else None,
                                'hood': '#3a2a4a' if c.get('arq') == 'veneno' and H(cid, 30, 2) == 0 else None,
                                'scarf': hsv(H(cid, 31, 100) / 100, 0.6, 0.7) if H(cid, 32, 3) == 0 else None,
                                'crown': '#ffd040' if cid in ('rainha_lirios',) else None,
                                'monocle': cid in ('cobradora', 'receptador'), 'lid': H(cid, 33, 5) / 10,
                                'eye': pick(cid, 34, ['#ffd040', '#ff8a30', '#e0ff60', '#ff6a8a'])})
    elif sp == 'pyr':
        lava = pick(cid, 25, [('#ff6a20', '#ffd060'), ('#ff4a10', '#ffb040'), ('#ff8a30', '#fff0a0')])
        if cid == 'kaelos':
            lava = ('#3a8aff', '#c0e8ff')
        pyrr(cv, x, y, s, {'lava': lava[0], 'hot': lava[1], 'seed': seed,
                           'flame': (lava[0] if cid != 'kaelos' else '#4aa0ff') if H(cid, 26, 2) == 0 or cid in ('incendiaria', 'kaelos', 'ignis') else None,
                           'cape': '#8a1a10' if cid in ('ignis',) or H(cid, 27, 6) == 0 else None,
                           'anger': H(cid, 28, 3) / 2, 'grin': H(cid, 29, 2)})
    elif sp == 'nhu':
        nc = pick(cid, 25, [('#b685ff', '#2e175e', '#f0e0ff', '#e0b0ff'), ('#7a9aff', '#1a2a6a', '#e0e8ff', '#b0c8ff'),
                            ('#ff85d0', '#5e174a', '#ffe0f4', '#ffb0e8'), ('#85e0ff', '#174a5e', '#e0f8ff', '#b0f0ff')])
        nhul(cv, x, y - 20, s, {'col': nc[0], 'dark': nc[1], 'light': nc[2], 'glow': nc[3], 'seed': seed,
                                'tentacles': 7 + H(cid, 26, 5), 'hood': '#1a0e2a' if cid in ('silente', 'ordem', 'portal') else None,
                                'closed': cid in ('silente', 'sonhador'), 'tophat': '#14081e' if cid == 'ilusionista' else None,
                                'crown': '#ffe0a0' if cid in ('velamina', 'nyxthal') else None})
    cv.sparkles(25, (0, 0, 512, 500), ['#ffffff', '#ffe8c0'], r=(0.5, 1.5), k=0.7)
    cv.vignette(0.4)
    cv.grade('#1e1030', '#fff0d8', k=0.15)
    return cv

def support(cv, c):
    """Tática / Artefato / Local: the place or object, painted big and glowing."""
    cid = c['id']
    t = c['t']
    sc = {'a_muralha': 'harbour', 'a_prisma': 'crystal_cave', 'a_favo': 'hive', 'a_caldeirao': 'swamp', 'a_bigorna': 'forge',
          'a_lente': 'void', 'a_ampulheta': 'throne', 'a_amuleto': 'market', 'l_cais': 'harbour', 'l_pantano': 'swamp',
          'l_vulcao': 'volcano', 'l_vazio': 'void_e', 't_eclipse': 'void_e', 't_nevoa': 'swamp', 't_tempestade': 'aurora',
          't_presa': 'swamp', 't_emboscada': 'swamp', 't_furto': 'neon_alley', 't_dobro': 'market', 't_retirada': 'neon_alley',
          't_sabotagem': 'throne', 't_maldicao': 'abyss'}.get(cid)
    if sc is None:
        sc = pick(cid, 40, ['fog_dock', 'light_tower', 'crystal_cave', 'market', 'storm_sea', 'basalt'])
    scene(cv, sc, cid)
    col = {'tatica': '#c080ff', 'artefato': '#ffc860', 'local': '#60e0b0'}[t]
    cx, cy = 256, 300
    if t != 'local':
        cv.glow(cx, cy, 200, col, 0.6)
        cv.rays(cx, cy, 10, col, 0.3, spread=3.14, ang0=0, length=300)
        ring = cv.mask(ell(cx, cy, 120, 120)) - cv.mask(ell(cx, cy, 112, 112))
        cv.add(np.clip(ring, 0, 1), C(col), 0.9)
        for k in range(12):
            a = k * math.pi / 6
            cv.fill(cv.mask(ell(cx + math.cos(a) * 140, cy + math.sin(a) * 140, 5, 5)), C(col), 0.9)
        symbol(cv, cid, t, cx, cy, col)
    cv.sparkles(50, (0, 0, 512, 600), ['#ffffff', col], r=(0.6, 1.8), k=0.9)
    cv.vignette(0.4)
    cv.grade('#1e1030', '#fff0d8', k=0.15)
    return cv

def symbol(cv, cid, t, cx, cy, col):
    """A big emblem for each support card, so they read apart at a glance."""
    G = lambda pts, c=col, r=20: cv.form(cv.mask(pts), c, round_=r, gloss=0.8, cast=0.5, rim=0.4)
    k = H(cid, 41, 6)
    if t == 'artefato':
        if cid == 'a_ampulheta':
            G([(cx - 60, cy - 90), (cx + 60, cy - 90), (cx + 8, cy), (cx + 60, cy + 90), (cx - 60, cy + 90), (cx - 8, cy)], '#ffc860')
        elif cid == 'a_lente':
            G(ell(cx, cy, 80, 80), '#b685ff', 40)
            G(ell(cx, cy, 50, 50), '#e8d8ff', 30)
        elif cid == 'a_amuleto':
            G([(cx, cy - 90), (cx + 30, cy - 30), (cx + 90, cy), (cx + 30, cy + 30), (cx, cy + 90), (cx - 30, cy + 30), (cx - 90, cy), (cx - 30, cy - 30)], '#ffd060')
        elif cid == 'a_muralha':
            for i in range(4):
                for j in range(3):
                    G([(cx - 100 + i * 50 + (j % 2) * 25, cy - 60 + j * 40), (cx - 54 + i * 50 + (j % 2) * 25, cy - 60 + j * 40),
                       (cx - 54 + i * 50 + (j % 2) * 25, cy - 24 + j * 40), (cx - 100 + i * 50 + (j % 2) * 25, cy - 24 + j * 40)], '#c8a070', 10)
        else:
            gem = {'a_prisma': '#80f0ff', 'a_favo': '#ffb030', 'a_caldeirao': '#60d060', 'a_bigorna': '#ff6a30'}.get(cid, col)
            G([(cx - 70, cy - 30), (cx - 40, cy - 80), (cx + 40, cy - 80), (cx + 70, cy - 30), (cx, cy + 90)], gem, 30)
    else:
        shapes = [
            lambda: G([(cx + 20, cy - 100), (cx - 50, cy + 10), (cx - 5, cy + 10), (cx - 25, cy + 100), (cx + 50, cy - 20), (cx + 5, cy - 20)]),
            lambda: G(ell(cx, cy, 70, 90), col, 40),
            lambda: G([(cx, cy - 100), (cx + 87, cy - 50), (cx + 87, cy + 50), (cx, cy + 100), (cx - 87, cy + 50), (cx - 87, cy - 50)]),
            lambda: G([(cx - 90, cy - 20), (cx + 40, cy - 20), (cx + 40, cy - 60), (cx + 100, cy), (cx + 40, cy + 60), (cx + 40, cy + 20), (cx - 90, cy + 20)]),
            lambda: G([(cx, cy - 100), (cx + 30, cy - 30), (cx + 100, cy - 30), (cx + 45, cy + 15), (cx + 65, cy + 90), (cx, cy + 45), (cx - 65, cy + 90), (cx - 45, cy + 15), (cx - 100, cy - 30), (cx - 30, cy - 30)]),
            lambda: [G(ell(cx - 35, cy, 55, 55), col, 30), G(ell(cx + 35, cy, 55, 55), '#ffffff', 30)],
        ]
        shapes[k]()

if __name__ == '__main__':
    ids = sys.argv[1:]
    if not ids:
        ids = [cid for cid in CARDS if not os.path.exists(os.path.join(ROOT, 'assets', 'art', cid + '_raw.png'))]
    for cid in ids:
        cv = paint(cid)
        cv.save(os.path.join(ROOT, 'assets', 'art', cid + '_raw.png'))
        print('pintada', cid, flush=True)
