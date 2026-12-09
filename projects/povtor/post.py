"""Звук + финальная обработка. python post.py cortisol|weights
Звуки считаются кодом (генератор из плагина auto-montage/flat-3d), картинка: свечение,
виньетка, сочность (тот же фильтр, что у flat-3d), увеличение до 1080p."""
import sys, os, re, subprocess, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FLAT = "/opt/auto-montage-files/auto-montage/skills/flat-3d/scripts/flat3d.py"
SR, FPS, DUR = 48000, 30, 10.0
src = open(FLAT, encoding="utf-8").read()
G = {"SR": SR}
exec(src[src.index("def synth():"):src.index("def mix(")], G)
LIB = G["synth"]()
rng = np.random.default_rng(3)


def noise_band(n, lo, hi):
    s = np.fft.rfft(rng.standard_normal(n)); q = np.fft.rfftfreq(n, 1 / SR)
    x = np.fft.irfft(s / (1 + (lo / np.maximum(q, 1)) ** 4) / (1 + (q / hi) ** 4), n)
    return x / np.abs(x).max()


def tone(d, f0, f1, k):
    t = np.arange(int(d * SR)) / SR
    return np.sin(2 * np.pi * np.cumsum(np.linspace(f0, f1, len(t))) / SR) * np.exp(-t * k) * np.minimum(1, t / .003)


N = int(DUR * SR)


def put(buf, t, snd, g=1.0):
    i = int(t * SR); m = min(len(snd), len(buf) - i)
    if m > 0: buf[i:i + m] += snd[:m] * g


def env(n, a, r):
    e = np.ones(n); A = int(a * SR); R = int(r * SR)
    e[:A] = np.linspace(0, 1, A); e[-R:] *= np.linspace(1, 0, R); return e


mode = sys.argv[1]
out = np.zeros(N)
if mode == "cortisol":
    # тихий ночной фон, тиканье, сердце, свист в рентген, золотой звон по нерву
    out += noise_band(N, 60, 400) * .035 * env(N, .5, .6)
    for k in range(10):
        put(out, .45 + k * 1.0, LIB["knock"] * .12, 1)
    for t in (0.3, 1.2, 2.1, 2.75, 3.25, 3.7, 4.1, 4.5, 4.85, 5.2):          # сердце ускоряется
        put(out, t, tone(.18, 70, 45, 18), .55); put(out, t + .17, tone(.16, 62, 40, 20), .35)
    put(out, 2.08, LIB["pop"], .7)                                             # глаза открылись
    put(out, 3.1, LIB["ding"], .25); put(out, 4.4, LIB["ding"], .3)            # блик на стрелке
    put(out, 5.05, LIB["pop"], .5)                                             # появилась лупа
    put(out, 5.6, LIB["whoosh"], 1.1); put(out, 6.05, LIB["whoosh"], .9)        # нырок в рентген
    sw = noise_band(int(1.0 * SR), 1500, 6000) * np.linspace(0, 1, int(1.0 * SR)) ** 2 * .12
    put(out, 7.5, sw)                                                          # скан-линия
    put(out, 8.2, tone(1.2, 900, 1800, 2.5), .18)                              # сигнал по нерву
    put(out, 8.75, LIB["ding"], .55); put(out, 9.05, LIB["ding"], .35)
    put(out, 8.75, tone(1.2, 110, 90, 2), .4)
elif mode == "weights":
    crowd = noise_band(N, 300, 2500) * .07 * (1 + .3 * np.sin(np.arange(N) / SR * 2.1))
    out += crowd
    put(out, 0.0, LIB["whoosh"], 1.6); put(out, .6, LIB["whoosh"], 1.3); put(out, 1.3, LIB["whoosh"], 1.5)
    put(out, 2.2, LIB["ding"], .55); put(out, 2.6, LIB["ding"], .3)            # блеск браслета
    for t in (3.1, 3.65, 4.2, 4.75):                                           # вращение
        put(out, t, LIB["whoosh"], 1.2)
    put(out, 5.35, LIB["thud"], .3)
    put(out, 6.0, LIB["whoosh"], .8)                                           # наезд на лицо
    put(out, 6.4, LIB["whoosh"], 1.5)                                          # замах
    put(out, 6.83, LIB["thud"], 1.3); put(out, 6.83, LIB["knock"], 1.0)        # удар
    put(out, 6.85, tone(1.6, 520, 380, 2.2) + .6 * tone(1.6, 1340, 1210, 3), .45)   # звон металла
    put(out, 6.95, LIB["creak"], .9)                                           # гриф гнётся
    for t in (7.3, 7.55, 7.8, 8.0):                                            # блины падают
        put(out, t, LIB["thud"], .6)
    put(out, 8.74, LIB["pop"], .5)
    put(out, 9.44, LIB["whoosh"], .6)
out = np.tanh(out * 1.2) * .8
wav = os.path.join(HERE, "out", mode + ".wav")
with wave.open(wav, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype("<i2").tobytes())

frames = os.path.join(HERE, "out", mode, "f_%04d.png")
os.makedirs(os.path.join(HERE, "ГОТОВО"), exist_ok=True)
dst = os.path.join(HERE, "ГОТОВО", {"cortisol": "повтор_1_кортизол.mp4", "weights": "повтор_2_утяжелители.mp4"}[mode])
W, H = 1920, 1080
look = (f"[0:v]scale={W}:{H}:flags=lanczos,format=gbrp,split[a][b];[b]scale=iw/4:-2,curves=all='0/0 0.62/0 1/1',gblur=sigma=9,scale={W}:{H}:flags=bilinear[g];"
        f"[a][g]blend=all_mode=screen:all_opacity={0.42 if mode == 'cortisol' else 0.30},vignette=angle=PI/{9 if mode == 'cortisol' else 11},"
        f"eq=saturation={1.05 if mode == 'cortisol' else 1.12}:contrast=1.03,noise=alls=4:allf=t")
font = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
if mode == "cortisol":
    look += f",drawtext=fontfile={font}:text='Pruessner et al., Life Sciences 1997':fontsize=22:fontcolor=white@0.85:x=44:y=h-58:enable='gte(t,5.2)'"
look += ",scale=out_color_matrix=bt709,format=yuv420p[v]"
cmd = ["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-start_number", "1", "-i", frames, "-i", wav, "-filter_complex", look,
       "-map", "[v]", "-map", "1:a", "-frames:v", "300", "-c:v", "libx264", "-crf", "17", "-preset", "medium",
       "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", dst]
p = subprocess.run(cmd, capture_output=True, text=True)
print(p.stderr[-800:] if p.returncode else "Ролик: " + dst)
