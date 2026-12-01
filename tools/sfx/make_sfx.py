"""Vórtice sound effects, synthesized offline: layered tones, shaped noise and a small room reverb."""
import sys, wave, math
import numpy as np

SR = 44100
rng = np.random.default_rng(7)

def t(d):
    return np.arange(int(SR * d)) / SR

def env(n, a=0.005, d=0.3, curve=4.0):
    x = np.arange(n) / SR
    e = np.minimum(1, x / max(a, 1e-4)) * np.exp(-np.maximum(0, x - a) * curve / max(d, 1e-4))
    return e

def bell(f, d, gain=0.4, ratio=1.4, index=2.0, decay=3.0):
    x = t(d)
    mod = np.sin(2 * np.pi * f * ratio * x) * index * np.exp(-x * decay * 1.5)
    return np.sin(2 * np.pi * f * x + mod) * env(len(x), 0.002, d, decay) * gain

def tone(f0, f1, d, gain=0.4, kind='sine', a=0.004, decay=4.0):
    x = t(d)
    f = f0 * (f1 / f0) ** (x / d)
    ph = 2 * np.pi * np.cumsum(f) / SR
    if kind == 'sine':
        w = np.sin(ph)
    elif kind == 'tri':
        w = 2 / np.pi * np.arcsin(np.sin(ph))
    else:
        w = np.sin(ph) + 0.3 * np.sin(2 * ph) + 0.15 * np.sin(3 * ph)
    return w * env(len(x), a, d, decay) * gain

def noise(d, lo, hi, gain=0.3, a=0.002, decay=6.0, sweep=None):
    """Band-passed noise; sweep=(lo2, hi2) moves the band over time (done in chunks)."""
    n = int(SR * d)
    w = rng.standard_normal(n)
    if sweep is None:
        out = _band(w, lo, hi)
    else:
        out = np.zeros(n)
        k = 24
        size = n // k + 1
        for i in range(k):
            s0, s1 = i * size, min(n, (i + 1) * size + 256)
            fr = i / (k - 1)
            seg = _band(w[s0:s1], lo + (sweep[0] - lo) * fr, hi + (sweep[1] - hi) * fr)
            win = np.ones(len(seg))
            if i > 0:
                win[:256] = np.linspace(0, 1, 256)[:len(seg)]
            out[s0:s1] = out[s0:s1] * (1 - win) + seg * win if i > 0 else seg
    out = out / (np.max(np.abs(out)) + 1e-9)
    return out * env(n, a, d, decay) * gain

def _band(w, lo, hi):
    F = np.fft.rfft(w)
    fr = np.fft.rfftfreq(len(w), 1 / SR)
    g = 1 / (1 + (lo / np.maximum(fr, 1)) ** 4) / (1 + (fr / hi) ** 4)
    return np.fft.irfft(F * g, len(w))

def mix(parts, total=None):
    """parts: list of (start_seconds, signal)."""
    L = max(int(st * SR) + len(sig) for st, sig in parts)
    out = np.zeros(L if total is None else max(L, int(total * SR)))
    for st, sig in parts:
        i = int(st * SR)
        out[i:i + len(sig)] += sig
    return out

def reverb(x, size=0.45, wet=0.22, damp=6.0):
    n = int(SR * size)
    ir = rng.standard_normal(n) * np.exp(-np.arange(n) / SR * damp)
    ir = _band(ir, 200, 7000)
    ir /= np.sqrt(np.sum(ir ** 2)) + 1e-9
    L = len(x) + n
    y = np.fft.irfft(np.fft.rfft(x, L * 2) * np.fft.rfft(ir, L * 2), L * 2)[:L]
    out = np.concatenate([x, np.zeros(n)]) + y * wet
    return out

def save(name, x, peak=0.85, rv=True, size=0.45, wet=0.22):
    if rv:
        x = reverb(x, size, wet)
    fade = min(len(x), int(SR * 0.02))
    x[-fade:] *= np.linspace(1, 0, fade)
    x = x / (np.max(np.abs(x)) + 1e-9) * peak
    data = (x * 32767).astype(np.int16)
    with wave.open(f"{OUT}/{name}.wav", 'wb') as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR)
        f.writeframes(data.tobytes())
    print('[sfx]', name, round(len(x) / SR, 2), 's')

