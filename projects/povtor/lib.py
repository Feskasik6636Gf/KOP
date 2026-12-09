"""Мини-движок: мультяшный 2D-в-3D облик в Blender, всё из примитивов.
Тун-свет в 2-3 тона, обводка «вывернутой оболочкой», линии лица прямо на сфере."""
import bpy, math, sys
from mathutils import Vector, Euler

FPS = 30


# ---------- сцена ----------
def reset(w=1920, h=1080, samples=12, world=(0.02, 0.02, 0.04)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return setup(w, h, samples, world)


def setup(w=1920, h=1080, samples=12, world=(0.02, 0.02, 0.04)):
    s = bpy.context.scene
    s.render.engine = "BLENDER_EEVEE"
    s.render.resolution_x, s.render.resolution_y = w, h
    s.render.fps = FPS
    s.render.film_transparent = False
    s.eevee.taa_render_samples = samples
    s.view_settings.view_transform = "Standard"
    s.view_settings.look = "None"
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGB"
    wd = bpy.data.worlds.new("W"); s.world = wd
    wd.use_nodes = True
    bg = wd.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (*world, 1); bg.inputs[1].default_value = 1
    return s


def args():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = a[0] if a else "/tmp/out"
    f0 = int(a[1]) if len(a) > 1 else 1
    f1 = int(a[2]) if len(a) > 2 else 300
    scale = int(a[3]) if len(a) > 3 else 100
    only = [int(x) for x in a[4].split(",")] if len(a) > 4 and a[4] else None
    return out, f0, f1, scale, only


def render(out, f0, f1, scale, only=None):
    s = bpy.context.scene
    s.render.resolution_percentage = scale
    import os
    if os.environ.get("RES"):
        s.render.resolution_x, s.render.resolution_y = map(int, os.environ["RES"].split("x")); s.render.resolution_percentage = 100
    frames = only or range(f0, f1 + 1)
    for f in frames:
        s.frame_set(f)
        s.render.filepath = f"{out}/f_{f:04d}.png"
        bpy.ops.render.render(write_still=True)
        print("FRAME", f, flush=True)


# ---------- ключи ----------
def key(o, path, f, v, interp="BEZIER", idx=-1):
    bpy.context.preferences.edit.keyframe_new_interpolation_type = interp
    if v is None:
        pass
    elif isinstance(v, (tuple, list)):
        setattr(o, path, v)
    else:
        if "." in path:
            a, b = path.rsplit(".", 1); setattr(o.path_resolve(a), b, v)
        elif idx >= 0:
            getattr(o, path)[idx] = v
        else:
            setattr(o, path, v)
    if "." in path:
        a, b = path.rsplit(".", 1); o.path_resolve(a).keyframe_insert(b, frame=f)
    else:
        o.keyframe_insert(path, frame=f, index=idx)


def show(o, frames):
    """frames: список (кадр, видно?) — включение/выключение объекта и его детей."""
    for ob in [o, *o.children_recursive]:
        for f, vis in frames:
            ob.hide_render = not vis; ob.hide_viewport = not vis
            key(ob, "hide_render", f, not vis, "CONSTANT"); key(ob, "hide_viewport", f, not vis, "CONSTANT")


# ---------- материалы ----------
_M = {}


def toon(name, col, shade=0.55, mid=None, spec=None, rim=None):
    """Тун: свет → 2-3 ровных тона. col — цвет на свету (sRGB 0..1)."""
    k = ("t", name)
    if k in _M: return _M[k]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; n = nt.nodes; l = nt.links; n.clear()
    out = n.new("ShaderNodeOutputMaterial")
    dif = n.new("ShaderNodeBsdfDiffuse"); dif.inputs[0].default_value = (1, 1, 1, 1)
    s2r = n.new("ShaderNodeShaderToRGB")
    ramp = n.new("ShaderNodeValToRGB"); cr = ramp.color_ramp; cr.interpolation = "CONSTANT"
    lin = srgb2lin(col)
    sh = tuple(c * shade for c in lin)
    cr.elements[0].position = 0.0; cr.elements[0].color = (*sh, 1)
    cr.elements[1].position = 0.22; cr.elements[1].color = (*(mid and srgb2lin(mid) or lin), 1)
    if mid:
        e = cr.elements.new(0.55); e.color = (*lin, 1)
    if spec:
        e = cr.elements.new(0.92); e.color = (*srgb2lin(spec), 1)
    em = n.new("ShaderNodeEmission")
    l.new(dif.outputs[0], s2r.inputs[0]); l.new(s2r.outputs[0], ramp.inputs[0]); l.new(ramp.outputs[0], em.inputs[0])
    l.new(em.outputs[0], out.inputs[0])
    _M[k] = m; return m


def emit(name, col, strength=1.0, alpha=1.0):
    k = ("e", name)
    if k in _M: return _M[k]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; n = nt.nodes; n.clear()
    out = n.new("ShaderNodeOutputMaterial"); em = n.new("ShaderNodeEmission")
    em.inputs[0].default_value = (*srgb2lin(col), 1); em.inputs[1].default_value = strength
    if alpha < 1:
        tr = n.new("ShaderNodeBsdfTransparent"); mx = n.new("ShaderNodeMixShader")
        mx.inputs[0].default_value = alpha
        nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])
        m.surface_render_method = "BLENDED"
    else:
        nt.links.new(em.outputs[0], out.inputs[0])
    _M[k] = m; return m


