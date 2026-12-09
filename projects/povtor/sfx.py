"""Генератор звуков (из плагина auto-montage, flat-3d)."""
import numpy as np
SR = 48000


def synth():
    """Все эффекты посчитаны здесь, чужих записей нет."""
    import numpy as np
    rng = np.random.default_rng(5); T = lambda d: np.arange(int(d * SR)) / SR

    def band(n, lo, hi):
        s = np.fft.rfft(rng.standard_normal(n)); q = np.fft.rfftfreq(n, 1 / SR); x = np.fft.irfft(s / (1 + (lo / np.maximum(q, 1)) ** 4) / (1 + (q / hi) ** 4), n)
        return x / np.abs(x).max()

    def tone(d, f0, f1, g, k):
        x = T(d); return np.sin(2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-x * g)) / SR) * np.exp(-x * k) * np.minimum(1, x / .002)
    x = T(.3); a = T(.35); e = np.exp(-((a - .2) / .07) ** 2); s = T(.6); c = T(.5)
    return {"pop": .6 * tone(.14, 320, 780, -0 + 22, 30), "step": .5 * tone(.1, 140, 80, 40, 45) + .22 * band(int(.1 * SR), 300, 2200) * np.exp(-T(.1) * 60),
            "thud": .9 * tone(.3, 170, 55, 28, 14) + .35 * band(len(x), 200, 1800) * np.exp(-x * 40), "knock": .7 * tone(.16, 420, 240, 60, 34) + .4 * band(int(.16 * SR), 600, 3800) * np.exp(-T(.16) * 70),
            "whoosh": .5 * e * band(len(a), 300, 2400), "ding": sum(g * tone(1.1, q, q, 1, k) for q, g, k in ((1046, .4, 4), (2093, .2, 6), (3140, .08, 9))),
            "splash": .5 * band(len(s), 500, 5000) * np.exp(-s * 7) * np.minimum(1, s / .02), "creak": .25 * np.sign(np.sin(2 * np.pi * np.cumsum(38 + 26 * np.sin(c * 7)) / SR)) * band(len(c), 500, 1500) * np.sin(np.pi * c / .5)}


