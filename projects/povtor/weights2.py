"""Ролик 2, 0–10 с: штанга летит, силач скалится, крутит штангу, герой с утяжелителями,
удар штангой — гриф гнётся о героя, блины разлетаются, силач в шоке."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from lib import *
from hero import head, set_face, SKIN

out, F0, F1, SCALE, ONLY = args()
ANIM = os.path.join(os.path.dirname(os.path.abspath(__file__)), "h3d", "anim.py")
_src = open(ANIM, encoding="utf-8").read().split("# ================= ПЛАН 1")[0]
_argv = sys.argv[:]; sys.argv = ["b", "--", "/tmp", os.path.join(os.path.dirname(ANIM), "scene.json"), "sheet", "1"]
HG = {"__name__": "h3d"}; exec(_src, HG); sys.argv = _argv
from mathutils import Vector
rig, hmesh, pose, REST, AN, eul, SOLE = HG["rig"], HG["hero"], HG["pose"], HG["REST"], HG["AN"], HG["eul"], HG["SOLE"]
bpy.data.objects.remove(bpy.data.objects["Sun"])
setup(samples=16, world=hexc("#4A90E2"))
random.seed(7); np.random.seed(7)
C = hexc
s = bpy.context.scene
s.render.use_motion_blur = True; s.render.motion_blur_shutter = 0.45


def img_mat(name, arr, rough_emit=1.0):
    h, w, _ = arr.shape
    im = bpy.data.images.new(name, w, h, alpha=True)
    px = np.ones((h, w, 4), np.float32); px[..., :3] = arr[::-1]
    im.pixels.foreach_set(px.ravel())
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; n = nt.nodes; n.clear()
    o = n.new("ShaderNodeOutputMaterial"); t = n.new("ShaderNodeTexImage"); t.image = im; t.interpolation = "Linear"
    e = n.new("ShaderNodeEmission"); e.inputs[1].default_value = rough_emit
    nt.links.new(t.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], o.inputs[0])
    return m


def lin(a):
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


# ================= стадион =================
# небо: купол с градиентом
bpy.ops.mesh.primitive_uv_sphere_add(radius=300, segments=48, ring_count=24); sky = bpy.context.object
m = bpy.data.materials.new("sky"); m.use_nodes = True; nt = m.node_tree; n = nt.nodes; n.clear()
o_ = n.new("ShaderNodeOutputMaterial"); em = n.new("ShaderNodeEmission"); tc = n.new("ShaderNodeTexCoord"); sep = n.new("ShaderNodeSeparateXYZ")
rp = n.new("ShaderNodeValToRGB"); cr = rp.color_ramp
cr.elements[0].position = 0.5; cr.elements[0].color = (*srgb2lin(C("#E4F1FF")), 1)
cr.elements[1].position = 0.75; cr.elements[1].color = (*srgb2lin(C("#2E7BDD")), 1)
nt.links.new(tc.outputs["Generated"], sep.inputs[0]); nt.links.new(sep.outputs[2], rp.inputs[0]); nt.links.new(rp.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], o_.inputs[0])
m.use_backface_culling = False; sky.data.materials.append(m)
# облака
for i in range(10):
    a = random.uniform(0, 6.28); r = 220
    for k in range(5):
        sphere("cloud", random.uniform(6, 11), (r * math.cos(a) + random.uniform(-12, 12), r * math.sin(a), 25 + random.uniform(-3, 5)), toon("cloud", C("#FFFFFF"), 0.85), sc=(1.6, 1, 0.8), seg=16)

grass = toon("grass", C("#59C043"), 0.7, mid=C("#4BAE3A"))
plane("field", (400, 400), (0, 0, 0), grass)
# беговая дорожка вокруг поля
for sgn in (-1, 1):
    plane("track", (160, 9), (0, 52 * sgn, 0.01), toon("track", C("#B85A3E"), 0.7))
for y in (-40, 40):
    plane("lineW", (150, 0.25), (0, y, 0.02), emit("white", C("#F4F4F4"), 1.0))
plane("lineX", (0.25, 80), (-14, 0, 0.02), emit("white", C("#F4F4F4"), 1.0))

# трибуны с толпой (картинка из точек)
H_, W_ = 256, 1024
crowd = np.full((H_, W_, 3), 0.35)
cols = np.array([C(h) for h in ("#E9503B", "#2D6CDF", "#F2C94C", "#FFFFFF", "#3BB36A", "#7B5CD6", "#E58BB5", "#222831", "#F08A2A", "#9ED0FF")])
for y in range(0, H_, 8):
    for x in range(0, W_, 6):
        c = cols[np.random.randint(len(cols))] * np.random.uniform(0.7, 1.0)
        crowd[y + 1:y + 6, x + 1:x + 5] = c
        crowd[y:y + 2, x + 2:x + 4] = np.array(C("#F1C9A5")) * np.random.uniform(0.6, 1)
crowd_m = img_mat("crowd", lin(crowd), 0.9)
for side, (loc, rot, ln) in {"N": ((0, 75, 9), (65, 0, 0), 170), "E": ((95, 0, 9), (65, 0, 90), 150), "W": ((-95, 0, 9), (65, 0, -90), 150)}.items():
    p = plane("stand" + side, (ln, 22), loc, crowd_m, rot=rot)
    for t in range(14):  # флажки над трибунами
        x = -ln / 2 + t * ln / 13
        pole = cyl("pole", 0.12, 9, (0, 0, 0), toon("pole", C("#DDDDDD"), 0.7))
        flagc = C(("#2D6CDF", "#F2C94C", "#3BB36A")[t % 3])
        fl = box("flag", (2.4, 0.05, 1.4), (1.2, 0, 3.6), toon("flag" + str(t % 3), flagc, 0.7), outline=0.05, parent=pole)
        if side == "N": pole.location = (x, 86, 22)
        elif side == "E": pole.location = (106, x, 22)
        else: pole.location = (-106, x, 22)
# бежевая стенка ограждения
wall = toon("wallB", C("#E3D3B5"), 0.75, mid=C("#D7C4A3"))
box("wallN", (170, 1, 4), (0, 60, 2), wall, outline=0.08)
box("wallE", (1, 120, 4), (82, 0, 2), wall, outline=0.08)
box("wallW", (1, 120, 4), (-82, 0, 2), wall, outline=0.08)
# табло
box("board", (14, 1, 7), (-55, 58, 14), toon("board", C("#283046"), 0.7), outline=0.1)
box("boardSc", (12, 0.2, 5), (-55, 57.4, 14), emit("boardSc", C("#3F7BE0"), 1.0))

# кирпичный корпус за полем (юг)
Hb, Wb = 256, 512
br = np.zeros((Hb, Wb, 3)); br[:] = C("#B0503C")
for y in range(0, Hb, 6):
    br[y, :] = C("#8E3D2E")
for row in range(3):
    for col in range(16):
        y0 = 30 + row * 70; x0 = 12 + col * 31
        br[y0:y0 + 44, x0:x0 + 18] = C("#F5F1E6"); br[y0 + 3:y0 + 41, x0 + 3:x0 + 15] = C("#4E6A8F")
        br[y0 + 20:y0 + 22, x0:x0 + 18] = C("#F5F1E6")
br[Hb - 60:Hb - 20, 200:312] = C("#E9B84A")
bmat = img_mat("brick", lin(br), 0.85)
B = empty("building", (0, -150, 0))
f = box("bfront", (90, 2, 26), (0, 0, 13), toon("brickS", C("#A9473A"), 0.7), parent=B, outline=0.15)
plane("bface", (90, 26), (0, 1.05, 13), bmat, rot=(90, 0, 180), parent=B)
box("roof", (92, 6, 4), (0, -150, 28), toon("roof", C("#5B6474"), 0.7), rot=(0, 0, 0), bevel=0.5, outline=0.15)
box("cup", (6, 6, 8), (0, -150, 38), toon("cup", C("#F1EDE3"), 0.75), outline=0.1)
bpy.ops.mesh.primitive_cone_add(radius1=4.2, depth=5, location=(0, -150, 44.5)); cp = bpy.context.object; cp.data.materials.append(toon("cupr", C("#4F9E8F"), 0.7))
for i in range(18):  # деревья
    x = random.choice([-1, 1]) * random.uniform(48, 110); y = random.uniform(-160, -120)
    cyl("trunk", 0.6, 6, (x, y, 3), toon("trunkM", C("#6B4A30"), 0.7))
    for k in range(3):
        sphere("crown", random.uniform(4, 6), (x + random.uniform(-3, 3), y + random.uniform(-2, 2), 9 + random.uniform(0, 3)), toon("leaf", C("#3F9B45"), 0.65, mid=C("#4DB054")), seg=16)
# пучки травы на переднем плане
for i in range(260):
    x, y = random.uniform(-14, 14), random.uniform(-14, 10)
    bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=0.05, depth=random.uniform(0.25, 0.5), location=(x, y, 0.15))
    g = bpy.context.object; g.rotation_euler = (random.uniform(-0.3, 0.3), random.uniform(-0.3, 0.3), random.uniform(0, 6))
    g.data.materials.append(toon("grass2", C("#6FD24F"), 0.7))

sun = light("sun", "SUN", (0, 0, 50), 3.2, C("#FFF4E0"), 3, rot=(50, 0, -35))
light("skyfill", "SUN", (0, 0, 50), 0.9, C("#9CC6FF"), 30, rot=(-40, 0, 150))

# ================= силач =================
SK = toon("skin", C("#E2A579"), 0.62, mid=C("#E9B28A"), spec=C("#F7D2B5"))
RED = toon("singlet", C("#C9342E"), 0.6)
BLT = toon("belt", C("#4B2C20"), 0.6)
HAIR = toon("hair", C("#2A1C18"), 0.7)
BEARD = toon("beard", C("#4A2A1E"), 0.7)
GOLD = toon("gold", C("#F2B632"), 0.6, spec=C("#FFF2B0"))
WHITE = toon("whiteT", C("#F7F7F7"), 0.78)
OL = 0.03


def strongman(name, loc):
    R = empty(name, loc)
    # ноги
    for sx in (-1, 1):
        capsule("leg", 0.28, 1.25, (0.32 * sx, 0, 1.75), SK, outline=OL, parent=R)
        box("shoe", (0.42, 0.62, 0.3), (0.34 * sx, -0.08, 0.16), WHITE, bevel=0.1, outline=OL, parent=R)
        box("sock", (0.36, 0.36, 0.2), (0.34 * sx, 0, 0.4), WHITE, bevel=0.08, parent=R)
    sphere("shorts", 0.72, (0, 0, 1.85), RED, sc=(1.0, 0.75, 0.55), outline=OL, parent=R)
    T = empty("torso", (0, 0, 2.0), parent=R)
    sphere("belly", 0.8, (0, 0, 0.55), RED, sc=(0.95, 0.72, 0.85), outline=OL, parent=T)
    torus("belt", 0.74, 0.11, (0, 0, 0.2), BLT, sc=(1.0, 0.75, 1.0), parent=T, outline=0.02)
    box("buckle", (0.28, 0.06, 0.2), (0, -0.58, 0.2), GOLD, bevel=0.03, parent=T)
    sphere("chest", 0.88, (0, 0, 1.2), RED, sc=(1.12, 0.72, 0.75), outline=OL, parent=T)
    sphere("pecs", 0.7, (0, -0.12, 1.55), SK, sc=(1.0, 0.62, 0.42), parent=T)
    cyl("neck", 0.26, 0.5, (0, 0, 1.85), SK, parent=T)
    Hd = empty("head", (0, 0, 2.35), parent=T)
    sphere("skull", 0.5, (0, 0, 0), SK, sc=(0.85, 0.85, 1.0), outline=OL, parent=Hd)
    box("hair", (0.86, 0.82, 0.38), (0, 0.04, 0.42), HAIR, bevel=0.12, outline=OL, parent=Hd)
    sphere("beard", 0.46, (0, -0.06, -0.22), BEARD, sc=(0.9, 0.85, 0.72), outline=OL, parent=Hd)
    for sx in (-1, 1):
        sphere("ear", 0.11, (0.43 * sx, 0, 0.02), SK, sc=(0.5, 1, 1), outline=0.015, parent=Hd)
    FACE = {}
    for kind in ("grin", "shock"):
        g = empty("sf_" + kind, parent=Hd); FACE[kind] = g
        for sx in (-1, 1):
            sphere("eyeW", 0.075 if kind == "grin" else 0.09, (0.16 * sx, -0.41, 0.1), WHITE, sc=(1.2, 0.5, 0.8 if kind == "grin" else 1.1), parent=g, seg=16)
            sphere("pupil", 0.035, (0.16 * sx, -0.45, 0.1), emit("pupS", C("#1B2A3A")), parent=g, seg=12)
            line("brow", [(0.06 * sx, -0.43, 0.22 if kind == "grin" else 0.27), (0.27 * sx, -0.39, 0.25 if kind == "grin" else 0.32)], 0.025, emit("browc", C("#2A1C18")), parent=g)
        if kind == "grin":
            box("teeth", (0.34, 0.06, 0.12), (0, -0.47, -0.17), WHITE, bevel=0.03, outline=0.012, parent=g)
            line("tline", [(-0.16, -0.505, -0.17), (0.16, -0.505, -0.17)], 0.008, parent=g)
        else:
            sphere("mouthO", 0.1, (0, -0.46, -0.18), emit("mo", C("#3A1512")), sc=(1, 0.4, 0.8), outline=0.012, parent=g, seg=16)
    sphere("nose", 0.08, (0, -0.47, -0.02), SK, sc=(0.8, 0.8, 1.1), parent=Hd)
    # руки: плечо → локоть → кисть (вращаем пустышки)
    ARM = {}
    for sx, nm in ((-1, "L"), (1, "R")):
        sh = empty("sh" + nm, (0.95 * sx, 0, 1.55), parent=T)
        sphere("delt", 0.4, (0, 0, 0), SK, outline=OL, parent=sh)
        capsule("upper", 0.27, 0.75, (0, 0, -0.05), SK, outline=OL, parent=sh)
        el = empty("el" + nm, (0, 0, -0.85), parent=sh)
        capsule("fore", 0.24, 0.7, (0, 0, 0), SK, outline=OL, parent=el)
        torus("band", 0.22, 0.07, (0, 0, -0.62), GOLD, parent=el, outline=0.012)
        hand = empty("hand" + nm, (0, 0, -0.95), parent=el)
        sphere("fist", 0.22, (0, 0, 0), toon("glove", C("#F4F2EE"), 0.75), outline=OL, parent=hand)
        ARM[nm] = (sh, el, hand)
    return R, T, Hd, FACE, ARM


def barbell(name, plates=5, bar_len=3.4, r=0.62):
    Bb = empty(name)
    me_bar = cyl("bar", 0.05, bar_len, (0, 0, 0), toon("steelB", C("#D7DBE6"), 0.6, spec=C("#FFFFFF")), rot=(0, 90, 0), parent=Bb, verts=16, outline=0.012)
    # нарезаем гриф для изгиба
    bpy.context.view_layer.objects.active = me_bar; bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.subdivide(number_cuts=40)
    bpy.ops.object.mode_set(mode="OBJECT")
    PL = []
    for sx in (-1, 1):
        for k in range(plates):
            x = sx * (bar_len / 2 - 0.55 + k * 0.1)
            p = cyl("plate", r * (1 - 0.02 * k), 0.09, (x, 0, 0), toon("plate", C("#4C5066"), 0.62, mid=C("#565B74"), spec=C("#8E93B0")), rot=(0, 90, 0), parent=Bb, outline=0.012, verts=40, bevel=0.012)
            PL.append(p)
        cyl("collar", 0.1, 0.12, (sx * (bar_len / 2 - 0.65), 0, 0), toon("steelB", C("#D7DBE6")), rot=(0, 90, 0), parent=Bb, outline=0.01)
    return Bb, me_bar, PL


# ================= наш герой (стоя) =================
TOP = toon("tank", C("#3E9B5A"), 0.6)
PANTS = toon("pants", C("#2E3557"), 0.6)
SASH = toon("sash", C("#8A3B4A"), 0.6)
WEI = toon("weight", C("#3A3D46"), 0.6, spec=C("#8E93A6"))
BODY = toon("hero_body", SKIN, 0.72)


def hero_standing(name, loc):
    R = empty(name, loc)
    for sx in (-1, 1):
        capsule("hleg", 0.2, 1.75, (0.24 * sx, 0, 2.3), PANTS, outline=0.025, parent=R)
        box("aw", (0.42, 0.42, 0.36), (0.24 * sx, 0, 0.42), WEI, bevel=0.05, outline=0.025, parent=R)
        box("awbuckle", (0.16, 0.03, 0.12), (0.24 * sx, -0.22, 0.42), toon("buck", C("#C9CCD6"), 0.6), parent=R)
        box("hfoot", (0.28, 0.5, 0.16), (0.24 * sx, -0.08, 0.08), PANTS, bevel=0.06, outline=0.02, parent=R)
    sphere("hpelvis", 0.42, (0, 0, 2.35), PANTS, sc=(1.1, 0.75, 0.6), outline=0.025, parent=R)
    torus("hsash", 0.42, 0.07, (0, 0, 2.5), SASH, sc=(1.08, 0.78, 1), parent=R, outline=0.015)
    box("hsash_t", (0.14, 0.05, 0.75), (0.25, -0.33, 2.15), SASH, bevel=0.03, outline=0.015, parent=R)
    sphere("htorso", 0.55, (0, 0, 3.15), TOP, sc=(0.95, 0.68, 1.12), outline=0.025, parent=R)
    sphere("hpatch", 0.12, (0.18, -0.36, 2.95), toon("patch", C("#2F7A46"), 0.6), sc=(1, 0.2, 1), parent=R)
    cyl("hneck", 0.13, 0.4, (0, 0, 3.85), BODY, parent=R, outline=0.02)
    for sx in (-1, 1):
        sh = empty("hsh", (0.55 * sx, 0, 3.6), parent=R)
        sphere("hdelt", 0.2, (0, 0, 0), BODY, outline=0.022, parent=sh)
        capsule("harm", 0.15, 1.2, (0, 0, -0.05), BODY, outline=0.022, parent=sh, rot=(0, -6 * sx, 0))
        box("ww", (0.32, 0.32, 0.26), (0.12 * sx, 0, -1.25), WEI, bevel=0.04, outline=0.022, parent=sh)
        sphere("hhand", 0.15, (0.14 * sx, 0, -1.5), BODY, outline=0.022, parent=sh)
    Hh, FACE = head(name + "_h", (0, 0, 4.85), parent=R, r=0.95)
    return R, Hh, FACE


# ================= расстановка =================
K = 3.2
SM = empty("SMroot"); SMT = SM
rig.parent = SM; rig.location = (0, 0, -SOLE * K); rig.scale = (K, K, K); rig.rotation_euler = (0, 0, 0)
BAR, BARM, PLATES = barbell("bb")
HERO, HH, HF = hero_standing("hero", (2.6, 0, 0))
set_face(HF, 1, "angry")


KB = hmesh.data.shape_keys.key_blocks
EXPR = {"grin": dict(mouth_corner_puller=1.3, mouth_retraction=1.0, mouth_open=.32, mouth_upward_retraction=.6, eyebrows_LR_up=.6),
        "yell": dict(eyebrows_LR_down=2.4, mouth_open=.95, mouth_retraction=.8, mouth_upward_retraction=.9, nose_LR_elevation=1.2),
        "glare": dict(eyebrows_LR_down=2.0, eye_LR_slit=.2, mouth_compression=.5),
        "shock": dict(eyebrows_LR_up=2, eyebrows_LR_inner_up=1, eye_LR_opened_up=1.5, mouth_open=.8)}


def smface(f, k):
    for x in KB[1:]:
        x.value = 0
    for n, v in EXPR[k].items():
        n = n.replace("_", "-")
        for z in ([n] if n in KB else [n.replace("LR", "left"), n.replace("LR", "right")]):
            if z in KB: KB[z].value = v
    for x in KB[1:]:
        x.keyframe_insert("value", frame=f)




def pose_arms(f, L, R):
    return
    """L/R: ((плечо rx, ry, rz), (локоть rx)) в градусах."""
    for nm, p in (("L", L), ("R", R)):
        sh, el, _ = SMA[nm]
        sh.rotation_euler = [math.radians(a) for a in p[0]]; key(sh, "rotation_euler", f, None)
        el.rotation_euler = (math.radians(p[1]), 0, 0); key(el, "rotation_euler", f, None)


def place_bar(f, loc, rot, interp="BEZIER"):
    BAR.location = loc; BAR.rotation_euler = [math.radians(a) for a in rot]; key(BAR, "location", f, None, interp); key(BAR, "rotation_euler", f, None, interp)


def place(o, f, loc, rotz=0, interp="BEZIER"):
    o.location = loc; o.rotation_euler = (0, 0, math.radians(rotz)); key(o, "location", f, None, interp); key(o, "rotation_euler", f, None, interp)


# изгиб грифа
bend = BARM.modifiers.new("bend", "SIMPLE_DEFORM"); bend.deform_method = "BEND"; bend.deform_axis = "Y"
bend.angle = 0; key(bend, "angle", 1, 0.0)
# порядок: модификатор изгиба до обводки
with bpy.context.temp_override(object=BARM, active_object=BARM):
    bpy.ops.object.modifier_move_to_index(modifier="bend", index=0)

# куски ткани, летящие по воздуху
CLOTH = []
for i in range(7):
    c = box("cloth", (0.5, 0.04, 0.9), (0, 0, 0), toon("cl" + str(i % 3), C(("#F2C94C", "#2D6CDF", "#E9503B")[i % 3]), 0.65), bevel=0.02, outline=0.02)
    CLOTH.append(c)

# ---------- S1 (1–62): штанга летит, крупно ----------
place(SM, 1, (0, -30, 0)); place(SM, 61, (0, -30, 0)); place(HERO, 1, (30, 30, 0)); place(HERO, 61, (30, 30, 0))
for f, x, rx in ((1, -12, 0), (61, 6, 40)):
    place_bar(f, (x, 0, 2.2), (rx, 0, 0), "LINEAR")
c1 = camera("c1", (-14, -2.6, 2.4), (-12, 0, 2.2), lens=24)
for f, x in ((1, -12), (61, 6)):
    cam_key(c1, f, (x - 1.2, -2.9, 2.5), (x + 1.4, 0, 2.0), roll=-14 + (f / 62) * 6, interp="LINEAR")
cut(1, c1)
# линии скорости
for i in range(70):
    y = random.uniform(-1.2, 3.5); z = random.uniform(0.6, 4.2); L = random.uniform(1.5, 5)
    sp = box("speed", (L, 0.012, 0.012), (0, y, z), emit("spd", C("#FFFFFF"), 2.5))
    sp.rotation_euler = (0, math.radians(random.uniform(-14, -4)), 0)
    x0 = random.uniform(-30, 10)
    place(sp, 1, (x0, y, z), 0, "LINEAR"); place(sp, 62, (x0 - 14, y, z), 0, "LINEAR")
    sp.rotation_euler = (0, math.radians(random.uniform(-14, -4)), 0)
    show(sp, [(1, True), (62, False)])

# ---------- S2 (62–92): силач крупно, скалится, держит штангу ----------
place(SM, 62, (0, 0, 0)); place(SM, 91, (0, 0, 0))
pose_arms(62, ((20, 0, -20), (-90)), ((-160, 20, 0), (-40)))
pose_arms(91, ((20, 0, -20), (-90)), ((-165, 20, 0), (-35)))
place_bar(62, (1.76, -0.6, 6.66), (0, -62, 0)); place_bar(91, (1.8, -0.6, 6.75), (0, -63, 0))
c2 = camera("c2", (1.0, -3.6, 4.6), (0.35, 0, 5.4), lens=33, fstop=2.0, focus=3.8)
cam_key(c2, 62, (1.1, -3.7, 4.55), (0.4, 0, 5.45)); cam_key(c2, 91, (1.0, -3.45, 4.6), (0.4, 0, 5.45))
cut(62, c2)
# искры на браслете
SPK = empty("spk", (0, 0, 0))
for a in (0, 90, 45, 135):
    box(f"st{a}", (0.5 if a % 90 == 0 else 0.25, 0.004, 0.03), (0, 0, 0), emit("star", C("#FFF6C8"), 8), rot=(0, a, 0), parent=SPK)
show(SPK, [(1, False), (66, True), (92, False)])
for f, sc in ((66, 0.1), (72, 1.0), (80, 0.6), (88, 1.1), (92, 0.2)):
    SPK.scale = (sc, sc, sc); key(SPK, "scale", f, None)
SPK.location = (1.2, -1.0, 5.6)

# ---------- S3 (92–160): низкий общий план, силач крутит штангу ----------
place(SM, 92, (0, 0, 0), 0, "LINEAR"); place(SM, 159, (0, 0, 0), 360 * 1.3, "LINEAR")
place(HERO, 92, (3.87, -5.62, 0), 200); place(HERO, 159, (3.87, -5.62, 0), 200)
pose_arms(92, ((-90, 0, 0), (0)), ((-90, 0, 0), (0)))
pose_arms(159, ((-90, 0, 0), (0)), ((-90, 0, 0), (0)))
# штанга в руках: привяжем к телу через «дочерний» пустой
GRIP = empty("grip", (0, -1.6, 4.0), parent=SM)
GRIP2 = empty("grip2", (0, -3.15, 4.0), parent=SM)
# переводим штангу к хвату: с 93 — копируем координаты по кадрам
for f in range(93, 161, 2):
    s.frame_set(f); m_ = GRIP.matrix_world.copy()
    BAR.location = m_.translation; BAR.rotation_euler = (0, 0, m_.to_euler().z); key(BAR, "location", f, None, "LINEAR"); key(BAR, "rotation_euler", f, None, "LINEAR")
c3 = camera("c3", (5.4, -12, 0.45), (0.0, 0, 3.0), lens=26)
cam_key(c3, 92, (3.9, -8.6, 0.45), (0.0, 0, 3.2)); cam_key(c3, 159, (3.7, -8.3, 0.5), (0.2, 0, 3.3))
cut(92, c3)
for i, c in enumerate(CLOTH):
    t0 = 96 + i * 6
    show(c, [(1, False), (t0, True), (160, False)])
    a = random.uniform(0, 6.28)
    c.location = (math.cos(a) * 2.6, math.sin(a) * 2.6, 3.2); c.rotation_euler = (0, 0, 0)
    key(c, "location", t0, None); key(c, "rotation_euler", t0, None)
    c.location = (math.cos(a) * 9 + 3, math.sin(a) * 9 - 4, random.uniform(4.5, 7)); c.rotation_euler = (random.uniform(3, 9), random.uniform(3, 9), random.uniform(3, 9))
    key(c, "location", t0 + 40, None); key(c, "rotation_euler", t0 + 40, None)

# ---------- S4 (160–192): герой на поле, резкий наезд на лицо ----------
place(HERO, 160, (0, -62, 0), 180); place(HERO, 191, (0, -62, 0), 180)
c4 = camera("c4", (0, -51, 3.6), (0, -62, 3.6), lens=35, fstop=2.8, focus=11)
# камера смотрит на героя с севера → позади него кирпичный корпус (юг)
cam_key(c4, 160, (0.6, -51.0, 3.8), (0, -62, 3.7)); cam_key(c4, 170, (0.5, -52.5, 3.9), (0, -62, 3.9))
cam_key(c4, 180, (0.2, -56.0, 4.6), (0, -62, 4.5)); cam_key(c4, 191, (0.15, -56.3, 4.65), (0, -62, 4.55))
key(c4.data, "dof.focus_distance", 170, 10.5); key(c4.data, "dof.focus_distance", 180, 5.4)
cut(160, c4)

# ---------- S5 (192–262): удар — гриф гнётся о героя ----------
place(HERO, 192, (1.15, 0.2, 0), 15); place(HERO, 261, (1.15, 0.2, 0), 15)
place(SM, 192, (-2.0, 0.2, 0), 165); place(SM, 205, (-2.0, 0.2, 0), 90); place(SM, 214, (-2.0, 0.2, 0), 84); place(SM, 261, (-2.0, 0.2, 0), 82)
pose_arms(192, ((-80, 0, 0), (-10)), ((-80, 0, 0), (-10)))
pose_arms(261, ((-80, 0, 0), (-10)), ((-80, 0, 0), (-10)))
for f in range(192, 262, 1):
    s.frame_set(f); m_ = GRIP2.matrix_world.copy()
    BAR.location = m_.translation; BAR.rotation_euler = (0, 0, m_.to_euler().z + math.pi / 2); key(BAR, "location", f, None, "LINEAR"); key(BAR, "rotation_euler", f, None, "LINEAR")
key(bend, "angle", 204, 0.0, "LINEAR"); bend.angle = math.radians(150); key(bend, "angle", 214, math.radians(150))
# блины слетают на ударе
for i, p in enumerate(PLATES):
    s.frame_set(205)
    p.location = p.location.copy(); key(p, "location", 205, None); key(p, "rotation_euler", 205, None)
    side = 1 if p.location.x > 0 else -1
    p.location = (p.location.x + side * random.uniform(2, 5), random.uniform(-4, 4), random.uniform(1, 5))
    p.rotation_euler = (random.uniform(-6, 6), random.uniform(-6, 6), random.uniform(-6, 6))
    key(p, "location", 235, None); key(p, "rotation_euler", 235, None)
c5 = camera("c5", (-0.4, -10.5, 3.6), (-0.4, 0, 3.9), lens=32)
cam_key(c5, 192, (-0.2, -10.8, 3.5), (-0.4, 0, 3.9))
cam_key(c5, 205, (-0.4, -10.2, 3.6), (-0.3, 0, 3.9))
cam_key(c5, 207, (-0.25, -10.1, 3.75), (-0.25, 0, 4.0), interp="LINEAR")
cam_key(c5, 209, (-0.5, -10.1, 3.5), (-0.35, 0, 3.8), interp="LINEAR")
cam_key(c5, 261, (-0.4, -9.4, 3.6), (-0.3, 0, 3.9))
cut(192, c5)
# вспышка удара
FL = sphere("flash", 0.35, (1.0, -0.7, 4.0), emit("flash", C("#FFFFFF"), 8), seg=16)
show(FL, [(1, False), (205, True), (209, False)])

# ---------- S6 (262–283): силач держит согнутый гриф, в шоке ----------
place(SM, 262, (0, 0, 0), 0); place(SM, 282, (0, 0, 0), 0)
pose_arms(262, ((-40, 0, 20), (-80)), ((-40, 0, -20), (-80)))
pose_arms(282, ((-42, 0, 20), (-82)), ((-42, 0, -20), (-82)))
place_bar(262, (0, -1.45, 3.75), (0, 0, 0)); place_bar(282, (0, -1.45, 3.8), (0, 0, 0))
place(HERO, 262, (30, 30, 0), 0); place(HERO, 282, (30, 30, 0), 0)
c6 = camera("c6", (0, -7.6, 4.6), (0, 0, 4.4), lens=35)
cam_key(c6, 262, (0, -7.8, 4.6), (0, 0, 4.4)); cam_key(c6, 282, (0, -5.9, 3.7), (0, 0, 3.9))
cut(262, c6)

# ---------- S7 (283–300): крупно лицо героя, гриф на переднем плане ----------
place(HERO, 283, (0, -62, 0), 180); place(HERO, 300, (0, -62, 0), 180)
place(SM, 283, (0, -300, 0), 0)
place_bar(283, (-1.0, -57.4, 4.0), (0, 55, 0)); place_bar(300, (-1.0, -57.4, 4.03), (0, 56, 0))
c7 = camera("c7", (0.1, -56.5, 4.85), (0, -62, 4.8), lens=35, fstop=1.6, focus=5.3)
cam_key(c7, 283, (0.2, -56.4, 4.85), (0, -62, 4.75)); cam_key(c7, 300, (0.15, -56.7, 4.85), (0, -62, 4.75))
cut(283, c7)
# ================= позы силача (скелет hero-3d) =================
bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
HIPS = REST["Hips"].to_translation()


def base():
    return {"hips": HIPS.copy(), "hips_rot": eul(0, 0, 0), "spine": (6, 0, 0), "head": (0, 0, 0), "fist": 1,
            "footLeft": (AN["Left"] + Vector((0.07, 0, 0)), 0, 0, 0), "footRight": (AN["Right"] + Vector((-0.07, 0, 0)), 0, 0, 0),
            "armLeft": (8, 12, 20, 5), "armRight": (8, 12, 20, 5)}


def bar_pts(f):
    s.frame_set(f); M = BAR.matrix_world
    return M.translation.copy(), (M.to_3x3() @ Vector((1, 0, 0))).normalized()


def sm_pose(f, hl=None, hr=None, **kw):
    s.frame_set(f); inv = rig.matrix_world.inverted(); q = base(); q.update(kw)
    if hl is not None: q["handLeft"] = inv @ Vector(hl)
    if hr is not None: q["handRight"] = inv @ Vector(hr)
    pose(f, q)


sm_pose(1); sm_pose(61)
for f in range(62, 92, 3):                  # S2: левой рукой держит штангу над собой
    c, ax = bar_pts(f); sm_pose(f, hl=c - ax * 1.2, spine=(-4, 0, 0), head=(-8, 0, -6), armRight=(10, 25, 40, 10))
for f in range(92, 160, 2):                 # S3: крутит штангу перед собой
    c, ax = bar_pts(f); sm_pose(f, hl=c + ax * 0.3, hr=c - ax * 0.3, spine=(14, 0, 0), head=(-10, 0, 0))
sm_pose(160); sm_pose(191)
for f in list(range(192, 216)) + list(range(216, 262, 3)):   # S5: замах и удар
    c, ax = bar_pts(f); s.frame_set(f); root = SM.matrix_world.translation
    near = c - ax * 1.7 if (c - ax * 1.7 - root).length < (c + ax * 1.7 - root).length else c + ax * 1.7
    d = (c - near).normalized()
    sm_pose(f, hl=near + d * 0.15, hr=near + d * 0.5, spine=(12, 0, 0), head=(-6, 0, 0))
for f in range(262, 283, 3):                # S6: держит согнутый гриф
    c, ax = bar_pts(f); sm_pose(f, hl=c + ax * 0.95 + Vector((0, 0, -0.1)), hr=c - ax * 0.95 + Vector((0, 0, -0.1)), spine=(4, 0, 0), head=(-4, 0, 0))
sm_pose(283); sm_pose(300)
smface(1, "grin"); smface(190, "grin"); smface(196, "yell"); smface(212, "yell"); smface(220, "glare"); smface(240, "shock"); smface(262, "shock"); smface(300, "shock")

s.frame_start, s.frame_end = 1, 300
render(out, F0, F1, SCALE, ONLY)