def ink():
    """Обводка: чёрная, только изнанка."""
    if ("ink",) in _M: return _M[("ink",)]
    m = emit("INK", (0.05, 0.045, 0.08)); m.use_backface_culling = True
    _M[("ink",)] = m; return m


def srgb2lin(c):
    return tuple((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c[:3])


def hexc(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


# ---------- объекты ----------
def _fin(o, mat, loc, rot, sc, outline, parent, smooth=True):
    o.location = loc; o.rotation_euler = Euler([math.radians(a) for a in rot]); o.scale = sc
    if mat:
        o.data.materials.append(mat)
    if outline:
        o.data.materials.append(ink())
        md = o.modifiers.new("ol", "SOLIDIFY"); md.thickness = -outline; md.use_flip_normals = True
        md.material_offset = len(o.data.materials) - 1; md.use_rim = False
        md.use_even_offset = False
    if smooth and hasattr(o.data, "polygons"):
        for p in o.data.polygons: p.use_smooth = True
    if parent:
        o.parent = parent
    return o


def box(name, size, loc=(0, 0, 0), mat=None, rot=(0, 0, 0), bevel=0.0, outline=0.0, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.name = name
    o.scale = size; bpy.ops.object.transform_apply(scale=True)
    if bevel:
        b = o.modifiers.new("bv", "BEVEL"); b.width = bevel; b.segments = 3
    return _fin(o, mat, loc, rot, (1, 1, 1), outline, parent, smooth=bool(bevel))


def sphere(name, r=1, loc=(0, 0, 0), mat=None, sc=(1, 1, 1), rot=(0, 0, 0), outline=0.0, parent=None, seg=48):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=seg, ring_count=seg // 2); o = bpy.context.object; o.name = name
    return _fin(o, mat, loc, rot, sc, outline, parent)


def cyl(name, r, depth, loc=(0, 0, 0), mat=None, rot=(0, 0, 0), sc=(1, 1, 1), outline=0.0, parent=None, verts=48, bevel=0.0):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, vertices=verts); o = bpy.context.object; o.name = name
    if bevel:
        b = o.modifiers.new("bv", "BEVEL"); b.width = bevel; b.segments = 2
    o2 = _fin(o, mat, loc, rot, sc, outline, parent)
    if not bevel:
        for p in o2.data.polygons: p.use_smooth = abs(p.normal.z) < 0.5
    return o2


def capsule(name, r, length, loc=(0, 0, 0), mat=None, rot=(0, 0, 0), outline=0.0, parent=None):
    """Палка с круглыми концами вдоль оси Z, начало координат — в верхнем конце."""
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=32, ring_count=16); o = bpy.context.object; o.name = name
    for v in o.data.vertices:
        if v.co.z < 0: v.co.z -= length
    return _fin(o, mat, loc, rot, (1, 1, 1), outline, parent)


def torus(name, R, r, loc=(0, 0, 0), mat=None, rot=(0, 0, 0), sc=(1, 1, 1), outline=0.0, parent=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=48, minor_segments=12); o = bpy.context.object; o.name = name
    return _fin(o, mat, loc, rot, sc, outline, parent)


def plane(name, size, loc=(0, 0, 0), mat=None, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_plane_add(size=1); o = bpy.context.object; o.name = name
    o.scale = (size[0], size[1], 1); bpy.ops.object.transform_apply(scale=True)
    return _fin(o, mat, loc, rot, (1, 1, 1), 0, parent, smooth=False)


def empty(name, loc=(0, 0, 0), rot=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = Euler([math.radians(a) for a in rot])
    if parent: o.parent = parent
    return o


def line(name, pts, w=0.02, mat=None, parent=None, cyclic=False, loc=(0, 0, 0), rot=(0, 0, 0)):
    """Линия-трубка по точкам (тушь)."""
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"
    cu.bevel_depth = w; cu.bevel_resolution = 3; cu.use_fill_caps = True
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
    sp.use_cyclic_u = cyclic
    o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o)
    o.data.materials.append(mat or ink())
    o.location = loc; o.rotation_euler = Euler([math.radians(a) for a in rot])
    if parent: o.parent = parent
    return o


def smooth_pts(pts, n=8):
    """Catmull-Rom: плавная кривая через точки."""
    P = [Vector(p) for p in pts]; out = []
    for i in range(len(P) - 1):
        p0, p1, p2, p3 = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)))
    out.append(tuple(P[-1])); return out


