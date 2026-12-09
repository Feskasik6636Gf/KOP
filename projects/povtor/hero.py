"""Наш герой «Тото»: круглая кремовая голова, три волоска-хохолка, лицо тушью.
Свой дизайн — не копия чужого персонажа."""
import math
from lib import *

SKIN = hexc("#F1E7DA")


def face_sets(head, r=1.0, w=0.045):
    """Все выражения лица; включаются через show()."""
    F = {}
    g = lambda n: empty(n, parent=head)

    # спит: дуги вниз + приоткрытый рот
    s = g("f_sleep"); F["sleep"] = s
    for sx in (-1, 1):
        line("sl_eye", on_sphere(arc2(0.33 * sx, 0.14, 0.17, 0.09, 200, 340), r), w, parent=s)
    line("sl_m", on_sphere(arc2(0.0, -0.33, 0.07, 0.08, 0, 360, 20), r), w * 0.8, parent=s, cyclic=True)

    # проснулся: круглые глаза, зрачки, брови вверх
    o = g("f_open"); F["open"] = o
    for sx in (-1, 1):
        line("op_eye", on_sphere(arc2(0.33 * sx, 0.12, 0.17, 0.17, 0, 360, 32), r), w, parent=o, cyclic=True)
        line("op_brow", on_sphere(smooth_pts([(0.18 * sx, 0.42), (0.33 * sx, 0.47), (0.5 * sx, 0.44)], 6), r), w * 1.1, parent=o)
        p = on_sphere([(0.3 * sx + 0.02, 0.15)], r, 0.02)[0]
        sphere("op_pup", 0.045, p, emit("pup", (0.05, 0.045, 0.08)), parent=o, seg=12)
    line("op_m", on_sphere([(-0.09, -0.36), (0.09, -0.34)], r), w * 0.9, parent=o)

    # широко: большие глаза, крошечные зрачки
    d = g("f_wide"); F["wide"] = d
    for sx in (-1, 1):
        line("wd_eye", on_sphere(arc2(0.34 * sx, 0.12, 0.21, 0.22, 0, 360, 32), r), w, parent=d, cyclic=True)
        line("wd_brow", on_sphere(smooth_pts([(0.16 * sx, 0.52), (0.34 * sx, 0.59), (0.54 * sx, 0.55)], 6), r), w * 1.1, parent=d)
        p = on_sphere([(0.34 * sx, 0.12)], r, 0.02)[0]
        sphere("wd_pup", 0.035, p, emit("pup", (0.05, 0.045, 0.08)), parent=d, seg=12)
    line("wd_m", on_sphere(arc2(0.0, -0.36, 0.06, 0.05, 0, 360, 16), r), w * 0.8, parent=d, cyclic=True)

    # сердит: брови вниз к центру, глаза-полукруги, рот прямой
    a = g("f_angry"); F["angry"] = a
    for sx in (-1, 1):
        line("an_brow", on_sphere([(0.12 * sx, 0.25), (0.5 * sx, 0.40)], r), w * 1.5, parent=a)
        line("an_eye", on_sphere(arc2(0.31 * sx, 0.12, 0.12, 0.10, 180, 360, 16) + [(0.31 * sx - 0.12, 0.12)], r), w, parent=a)
        p = on_sphere([(0.29 * sx, 0.07)], r, 0.02)[0]
        sphere("an_pup", 0.05, p, emit("pup", (0.05, 0.045, 0.08)), parent=a, seg=12)
    line("an_m", on_sphere([(-0.13, -0.36), (0.13, -0.36)], r), w, parent=a)
    return F


def head(name, loc=(0, 0, 0), parent=None, r=1.0, outline=0.045):
    root = empty(name, loc, parent=parent)
    h = sphere(name + "_skull", r, (0, 0, 0), toon("hero_skin", SKIN, 0.72, spec=(1, 0.99, 0.97)), outline=outline, parent=root)
    # хохолок: три волоска
    for i, (ang, ln) in enumerate(((-28, 0.28), (0, 0.36), (26, 0.26))):
        a = math.radians(ang)
        base = (r * 0.98 * math.sin(a), 0, r * 0.98 * math.cos(a))
        tip = (base[0] + ln * math.sin(a * 1.4), 0, base[2] + ln * math.cos(a * 1.4))
        mid = ((base[0] + tip[0]) / 2 + 0.05, 0, (base[2] + tip[2]) / 2 + 0.03)
        line("tuft", smooth_pts([base, mid, tip], 5), 0.03, parent=root)
    F = face_sets(root, r)
    return root, F


def set_face(F, f, which):
    for k, g in F.items():
        show(g, [(f, k == which)])
