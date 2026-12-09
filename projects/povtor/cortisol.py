"""Ролик 1, 0–10 с: 4:58 утра, глаза открываются, стрелка прибора ползёт вверх,
лупа — рентген — надпочечники загораются, по нерву бежит сигнал."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from hero import head, set_face, SKIN

out, F0, F1, SCALE, ONLY = args()
reset(samples=16, world=hexc("#141026"))
random.seed(4)
C = hexc

# ================= спальня =================
plane("floor", (30, 30), (0, 0, 0), toon("floor", C("#3B2F4F"), 0.6))
plane("wall", (30, 8), (0, 3.2, 4), toon("wall", C("#4B3F69"), 0.6), rot=(90, 0, 0))
plane("wallL", (12, 8), (-6.5, 0, 4), toon("wall2", C("#3E3459"), 0.6), rot=(90, 0, 90))
# окно с жалюзи
box("winframe", (2.6, 0.08, 1.9), (1.75, 3.15, 2.0), toon("winfr", C("#5C5480"), 0.7), bevel=0.02)
box("glass", (2.35, 0.05, 1.7), (1.75, 3.1, 2.0), emit("moon", C("#8F98D8"), 0.9))
for i in range(15):
    box(f"slat{i}", (2.35, 0.06, 0.055), (1.75, 3.04, 1.2 + i * 0.112), toon("slat", C("#B7BCE8"), 0.55), rot=(18, 0, 0))
# изголовье и кровать
box("headboard", (0.2, 2.4, 1.3), (-2.15, 0.25, 0.65), toon("hb", C("#5A3640"), 0.55), bevel=0.08, outline=0.02)
box("mattress", (4.6, 2.2, 0.5), (0.25, 0.2, 0.42), toon("matt", C("#D9C3B4"), 0.6), bevel=0.08)
blanket = box("blanket", (3.5, 2.3, 0.42), (0.95, 0.15, 0.72), toon("blank", C("#2F3770"), 0.55, mid=C("#3B4687")), bevel=0.14, outline=0.02)
fold = box("fold", (0.6, 2.32, 0.46), (-0.55, 0.15, 0.74), toon("fold", C("#E9CDBC"), 0.62), bevel=0.15, outline=0.02)
pillow = sphere("pillow", 1, (-1.5, 0.5, 0.92), toon("pill", C("#CFCBEF"), 0.62), sc=(0.6, 0.8, 0.24), outline=0.02)
# тело под одеялом: бугор
sphere("body", 1, (0.5, 0.15, 0.85), toon("blank", C("#2F3770")), sc=(1.6, 0.9, 0.32))

# герой лёжа: макушка к изголовью, лицо к нам
H, FACE = head("toto", (-1.22, -0.25, 1.18), r=1.0)
H.scale = (0.36, 0.36, 0.36); H.rotation_euler = (0, math.radians(-84), 0)
# ровное «дыхание»
for f in range(1, 301, 30):
    key(H, "location", f, (-1.22, -0.25, 1.18)); key(H, "location", f + 15, (-1.22, -0.25, 1.195))

# тумбочка
box("ns", (1.05, 0.85, 0.8), (-3.05, -0.55, 0.4), toon("wood", C("#B47B4F"), 0.6, mid=C("#C68B5B")), bevel=0.03, outline=0.015)
box("nstop", (1.15, 0.95, 0.06), (-3.05, -0.55, 0.83), toon("wood2", C("#C9925F"), 0.62), bevel=0.02, outline=0.012)
box("drawer", (0.85, 0.02, 0.28), (-3.05, -0.985, 0.55), toon("wood3", C("#A46D44"), 0.6), bevel=0.01)
sphere("knob", 0.035, (-3.05, -1.0, 0.55), toon("knob", C("#6A4027")))
# лампа за тумбочкой (тёплое пятно)
cyl("lampbase", 0.05, 0.4, (-2.75, -0.2, 1.05), toon("lampb", C("#7A5A60")))
bpy.ops.mesh.primitive_cone_add(radius1=0.32, radius2=0.2, depth=0.36, location=(-2.75, -0.2, 1.38)); sh = bpy.context.object
sh.data.materials.append(toon("shade", C("#E89A5A"), 0.5, spec=C("#FFD9A8")))
light("lamp", "POINT", (-2.75, -0.45, 1.35), 60, C("#FF9C4A"), 0.3)
light("lampfill", "POINT", (-2.4, -1.6, 1.1), 18, C("#FFB070"), 0.8)
# часы 4:58
box("clock", (0.46, 0.2, 0.24), (-3.3, -0.75, 0.98), toon("clk", C("#6E5E86"), 0.6), bevel=0.03, outline=0.012)
box("clockface", (0.38, 0.02, 0.16), (-3.3, -0.86, 0.98), emit("clkf", C("#2A1A12")))
text("digits", "4:58", 0.15, (-3.3, -0.875, 0.975), mat=emit("dig", C("#FF9A30"), 3.0), bold=True)
light("clkglow", "POINT", (-3.3, -1.05, 1.0), 4, C("#FF8A2A"), 0.1)

# прибор «кортизол»
G = empty("gauge", (-2.78, -0.62, 1.32), rot=(0, 0, 8))
cyl("g_base", 0.17, 0.04, (0, 0, -0.44), toon("steel", C("#9AA0C0"), 0.55, spec=C("#FFFFFF")), parent=G, outline=0.01)
cyl("g_stem", 0.025, 0.3, (0, 0.02, -0.29), toon("steel", C("#9AA0C0")), parent=G)
torus("g_ring", 0.34, 0.045, (0, 0, 0), toon("bezel", C("#4A4E72"), 0.55, spec=C("#C9CCF0")), rot=(90, 0, 0), parent=G, outline=0.012)
cyl("g_face", 0.33, 0.03, (0, 0.01, 0), toon("gface", C("#EFE8D6"), 0.8), rot=(90, 0, 0), parent=G)
# шкала: от бирюзового к оранжевому
N = 28
for i in range(N):
    a0 = math.radians(220 - i * 260 / N); a1 = math.radians(220 - (i + 1) * 260 / N)
    t = i / (N - 1); col = tuple(C("#2BAE9A")[k] * (1 - t) + C("#F08A2A")[k] * t for k in range(3))
    pts = [(0.27 * math.cos(a0 + (a1 - a0) * j / 3), -0.02, 0.27 * math.sin(a0 + (a1 - a0) * j / 3)) for j in range(4)]
    line(f"arc{i}", pts, 0.012, emit(f"arcc{i}", col, 1.0), parent=G)
for i in range(14):
    a = math.radians(220 - i * 260 / 13)
    line(f"tick{i}", [(0.22 * math.cos(a), -0.02, 0.22 * math.sin(a)), (0.25 * math.cos(a), -0.02, 0.25 * math.sin(a))], 0.004, parent=G)
text("hi", "HIGH", 0.07, (0.1, -0.025, 0.08), mat=emit("ink2", C("#2C2A40")), parent=G, bold=True)
text("hi2", "CORTISOL", 0.03, (0.1, -0.025, 0.035), mat=emit("ink2", C("#2C2A40")), parent=G, bold=True)
text("lo", "LOW", 0.07, (-0.07, -0.025, -0.12), mat=emit("teal", C("#1F8F86")), parent=G, bold=True)
text("lo2", "CORTISOL", 0.03, (-0.07, -0.025, -0.165), mat=emit("ink2", C("#2C2A40")), parent=G, bold=True)
NEED = empty("needle", (0, -0.03, 0), parent=G)
box("needle_b", (0.24, 0.008, 0.018), (0.1, 0, 0), toon("ndl", C("#2C2A40"), 0.8), parent=NEED)
cyl("needle_hub", 0.03, 0.02, (0, -0.005, 0), toon("ndl", C("#2C2A40")), rot=(90, 0, 0), parent=NEED)
# стрелка: от LOW к HIGH и за край
for f, ang in ((1, 205), (50, 195), (85, 175), (120, 120), (150, 60), (175, 25), (200, 10)):
    NEED.rotation_euler = (0, -math.radians(ang), 0); key(NEED, "rotation_euler", f, None)
# блик-звёздочка на кончике
spark = empty("spark", (0, 0, 0), parent=NEED)
spark.location = (0.22, -0.03, 0)
for a in (0, 90, 45, 135):
    box(f"sp{a}", (0.12 if a % 90 == 0 else 0.06, 0.002, 0.006), (0, 0, 0), emit("spk", C("#FFF4D0"), 6), rot=(0, a, 0), parent=spark)
for f, s in ((1, 0.2), (40, 1.0), (60, 0.4), (95, 1.3), (130, 0.6), (165, 1.5), (190, 0.3)):
    spark.scale = (s, s, s); key(spark, "scale", f, None)

# лунный свет и общий холодный
light("moonA", "AREA", (1.75, 2.4, 2.2), 120, C("#8E9CFF"), 2.2, target=(0.6, 0, 0.6))
light("fillcool", "AREA", (1.5, -6, 4), 160, C("#6E6AC8"), 6, target=(-1, 0, 0.8))
light("rim", "POINT", (-1.0, 1.0, 2.0), 25, C("#B0A8FF"), 0.5)
# пылинки в воздухе
for i in range(30):
    sphere(f"dust{i}", random.uniform(0.004, 0.008), (random.uniform(-4, 3), random.uniform(-2.5, 1.5), random.uniform(0.6, 2.8)), emit("dust", C("#FFE6C0"), 0.8), seg=8)
# размытое тёплое пятно для крупного плана
BOK = sphere("bokeh", 0.22, (-1.75, 0.9, 1.75), emit("bokeh", C("#FFB060"), 2.0), seg=16)
show(BOK, [(1, False), (51, True), (80, False)])

# ===== лупа (рентген-круг) =====
LENS = empty("lens", (0.35, -1.05, 0.95))
torus("lens_ring", 0.3, 0.012, (0, 0, 0), emit("lensr", C("#DDE6FF"), 2.0), rot=(90, 0, 0), parent=LENS)
cyl("lens_in", 0.295, 0.005, (0, 0.01, 0), emit("lensin", C("#1A2A6A"), 1.0, alpha=0.85), rot=(90, 0, 0), parent=LENS)
for i, (x0, z0, x1, z1) in enumerate(((-0.2, 0.05, 0.2, 0.08), (-0.18, -0.05, 0.22, -0.03), (-0.1, 0.15, 0.15, -0.15))):
    line(f"lx{i}", [(x0, -0.01, z0), (x1, -0.01, z1)], 0.004, emit("xr", C("#9DB2FF"), 1.5), parent=LENS)
for sx in (-1, 1):
    bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=0.035, depth=0.01, location=(0.05, -0.012, 0.04 * sx), rotation=(math.radians(90), 0, 0))
    t = bpy.context.object; t.data.materials.append(emit("adr", C("#FFA21F"), 4)); t.parent = LENS
show(LENS, [(1, False), (152, True)])
for f, s in ((152, 0.01), (162, 1.0)):
    LENS.scale = (s, s, s); key(LENS, "scale", f, None)

# ================= рентген-мир (x = 100) =================
X = empty("xray", (100, 0, 0))
plane("xbg", (60, 40), (0, 6, 0), emit("xbg", C("#0F1A52"), 1.0), rot=(90, 0, 0), parent=X)
pale = emit("pale", C("#5F78C9"), 0.9)
faint = emit("faint", C("#34489A"), 1.0)
# позвоночник и рёбра (тонкие линии)
for dx in (-0.12, 0.12):
    line("spine", [(dx, 0, -6), (dx, 0, 6)], 0.012, faint, parent=X)
for i in range(7):
    z = 2.6 - i * 0.45
    for sx in (-1, 1):
        line("rib", smooth_pts([(0.15 * sx, 0.1, z), (1.4 * sx, 0.1, z + 0.25), (2.3 * sx, 0.1, z - 0.4), (2.5 * sx, 0.1, z - 1.2)], 6), 0.008, faint, parent=X)
for i in range(40):
    x0, z0 = random.uniform(-6, 6), random.uniform(-4, 4)
    line(f"fl{i}", smooth_pts([(x0, 0.3, z0), (x0 + random.uniform(-1, 1), 0.3, z0 + random.uniform(1, 3)), (x0 + random.uniform(-1.5, 1.5), 0.3, z0 + random.uniform(2.5, 5))], 6), 0.006, faint, parent=X)
# почки + надпочечники
kid_fill = emit("kfill", C("#22357F"), 1.0)
glow_o = emit("adrO", C("#FFB22A"), 6.0)
glow_r = emit("adrR", C("#E5481C"), 3.0)
ADR = []
for sx in (-1, 1):
    K = empty("kid", (0.95 * sx, 0, -0.6), rot=(0, -12 * sx, 0), parent=X)
    bean = smooth_pts([(0, 0, 0.75), (0.42 * sx, 0, 0.55), (0.5 * sx, 0, 0), (0.42 * sx, 0, -0.55), (0, 0, -0.75), (-0.32 * sx, 0, -0.45), (-0.2 * sx, 0, -0.1), (-0.2 * sx, 0, 0.12), (-0.32 * sx, 0, 0.45), (0, 0, 0.75)], 8)
    line("bean", bean, 0.02, emit("kline", C("#8FA6F0"), 1.4), parent=K, cyclic=True)
    # заливка почки
    me = bpy.data.meshes.new("kf"); me.from_pydata([(x, 0.05, z) for x, _, z in bean[:-1]], [], [list(range(len(bean) - 1))])
    o = bpy.data.objects.new("kf", me); bpy.context.collection.objects.link(o); o.data.materials.append(kid_fill); o.parent = K
    line("kpel", [(-0.1 * sx, -0.01, 0.15), (-0.28 * sx, -0.01, 0.0), (-0.1 * sx, -0.01, -0.15)], 0.012, emit("kline", C("#8FA6F0")), parent=K)
    line("kure", [(-0.2 * sx, -0.01, 0.0), (-0.5 * sx, -0.01, 0.0)], 0.012, emit("kline", C("#8FA6F0")), parent=K)
    # надпочечник: скруглённый треугольник
    A = empty("adr", (0.05 * sx, -0.05, 0.95), parent=K)
    tri = smooth_pts([(0, 0, 0.34), (0.3, 0, -0.17), (-0.3, 0, -0.17), (0, 0, 0.34)], 6)
    me = bpy.data.meshes.new("tri"); me.from_pydata([(x, 0, z) for x, _, z in tri[:-1]], [], [list(range(len(tri) - 1))])
    o = bpy.data.objects.new("tri", me); bpy.context.collection.objects.link(o); o.data.materials.append(glow_o); o.parent = A
    me = bpy.data.meshes.new("tri2"); me.from_pydata([(x * 0.5, -0.01, z * 0.5 - 0.02) for x, _, z in tri[:-1]], [], [list(range(len(tri) - 1))])
    o = bpy.data.objects.new("tri2", me); bpy.context.collection.objects.link(o); o.data.materials.append(glow_r); o.parent = A
    ADR.append(A)
    for f, s in ((186, 1.0), (240, 1.0), (247, 1.25), (256, 1.0), (275, 1.15), (300, 1.05)):
        A.scale = (s, s, s); key(A, "scale", f, None)
light("xl", "POINT", (100, -3, 0), 5, C("#FFFFFF"))
# линия-скан
scan = box("scan", (6, 0.01, 0.012), (100, -0.2, -2.0), emit("scan", C("#BFD0FF"), 4))
show(scan, [(1, False), (226, True), (246, False)])
for f, z in ((226, -2.0), (245, -1.3)):
    scan.location = (100, -0.2, z); key(scan, "location", f, None)
for f, sx in ((226, 0.0), (234, 1.0), (245, 0.2)):
    scan.scale = (sx, 1, 1); key(scan, "scale", f, None)

# нерв: сверху ствол, потом развилка к обоим надпочечникам — растёт
nerve_mat = emit("nerve", C("#FFC34A"), 6.0)
trunk = line("trunk", [(0, -0.1, 7), (0, -0.1, 1.6)], 0.03, nerve_mat, parent=X)
br = []
for sx in (-1, 1):
    br.append(line("br", smooth_pts([(0, -0.1, 1.6), (0.25 * sx, -0.1, 1.25), (0.75 * sx, -0.1, 0.75), (0.93 * sx, -0.1, 0.55)], 8), 0.026, nerve_mat, parent=X))
for o, a, b in ((trunk, 246, 262), (br[0], 262, 272), (br[1], 262, 272)):
    o.data.bevel_factor_end = 0.0; key(o.data, "bevel_factor_end", a, 0.0, "LINEAR"); key(o.data, "bevel_factor_end", b, 1.0)
# искры, бегущие по нерву
for i in range(26):
    p = sphere(f"spk{i}", random.uniform(0.012, 0.025), (100 + random.uniform(-0.15, 0.15), -0.15, 7), emit("spk2", C("#FFE7A0"), 8), seg=8)
    t0 = 250 + i % 13 * 2
    show(p, [(1, False), (t0, True)])
    x1 = random.uniform(-0.6, 0.6)
    for f, z, x in ((t0, 6.5, 100 + x1 * 0.2), (t0 + 18, random.uniform(0.6, 1.8), 100 + x1), (300, random.uniform(0.2, 1.2), 100 + x1 * 1.3)):
        p.location = (x, -0.15, z); key(p, "location", f, None)

# ================= камеры и монтаж =================
# 1) общий план 0–1.7 с: медленный наезд
c1 = camera("c1", (-1.05, -5.6, 1.32), (-1.55, 0.2, 1.0), lens=30, fstop=0.35, focus=4.9)
cam_key(c1, 1, (-1.05, -5.6, 1.32), (-1.55, 0.2, 1.0))
cam_key(c1, 51, (-1.15, -5.1, 1.3), (-1.6, 0.2, 1.0))
cut(1, c1)
# 2) крупно лицо 1.7–2.67 с: наклонённая камера, глаза открываются
c2 = camera("c2", (-1.0, -2.4, 1.3), (-1.22, -0.25, 1.18), lens=42, fstop=0.7, focus=1.75)
cam_key(c2, 51, (-0.95, -2.45, 1.34), (-1.12, -0.25, 1.2), roll=112)
cam_key(c2, 80, (-0.98, -2.25, 1.32), (-1.12, -0.25, 1.2), roll=106)
c2.data.dof.focus_distance = 1.75
cut(51, c2)
set_face(FACE, 1, "sleep"); set_face(FACE, 63, "open"); set_face(FACE, 80, "wide")
# 3) общий: перевод фокуса на прибор, стрелка вверх, наезд к одеялу, лупа
c3 = camera("c3", (-1.6, -4.1, 1.25), (-2.2, 0, 1.15), lens=34, fstop=0.35, focus=6.0)
cam_key(c3, 80, (-1.6, -4.1, 1.25), (-2.0, 0, 1.15))
cam_key(c3, 140, (-1.25, -3.75, 1.22), (-1.7, 0, 1.1))
cam_key(c3, 165, (-0.6, -3.4, 1.12), (0.1, -0.6, 0.98))
cam_key(c3, 186, (0.32, -1.25, 0.95), (0.35, -1.05, 0.95), lens=40, interp="BEZIER")
c3.data.dof.focus_distance = 6.0; key(c3.data, "dof.focus_distance", 80, 6.0)
key(c3.data, "dof.focus_distance", 98, 3.4); key(c3.data, "dof.focus_distance", 150, 3.3); key(c3.data, "dof.focus_distance", 168, 3.0); key(c3.data, "dof.focus_distance", 186, 0.2)
cut(80, c3)
# 4) рентген: камера повёрнута на бок, выравнивается и подлетает, потом уходит в диагональ
c4 = camera("c4", (100, -9, 0), (100, 0, 0), lens=35)
cam_key(c4, 186, (99.0, -5.0, -0.2), (100.2, 0, -0.1), roll=-80, lens=30)
cam_key(c4, 205, (100.0, -6.0, 0.1), (100, 0, 0.0), roll=-8)
cam_key(c4, 240, (100.0, -6.6, 0.15), (100, 0, 0.1), roll=0)
cam_key(c4, 270, (100.0, -6.2, 0.6), (100, 0, 0.6), roll=0)
cam_key(c4, 300, (98.6, -5.2, 0.9), (100.2, 0, 0.5), roll=28)
cut(186, c4)

s = bpy.context.scene; s.frame_start, s.frame_end = 1, 300
render(out, F0, F1, SCALE, ONLY)