NOTE = lambda n: 440 * 2 ** ((n - 69) / 12)

def brass(f, d, gain=0.35, vib=0.0, bright=1.0, a=0.03, rel=0.12):
    """Brass-like tone: harmonics fade in as the note opens, slight vibrato."""
    x = t(d)
    ph = 2 * np.pi * np.cumsum(f * (1 + vib * np.sin(2 * np.pi * 5.5 * x) * np.minimum(1, x / 0.15))) / SR
    open_ = np.minimum(1, x / a)
    w = np.zeros_like(x)
    for h in range(1, 12):
        amp = (1 / h) * np.clip(open_ * bright * 1.6 - (h - 1) * 0.12, 0, 1)
        w += np.sin(ph * h) * amp
    e = np.minimum(1, x / 0.012) * np.clip((d - x) / rel, 0, 1)
    return w * e * gain

def drum(d=0.35, gain=0.8, f0=140, f1=50):
    return mix([(0, tone(f0, f1, d, gain, 'sine', 0.001, 9)), (0, noise(0.08, 200, 3000, gain * 0.4, 0.001, 30))])

def chord(notes, d, gain=0.25, **k):
    return mix([(0, brass(NOTE(n), d, gain, **k)) for n in notes])

def pluck(f, d, gain=0.4, bright=0.5, decay=0.996):
    """Karplus-Strong plucked string: sounds like a real harp or guitar string."""
    n = int(SR * d)
    p = max(2, int(SR / f))
    rng2 = np.random.default_rng(int(f * 10))
    buf = rng2.uniform(-1, 1, p)
    # soften the excitation for a warmer, harp-like attack
    for _ in range(int((1 - bright) * 4)):
        buf = 0.5 * (buf + np.roll(buf, 1))
    out = np.zeros(n)
    for i in range(n):
        v = buf[i % p]
        out[i] = v
        buf[i % p] = decay * 0.5 * (v + buf[(i + 1) % p])
    env_ = np.minimum(1, np.arange(n) / (SR * 0.002))
    return out * env_ * gain

def marimba(f, d, gain=0.4):
    x = t(d)
    w = np.sin(2 * np.pi * f * x) + 0.35 * np.sin(2 * np.pi * f * 4.0 * x) * np.exp(-x * 18) + 0.12 * np.sin(2 * np.pi * f * 9.9 * x) * np.exp(-x * 40)
    return w * np.exp(-x * 5.5) * np.minimum(1, x / 0.003) * gain

def spad(notes, d, gain=0.12, a=0.25):
    x = t(d)
    w = 0
    for n in notes:
        f = NOTE(n)
        for det in (-0.004, 0.0, 0.004):
            w = w + np.sin(2 * np.pi * f * (1 + det) * x) + 0.3 * np.sin(4 * np.pi * f * (1 + det) * x)
    env_ = np.minimum(1, x / a) * np.minimum(1, (d - x) / 0.6)
    return w / (len(notes) * 3) * env_ * gain

