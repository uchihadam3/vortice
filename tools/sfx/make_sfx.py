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
    arp = [(i * 0.075, bell(NOTE(n), 0.9, 0.35, 1.0, 1.3, 3.5)) for i, n in enumerate((72, 76, 79, 84, 88))]
    save('win', mix(arp + [(0.3, tone(NOTE(60), NOTE(60), 0.9, 0.18, 'tri', 0.05, 3)), (0.3, tone(NOTE(67), NOTE(67), 0.9, 0.14, 'tri', 0.05, 3))]), 0.7, size=0.9, wet=0.3)
    save('lose', mix([(0, tone(NOTE(64), NOTE(64), 0.5, 0.3, 'tri', 0.02, 4)), (0.18, tone(NOTE(60), NOTE(59), 0.8, 0.3, 'tri', 0.02, 3))]), 0.5, size=0.7, wet=0.25)
    fan = [(i * 0.12, bell(NOTE(n), 1.6, 0.3, 1.0, 1.4, 2)) for i, n in enumerate((67, 72, 76, 79, 84))]
    save('victory', mix(fan + [(0.5, tone(NOTE(48), NOTE(48), 2.0, 0.25, 'rich', 0.1, 1.5)), (0.5, tone(NOTE(55), NOTE(55), 2.0, 0.2, 'rich', 0.1, 1.5)), (0.5, tone(NOTE(64), NOTE(64), 2.0, 0.18, 'rich', 0.1, 1.5))]), 0.8, size=1.4, wet=0.35)

OUT = sys.argv[1]
build()