def on_sphere(pts2, r=1.0, lift=0.012):
    """2D-точки лица (x, z) → на переднюю поверхность сферы (смотрит в -Y)."""
    return [(x, -(math.sqrt(max(r * r - x * x - z * z, 0.0)) + lift), z) for x, z in pts2]


def arc2(cx, cz, rx, rz, a0, a1, n=24):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + rz * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def text(name, body, size, loc=(0, 0, 0), rot=(90, 0, 0), mat=None, align="CENTER", parent=None, bold=False, extrude=0.0):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = body; cu.size = size; cu.align_x = align; cu.align_y = "CENTER"
    cu.extrude = extrude
    if bold:
        for fp in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"):
            try:
                cu.font = bpy.data.fonts.load(fp); break
            except Exception:
                pass
    o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o)
    o.data.materials.append(mat or emit("txt", (1, 1, 1)))
    o.location = loc; o.rotation_euler = Euler([math.radians(a) for a in rot])
    if parent: o.parent = parent
    return o


def light(name, kind, loc, energy, col=(1, 1, 1), size=1.0, rot=(0, 0, 0), target=None):
    d = bpy.data.lights.new(name, kind); d.energy = energy; d.color = col
    if kind == "AREA": d.size = size
    if kind in ("POINT", "SPOT"): d.shadow_soft_size = size
    if kind == "SUN": d.angle = math.radians(size)
    o = bpy.data.objects.new(name, d); bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = Euler([math.radians(a) for a in rot])
    if target: aim(o, target)
    return o


def camera(name, loc, target, lens=35, fstop=None, focus=None):
    d = bpy.data.cameras.new(name); d.lens = lens; d.clip_start = 0.05; d.clip_end = 500
    o = bpy.data.objects.new(name, d); bpy.context.collection.objects.link(o)
    o.location = loc; aim(o, target)
    if fstop:
        d.dof.use_dof = True; d.dof.aperture_fstop = fstop; d.dof.focus_distance = focus or (Vector(loc) - Vector(target)).length
    return o


def aim(o, target):
    d = Vector(target) - Vector(o.location)
    o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def cam_key(c, f, loc, target, lens=None, interp="BEZIER", roll=0.0):
    c.location = loc; aim(c, target)
    if roll: c.rotation_euler.rotate_axis("Z", math.radians(roll))
    key(c, "location", f, None, interp); key(c, "rotation_euler", f, None, interp)
    if lens: c.data.lens = lens; key(c.data, "lens", f, lens, interp)


def cut(f, cam):
    m = bpy.context.scene.timeline_markers.new(f"c{f}", frame=f); m.camera = cam