def build():
    # cards
    save('card_slide', mix([(0, noise(0.22, 900, 4500, 0.5, 0.03, 9, sweep=(1600, 7000)))]), 0.6, size=0.2, wet=0.1)
    save('card_place', mix([(0, noise(0.07, 1200, 6000, 0.7, 0.001, 40)), (0, tone(170, 90, 0.12, 0.6, decay=28)), (0.004, noise(0.05, 300, 900, 0.4, 0.001, 50))]), 0.8, size=0.25, wet=0.12)
    save('card_flip', mix([(0, noise(0.05, 2500, 9000, 0.6, 0.001, 50)), (0.045, noise(0.06, 1500, 6000, 0.5, 0.001, 40))]), 0.65, size=0.2, wet=0.1)
    save('shuffle', mix([(i * 0.028 + rng.uniform(0, 0.01), noise(0.03, 2000, 8000, rng.uniform(0.3, 0.6), 0.001, 70)) for i in range(26)]), 0.6, size=0.25, wet=0.1)
    save('hover', noise(0.05, 3000, 9000, 0.4, 0.002, 50), 0.35, rv=False)
    save('ui', mix([(0, bell(NOTE(84), 0.15, 0.4, 2.0, 1.0, 30)), (0, noise(0.01, 3000, 9000, 0.2, 0.001, 200))]), 0.5, size=0.2, wet=0.12)
    # turn and reveal
    save('your_turn', mix([(0, bell(NOTE(76), 0.7, 0.4, 1.0, 1.2, 5)), (0.12, bell(NOTE(83), 0.9, 0.4, 1.0, 1.2, 4))]), 0.55)
    shimmer = [(i * 0.035, bell(NOTE(84 + [0, 4, 7, 11, 12, 16][i % 6]), 0.9, 0.18, 3.0, 1.5, 4)) for i in range(10)]
    save('reveal', mix(shimmer + [(0, noise(0.6, 2000, 9000, 0.12, 0.25, 4, sweep=(4000, 12000)))]), 0.6, size=0.8, wet=0.35)
    # effects
    save('magic', mix([(0, tone(300, 900, 0.5, 0.3, 'rich', 0.05, 4)), (0.05, noise(0.5, 3000, 10000, 0.12, 0.1, 5))] + [(0.1 + i * 0.05, bell(NOTE(88 + i * 2), 0.4, 0.08, 2.5, 1, 6)) for i in range(5)]), 0.6, size=0.7, wet=0.3)
    save('tick_up', mix([(0, bell(NOTE(79), 0.35, 0.35, 2.0, 1.2, 9)), (0.07, bell(NOTE(86), 0.45, 0.35, 2.0, 1.2, 8))]), 0.55, size=0.5, wet=0.25)
    bub = [(rng.uniform(0, 0.55), tone(rng.uniform(300, 700), rng.uniform(120, 250), 0.08, 0.25, 'sine', 0.003, 25)) for _ in range(14)]
    save('poison', mix(bub + [(0, noise(0.6, 150, 900, 0.35, 0.05, 4))]), 0.7, size=0.4, wet=0.2)
    save('whoosh', noise(0.32, 300, 1500, 0.7, 0.12, 7, sweep=(1500, 7000)), 0.7, size=0.3, wet=0.15)
    save('impact', mix([(0, tone(110, 38, 0.45, 0.9, 'sine', 0.002, 7)), (0, noise(0.12, 1500, 9000, 0.6, 0.001, 25)), (0.01, noise(0.5, 80, 600, 0.5, 0.005, 7))]), 0.9, size=0.6, wet=0.28)
    tinks = [(rng.uniform(0, 0.35), bell(rng.uniform(2500, 5500), 0.3, 0.12, 2.7, 1.5, 12)) for _ in range(10)]
    save('shatter', mix(tinks + [(0, noise(0.3, 3000, 12000, 0.5, 0.001, 14))]), 0.75, size=0.5, wet=0.25)
    save('glass_clink', mix([(0, bell(1760, 1.0, 0.4, 2.76, 2.0, 3)), (0.004, bell(2637, 0.9, 0.25, 2.76, 1.6, 3.5)), (0, noise(0.05, 4000, 12000, 0.2, 0.001, 60))]), 0.65, size=0.8, wet=0.35)
    save('eclipse', mix([(0, tone(55, 41, 2.2, 0.7, 'rich', 0.2, 1.6)), (0, bell(110, 2.2, 0.3, 1.41, 3, 1.6)), (0.1, noise(1.8, 100, 800, 0.2, 0.6, 2))]), 0.8, size=1.2, wet=0.35)
    save('relic', mix([(i * 0.09, bell(NOTE(n), 1.3, 0.3, 1.0, 1.4, 2.5)) for i, n in enumerate((72, 76, 79, 84))] + [(0, tone(NOTE(48), NOTE(48), 1.4, 0.2, 'tri', 0.2, 2))]), 0.7, size=1.0, wet=0.35)
    # points and results
    save('coin', mix([(0, bell(NOTE(88), 0.5, 0.45, 2.0, 1.4, 7)), (0.05, bell(NOTE(93), 0.6, 0.4, 2.0, 1.2, 6)), (0, noise(0.02, 5000, 12000, 0.25, 0.001, 150))]), 0.6, size=0.4, wet=0.2)
    # round won: a quick, happy rising harp arpeggio with marimba, ending on a bright bell
    arp = (72, 76, 79, 84)
    parts = [(i * 0.075, pluck(NOTE(n), 1.6, 0.42, 0.6)) for i, n in enumerate(arp)]
    parts += [(i * 0.075, marimba(NOTE(n), 0.9, 0.22)) for i, n in enumerate(arp)]
    parts += [(0.3, bell(NOTE(91), 1.6, 0.18, 2.0, 1.2, 2.5)), (0.3, spad((60, 64, 67), 1.4, 0.10, 0.08))]
    save('win', mix(parts), 0.8, size=0.8, wet=0.3)
    # round lost: two soft notes falling, calm (you lost the round, not the game)
    parts = [(0, marimba(NOTE(67), 0.8, 0.3)), (0, pluck(NOTE(67), 1.2, 0.25, 0.3)),
             (0.22, marimba(NOTE(62), 1.2, 0.3)), (0.22, pluck(NOTE(55), 1.6, 0.25, 0.3)), (0.22, spad((50, 53, 57), 1.4, 0.07, 0.1))]
    save('lose', mix(parts), 0.5, size=0.8, wet=0.3)
    # tie: the same note twice, open and undecided
    save('tie', mix([(0, pluck(NOTE(71), 1.0, 0.35, 0.5)), (0.2, pluck(NOTE(71), 1.2, 0.35, 0.5)), (0.2, marimba(NOTE(74), 0.8, 0.15))]), 0.55, size=0.7, wet=0.3)
    # match won: harp glissando up, a little marimba melody and a full major chord under shimmering bells
    parts = [(i * 0.035, pluck(NOTE(n), 1.8, 0.28, 0.6)) for i, n in enumerate((60, 62, 64, 65, 67, 69, 71, 72, 74, 76, 77, 79, 81, 83, 84))]
    mel = ((0.6, 79), (0.8, 84), (1.0, 88), (1.25, 91))
    parts += [(st, marimba(NOTE(n), 1.2, 0.3)) for st, n in mel]
    parts += [(st, pluck(NOTE(n - 12), 1.6, 0.25, 0.5)) for st, n in mel]
    parts += [(1.25, spad((48, 55, 60, 64, 67), 2.6, 0.16, 0.15))]
    parts += [(1.3 + i * 0.06, bell(NOTE(84 + [0, 4, 7, 12, 16, 19][i]), 1.6, 0.1, 2.5, 1, 3)) for i in range(6)]
    save('victory', mix(parts), 0.85, size=1.2, wet=0.32)
    # ---- intro: studio logo (warm swell and a soft chime), cinematic rise, and the title hit
    pad = [(0, tone(NOTE(n), NOTE(n), 4.5, 0.12, 'tri', 1.6, 0.6)) for n in (48, 55, 60, 64, 67)]
    chime = [(1.9 + i * 0.11, bell(NOTE(n), 2.6, 0.16, 1.0, 1.3, 1.6)) for i, n in enumerate((79, 84, 88, 91))]
    save('studio', mix(pad + chime + [(0, noise(3.5, 2000, 8000, 0.05, 1.5, 1.2, sweep=(3000, 11000)))]), 0.7, size=1.6, wet=0.45)
    drone = [(0, tone(NOTE(n), NOTE(n) * 1.003, 9.0, 0.16, 'rich', 2.5, 0.25)) for n in (36, 43, 48)]
    rise = [(5.5, noise(3.5, 200, 2000, 0.25, 3.0, 0.4, sweep=(1500, 9000)))]
    sparks = [(1.0 + i * 0.6, bell(NOTE(84 + [0, 7, 12, 4, 16, 11, 19, 14][i % 8]), 2.0, 0.07, 3.0, 1.4, 2.2)) for i in range(12)]
    save('cine', mix(drone + rise + sparks), 0.75, size=1.8, wet=0.4)
    hit = [(0, drum(1.4, 1.0, 90, 32)), (0, noise(1.6, 60, 400, 0.5, 0.003, 2.2)), (0, chord((36, 43, 48, 55, 60, 64), 3.5, 0.12, vib=0.003, bright=1.15, a=0.02, rel=1.2))]
    hit += [(0.05 + i * 0.05, bell(NOTE(84 + [0, 4, 7, 12, 16, 19, 24][i]), 2.4, 0.09, 2.5, 1, 2)) for i in range(7)]
    save('title_hit', mix(hit), 0.9, size=2.0, wet=0.4)

OUT = sys.argv[1]
build()
