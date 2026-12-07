"""V10 PLAN-FULL-V5.2 — library Blender: karakter 3D, tangan shape-key,
set Keluarga B, ACT-CUP, kamera, post, lint. Semua objek 3D berlampu nyata."""
import math, os
import bpy
from mathutils import Vector, Matrix, Quaternion

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "tex")
INK = (0.035, 0.032, 0.040, 1)

# ---------------------------------------------------------------- util
def clear_scene():
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete()
    for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.cameras,
                 bpy.data.lights, bpy.data.curves):
        pass

def srgb(hexstr):
    h = hexstr.lstrip('#')
    vals = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
                 for v in vals) + (1,)

def link(obj, parent=None):
    bpy.context.collection.objects.link(obj)
    if parent: obj.parent = parent
    return obj

def no_shadow(obj):
    try: obj.cycles_visibility.shadow = False
    except Exception:
        try: obj.visible_shadow = False
        except Exception: pass
    return obj

def smooth(obj):
    for p in obj.data.polygons: p.use_smooth = True
    return obj

def mesh_obj(name, verts, faces, mat=None, parent=None, uvs=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces); me.update()
    if uvs:
        layer = me.uv_layers.new(name="UV")
        for loop in me.loops:
            layer.data[loop.index].uv = uvs[loop.vertex_index]
    ob = bpy.data.objects.new(name, me)
    if mat: me.materials.append(mat)
    return link(smooth(ob), parent)

def prim(kind, name, loc, scale, mat=None, parent=None, rot=(0, 0, 0), **kw):
    ops = {'cube': bpy.ops.mesh.primitive_cube_add,
           'sphere': bpy.ops.mesh.primitive_uv_sphere_add,
           'ico': bpy.ops.mesh.primitive_ico_sphere_add,
           'cyl': bpy.ops.mesh.primitive_cylinder_add,
           'cone': bpy.ops.mesh.primitive_cone_add,
           'torus': bpy.ops.mesh.primitive_torus_add,
           'plane': bpy.ops.mesh.primitive_plane_add}
    ops[kind](location=loc, rotation=rot, **kw)
    ob = bpy.context.object; ob.name = name; ob.scale = scale
    if mat: ob.data.materials.append(mat)
    if parent: ob.parent = parent
    return smooth(ob) if kind != 'cube' else ob

def rounded_box(name, loc, size, mat=None, parent=None, rot=(0, 0, 0), bevel=0.18):
    ob = prim('cube', name, loc, (size[0]/2, size[1]/2, size[2]/2), mat, parent, rot)
    mod = ob.modifiers.new("bev", 'BEVEL')
    mod.width = min(size) * bevel; mod.segments = 3
    sub = ob.modifiers.new("sub", 'SUBSURF'); sub.levels = 1; sub.render_levels = 1
    return smooth(ob)

# ---------------------------------------------------------------- material
_mats = {}
def _noise_bump(nt, bsdf, scale=6.0, strength=0.25):
    tex = nt.nodes.new('ShaderNodeTexNoise'); tex.inputs['Scale'].default_value = scale
    tex.inputs['Detail'].default_value = 4
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = strength
    bump.inputs['Distance'].default_value = 0.02
    nt.links.new(tex.outputs['Fac'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return tex

def mat_color(name, hexcol, rough=0.82, metallic=0.0, noise_scale=7.0, var=0.10):
    if name in _mats: return _mats[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = metallic
    base = srgb(hexcol)
    tex = _noise_bump(nt, bsdf, noise_scale, 0.18)
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = tuple(c * (1 - var) for c in base[:3]) + (1,)
    ramp.color_ramp.elements[1].color = tuple(min(1, c * (1 + var)) for c in base[:3]) + (1,)
    nt.links.new(tex.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    _mats[name] = m; return m

def mat_tex(name, texfile, rough=0.85, repeat=(1, 1), bump=0.3, tint=None):
    key = name
    if key in _mats: return _mats[key]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs['Roughness'].default_value = rough
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (repeat[0], repeat[1], 1)
    img = nt.nodes.new('ShaderNodeTexImage')
    img.image = bpy.data.images.load(os.path.join(TEX, texfile))
    img.extension = 'REPEAT'
    nt.links.new(tc.outputs['UV'], mp.inputs['Vector'])
    nt.links.new(mp.outputs['Vector'], img.inputs['Vector'])
    if tint:
        mix = nt.nodes.new('ShaderNodeMixRGB'); mix.blend_type = 'MULTIPLY'
        mix.inputs['Fac'].default_value = 1
        mix.inputs[2].default_value = srgb(tint)
        nt.links.new(img.outputs['Color'], mix.inputs[1])
        nt.links.new(mix.outputs['Color'], bsdf.inputs['Base Color'])
    else:
        nt.links.new(img.outputs['Color'], bsdf.inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = 0.015
    nt.links.new(img.outputs['Color'], bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], bsdf.inputs['Normal'])
    _mats[key] = m; return m

def cel_mat(name, hexcol=None, texfile=None, repeat=(1, 1)):
    """Cel 2 nada (rencana §4.1): Diffuse -> ShaderToRGB -> ramp -> kali warna dasar.
    Tetap menerima bayangan nyata lampu set."""
    if name in _mats: return _mats[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    diff = nt.nodes.new('ShaderNodeBsdfDiffuse')
    diff.inputs['Color'].default_value = (1, 1, 1, 1)
    diff.inputs['Roughness'].default_value = 0.9
    s2r = nt.nodes.new('ShaderNodeShaderToRGB')
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.interpolation = 'EASE'
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.90, 0.85, 0.79, 1)   # bayangan hangat lembut
    ramp.color_ramp.elements[1].position = 0.42
    ramp.color_ramp.elements[1].color = (1.02, 1.0, 0.96, 1)
    mix = nt.nodes.new('ShaderNodeMixRGB'); mix.blend_type = 'MULTIPLY'
    mix.inputs['Fac'].default_value = 1
    if texfile:
        tc = nt.nodes.new('ShaderNodeTexCoord')
        mp = nt.nodes.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (repeat[0], repeat[1], 1)
        img = nt.nodes.new('ShaderNodeTexImage')
        img.image = bpy.data.images.load(os.path.join(TEX, texfile))
        img.extension = 'REPEAT'
        nt.links.new(tc.outputs['UV'], mp.inputs['Vector'])
        nt.links.new(mp.outputs['Vector'], img.inputs['Vector'])
        nt.links.new(img.outputs['Color'], mix.inputs[1])
    else:
        mix.inputs[1].default_value = srgb(hexcol)
    nt.links.new(diff.outputs[0], s2r.inputs[0])
    nt.links.new(s2r.outputs['Color'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], mix.inputs[2])
    emis = nt.nodes.new('ShaderNodeEmission')
    emis.inputs['Strength'].default_value = 1.06
    nt.links.new(mix.outputs['Color'], emis.inputs['Color'])
    nt.links.new(emis.outputs[0], out.inputs['Surface'])
    _mats[name] = m; return m

def mat_glass(name="kaca", alpha=0.16, tint="#CFE4EA"):
    if name in _mats: return _mats[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.inputs['Base Color'].default_value = srgb(tint)
    bsdf.inputs['Roughness'].default_value = 0.03
    bsdf.inputs['Alpha'].default_value = alpha
    nt.links.new(bsdf.outputs[0], out.inputs['Surface'])
    try: m.surface_render_method = 'BLENDED'
    except Exception:
        try: m.blend_method = 'BLEND'
        except Exception: pass
    _mats[name] = m; return m

def mat_emissive(name, hexcol, strength=4.0):
    if name in _mats: return _mats[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    e = nt.nodes.new('ShaderNodeEmission')
    e.inputs['Color'].default_value = srgb(hexcol)
    e.inputs['Strength'].default_value = strength
    nt.links.new(e.outputs[0], out.inputs['Surface'])
    _mats[name] = m; return m

def mat_face(expr, darto=False):
    name = f"wajah_{expr}_{'darto' if darto else 'umum'}"
    if name in _mats: return _mats[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    img = nt.nodes.new('ShaderNodeTexImage')
    img.image = bpy.data.images.load(os.path.join(
        TEX, f"face_{expr}{'_darto' if darto else ''}.png"))
    emis = nt.nodes.new('ShaderNodeEmission'); emis.inputs['Strength'].default_value = 0.92
    transp = nt.nodes.new('ShaderNodeBsdfTransparent')
    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(img.outputs['Alpha'], mix.inputs['Fac'])
    nt.links.new(transp.outputs[0], mix.inputs[1])
    nt.links.new(img.outputs['Color'], emis.inputs['Color'])
    nt.links.new(emis.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs['Surface'])
    try: m.surface_render_method = 'BLENDED'
    except Exception:
        try: m.blend_method = 'BLEND'
        except Exception: pass
    _mats[name] = m; return m

def outline_mat():
    if 'kontur' in _mats: return _mats['kontur']
    m = bpy.data.materials.new('kontur'); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    e = nt.nodes.new('ShaderNodeEmission')
    e.inputs['Color'].default_value = INK; e.inputs['Strength'].default_value = 1.0
    nt.links.new(e.outputs[0], out.inputs['Surface'])
    m.use_backface_culling = True
    _mats['kontur'] = m; return m

def transparent_mat():
    if 'transparan_hull' in _mats: return _mats['transparan_hull']
    m = bpy.data.materials.new('transparan_hull'); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    nt.links.new(tr.outputs[0], out.inputs['Surface'])
    try: m.surface_render_method = 'BLENDED'
    except Exception:
        try: m.blend_method = 'BLEND'
        except Exception: pass
    _mats['transparan_hull'] = m; return m

def add_outline(obj, thickness=0.010):
    """Inverted hull klasik: salinan mesh digeser sepanjang normal verteks,
    normal dibalik, material hitam backface-culling. Tanpa solidify/transparan
    (solidify+transparan menutup karakter di Eevee Next)."""
    hull = bpy.data.objects.new(obj.name + "_kontur", obj.data.copy())
    hull.parent = obj.parent
    hull.location = obj.location; hull.rotation_euler = obj.rotation_euler
    hull.scale = obj.scale
    bpy.context.collection.objects.link(hull)
    me = hull.data
    me.materials.clear(); me.materials.append(outline_mat())
    for p in me.polygons: p.material_index = 0
    me.update()
    normals = [v.normal.copy() for v in me.vertices]
    if me.shape_keys:
        for kb in me.shape_keys.key_blocks:
            for i, v in enumerate(kb.data):
                v.co = v.co + normals[i] * thickness
    for i, v in enumerate(me.vertices):
        v.co = v.co + normals[i] * thickness
    me.flip_normals()
    me.update()
    hull['hull_thickness'] = thickness
    no_shadow(hull)
    return hull

def update_hull(base_obj, hull):
    """Perbarui hull dinamis (tabung/bell) dari verteks + normal mesh dasar."""
    if hull is None: return
    t = hull.get('hull_thickness', 0.01)
    bm, hm = base_obj.data, hull.data
    bm.update()
    for i, v in enumerate(bm.vertices):
        hm.vertices[i].co = v.co + v.normal * t
    hm.update()

def sync_outline(obj, hull):
    hull.location = obj.location; hull.rotation_euler = obj.rotation_euler
    hull.scale = obj.scale
    if hull.data is not obj.data and obj.data.name.startswith("tabung"):
        pass

# ---------------------------------------------------------------- geometri
def tube_verts(points, radii, sides=14):
    """Tabung kontinu melalui titik sendi (Catmull-Rom), radius meruncing."""
    pts = [Vector(p) for p in points]
    # sampel spline
    ext = [pts[0] * 2 - pts[1]] + pts + [pts[-1] * 2 - pts[-2]]
    samples, rads = [], []
    nseg = 10
    for i in range(len(pts) - 1):
        for j in range(nseg):
            t = j / nseg
            p = 0.5 * ((2 * ext[i+1]) + (-ext[i] + ext[i+2]) * t +
                       (2*ext[i] - 5*ext[i+1] + 4*ext[i+2] - ext[i+3]) * t*t +
                       (-ext[i] + 3*ext[i+1] - 3*ext[i+2] + ext[i+3]) * t*t*t)
            samples.append(p)
            rads.append(radii[i] * (1 - t) + radii[i+1] * t)
    samples.append(pts[-1]); rads.append(radii[-1])
    # jumlah ring tetap 21 agar topologi tidak berubah antar pose
    fixed_s, fixed_r = [], []
    for i in range(21):
        t = i / 20 * (len(samples) - 1)
        lo = int(t); hi = min(lo + 1, len(samples) - 1); fr = t - lo
        fixed_s.append(samples[lo].lerp(samples[hi], fr))
        fixed_r.append(rads[lo] * (1 - fr) + rads[hi] * fr)
    samples, rads = fixed_s, fixed_r
    # frame paralel-transport
    tang = [(samples[min(i+1, len(samples)-1)] - samples[max(i-1, 0)]).normalized()
            for i in range(len(samples))]
    n0 = Vector((0, 0, 1))
    if abs(tang[0].dot(n0)) > 0.9: n0 = Vector((1, 0, 0))
    normal = (n0 - tang[0] * n0.dot(tang[0])).normalized()
    verts, faces, uvs = [], [], []
    for i, (c, r, tg) in enumerate(zip(samples, rads, tang)):
        normal = (normal - tg * normal.dot(tg)).normalized()
        binorm = tg.cross(normal)
        for k in range(sides):
            a = 2 * math.pi * k / sides
            v = c + (normal * math.cos(a) + binorm * math.sin(a)) * r
            verts.append(tuple(v)); uvs.append((k / sides, i / (len(samples) - 1)))
    for i in range(len(samples) - 1):
        for k in range(sides):
            a, b = i * sides + k, i * sides + (k + 1) % sides
            faces.append((a, b, b + sides, a + sides))
    # tutup ujung (kipas ke titik pusat)
    c0 = len(verts); verts.append(tuple(samples[0] - tang[0] * rads[0] * 0.7)); uvs.append((0.5, 0))
    c1 = len(verts); verts.append(tuple(samples[-1] + tang[-1] * rads[-1] * 0.7)); uvs.append((0.5, 1))
    last = (len(samples) - 1) * sides
    for k in range(sides):
        faces.append((c0, (k + 1) % sides, k))
        faces.append((c1, last + k, last + (k + 1) % sides))
    return verts, faces, uvs

class Tube:
    """Satu tabung kontinu; geometri diperbarui per pose (topologi tetap)."""
    def __init__(self, name, mat, parent, sides=14, outline=0.006, mat2=None):
        self.sides = sides; self.mat2 = mat2
        verts, faces, uvs = tube_verts([(0, 0, 0), (0, 0, -0.3), (0, 0, -0.6)],
                                       [0.02, 0.02, 0.018], sides)
        self.obj = mesh_obj(name, verts, faces, mat, parent, uvs)
        if mat2: self.obj.data.materials.append(mat2)
        self.hull = add_outline(self.obj, outline) if outline else None
        self.n = len(verts)
    def set(self, points, radii, split_v=None):
        verts, faces, uvs = tube_verts(points, radii, self.sides)
        me = self.obj.data
        for i, v in enumerate(verts): me.vertices[i].co = v
        me.update()
        update_hull(self.obj, self.hull)
        if self.mat2 and split_v is not None:
            for p in me.polygons:
                vs = [uvs[vi][1] for vi in p.vertices]
                p.material_index = 0 if sum(vs) / len(vs) < split_v else 1


def lathe(name, profile, mat, parent=None, sides=36, scale_xy=(1, 1), uv_repeat=(1, 1)):
    """profile: [(r, z), ...] dari bawah ke atas."""
    verts, faces, uvs = [], [], []
    for j, (r, z) in enumerate(profile):
        for k in range(sides):
            a = 2 * math.pi * k / sides
            verts.append((r * math.cos(a) * scale_xy[0], r * math.sin(a) * scale_xy[1], z))
            uvs.append((k / sides * uv_repeat[0], j / (len(profile) - 1) * uv_repeat[1]))
    for j in range(len(profile) - 1):
        for k in range(sides):
            a, b = j * sides + k, j * sides + (k + 1) % sides
            faces.append((a, b, b + sides, a + sides))
    return mesh_obj(name, verts, faces, mat, parent, uvs)

def profile_smooth(pts, n=26):
    """Interpolasi Catmull-Rom profil (r,z)."""
    ext = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(len(pts) - 1):
        for j in range(n // (len(pts) - 1)):
            t = j / (n // (len(pts) - 1))
            vals = []
            for c in range(2):
                p = [ext[i + k][c] for k in range(4)]
                vals.append(0.5 * ((2*p[1]) + (-p[0]+p[2])*t +
                                   (2*p[0]-5*p[1]+4*p[2]-p[3])*t*t +
                                   (-p[0]+3*p[1]-3*p[2]+p[3])*t*t*t))
            out.append((max(0.001, vals[0]), vals[1]))
    out.append(pts[-1]); return out

def face_patch(name, radius, mat, parent):
    """Patch bola di depan kepala (+Y) untuk decal wajah garis tipis."""
    verts, faces, uvs = [], [], []
    nu, nv = 20, 20
    for j in range(nv + 1):
        v = j / nv
        phi = math.radians(38 - 76 * v)          # dari atas ke bawah
        for i in range(nu + 1):
            u = i / nu
            theta = math.radians(-42 + 84 * u)   # kiri-kanan dari +Y
            r = radius * 1.012
            x = r * math.cos(phi) * math.sin(theta)
            y = r * math.cos(phi) * math.cos(theta)
            z = r * math.sin(phi)
            verts.append((x, y, z)); uvs.append((u, 1 - v))
    for j in range(nv):
        for i in range(nu):
            a = j * (nu + 1) + i
            faces.append((a, a + 1, a + nu + 2, a + nu + 1))
    ob = mesh_obj(name, verts, faces, mat, parent, uvs)
    no_shadow(ob)
    return ob

# ---------------------------------------------------------------- tangan 3D + 10 gestur shape key
GESTURES = {  # curl per jari (telunjuk,tengah,manis), spread, mode jempol, ekstensi telunjuk
 'rileks':   ((0.45, 0.55, 0.65), 0.06, 'rest', 1.0),
 'terbuka':  ((0.02, 0.02, 0.05), 0.16, 'out', 1.0),
 'menunjuk': ((0.0, 2.3, 2.4), 0.05, 'across', 1.35),
 'genggam':  ((1.35, 1.45, 1.55), 0.10, 'wrap', 1.0),
 'kepal':    ((2.45, 2.5, 2.55), 0.0, 'across', 0.92),
 'jepit':    ((0.85, 2.3, 2.4), 0.04, 'pinch', 1.0),
 'datar':    ((0.06, 0.06, 0.08), 0.03, 'side', 1.0),
 'lambai':   ((0.28, 0.10, 0.38), 0.42, 'out', 1.06),
 'gosok':    ((0.75, 0.80, 0.85), 0.0, 'pinch', 0.95),
 'jempol':   ((2.45, 2.5, 2.55), 0.0, 'up', 0.92),
}
GESTURE_ORDER = list(GESTURES.keys())

def _capsule_verts(base, direction, length, radius, sides=12, rings=7):
    d = Vector(direction).normalized()
    n0 = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))
    n = (n0 - d * n0.dot(d)).normalized(); b = d.cross(n)
    verts, faces = [], []
    prof = [(0.0, 0.55), (0.12, 0.92), (0.3, 1.0), (0.7, 0.96), (0.88, 0.82), (1.0, 0.30)]
    for t, rf in prof:
        c = Vector(base) + d * (length * t)
        for k in range(sides):
            a = 2 * math.pi * k / sides
            verts.append(tuple(c + (n * math.cos(a) + b * math.sin(a)) * radius * rf))
    for j in range(len(prof) - 1):
        for k in range(sides):
            a, bb = j * sides + k, j * sides + (k + 1) % sides
            faces.append((a, bb, bb + sides, a + sides))
    return verts, faces

def build_hand(name, H, side, mat, parent):
    """Telapak membulat + 3 jari + jempol, satu mesh, grup per bagian.
    Lokal: pergelangan di origin, jari +Y, telapak menghadap -Z."""
    parts = []  # (verts, faces, group)
    # telapak: kotak membulat manual (grid ellipsoid terpotong)
    pv, pf = [], []
    nu, nv = 14, 10
    pw, pl, pt = 0.068*H, 0.072*H, 0.024*H   # setengah lebar/panjang/tebal
    for j in range(nv + 1):
        v = j / nv; y = -0.01*H + v * (pl + 0.01*H)
        taper = 0.82 + 0.18 * math.sin(v * math.pi * 0.72)
        for i in range(nu + 1):
            a = 2 * math.pi * i / nu
            pv.append((pw * taper * math.cos(a), y, pt * math.sin(a)))
    for j in range(nv):
        for i in range(nu):
            a = j * (nu + 1) + i
            pf.append((a, a + 1, a + nu + 2, a + nu + 1))
    parts.append((pv, pf, 'palm'))
    finger_x = [side * 0.046*H, 0.0, -side * 0.046*H]
    finger_len = [0.128*H, 0.138*H, 0.120*H]
    finger_base_y = 0.062*H
    for fi in range(3):
        v, f = _capsule_verts((finger_x[fi], finger_base_y, 0), (0, 1, 0),
                              finger_len[fi], 0.023*H)
        parts.append((v, f, f'finger{fi}'))
    thumb_base = (side * 0.068*H, 0.012*H, -0.006*H)
    v, f = _capsule_verts(thumb_base, (side * 0.62, 0.78, -0.08), 0.095*H, 0.024*H)
    parts.append((v, f, 'thumb'))
    verts, faces, groups = [], [], []
    for v, f, g in parts:
        off = len(verts); verts += v
        faces += [tuple(i + off for i in fc) for fc in f]
        groups += [g] * len(v)
    ob = mesh_obj(name, verts, faces, mat, parent)
    for g in ('palm', 'finger0', 'finger1', 'finger2', 'thumb'):
        vg = ob.vertex_groups.new(name=g)
        vg.add([i for i, gg in enumerate(groups) if gg == g], 1.0, 'REPLACE')
    # shape key per gestur
    basis = [Vector(v) for v in verts]
    ob.shape_key_add(name='Basis')
    for gname, (curls, spread, thumb_mode, ext) in GESTURES.items():
        sk = ob.shape_key_add(name=gname)
        for i, (v0, g) in enumerate(zip(basis, groups)):
            v = v0.copy()
            if g.startswith('finger'):
                fi = int(g[-1]); base = Vector((finger_x[fi], finger_base_y, 0))
                rel = v - base
                if fi == 0: rel.y *= ext
                # spread mengelilingi Z di pangkal
                sp = spread * (1 if fi == 0 else (-1 if fi == 2 else 0)) * side
                cs, sn = math.cos(sp), math.sin(sp)
                rel = Vector((rel.x * cs - rel.y * sn, rel.x * sn + rel.y * cs, rel.z))
                # curl progresif ke arah telapak (-Z)
                t = max(0.0, min(1.0, rel.y / finger_len[fi]))
                a = curls[fi] * (0.25 + 0.75 * t) * t
                ca, sa = math.cos(a), math.sin(a)
                rel = Vector((rel.x, rel.y * ca + rel.z * sa, -rel.y * sa + rel.z * ca))
                v = base + rel
            elif g == 'thumb':
                base = Vector(thumb_base); rel = v - base
                if thumb_mode == 'out':
                    a = -side * 0.35
                    rel = Vector((rel.x * math.cos(a) - rel.y * math.sin(a),
                                  rel.x * math.sin(a) + rel.y * math.cos(a), rel.z))
                elif thumb_mode in ('across', 'wrap'):
                    # jempol melintang di depan jari (ke -X*side, sedikit -Z)
                    a = side * (1.15 if thumb_mode == 'across' else 0.95)
                    rel = Vector((rel.x * math.cos(a) - rel.y * math.sin(a),
                                  rel.x * math.sin(a) + rel.y * math.cos(a), rel.z - 0.012*H))
                elif thumb_mode == 'up':
                    a = side * 0.55
                    rel = Vector((rel.x * math.cos(a) - rel.y * math.sin(a),
                                  rel.x * math.sin(a) + rel.y * math.cos(a), rel.z))
                    rel.y *= 1.12
                elif thumb_mode == 'pinch':
                    a = side * 0.62
                    rel = Vector((rel.x * math.cos(a) - rel.y * math.sin(a),
                                  rel.x * math.sin(a) + rel.y * math.cos(a), rel.z - 0.01*H))
                elif thumb_mode == 'side':
                    a = -side * 0.12
                    rel = Vector((rel.x * math.cos(a) - rel.y * math.sin(a),
                                  rel.x * math.sin(a) + rel.y * math.cos(a), rel.z))
                v = base + rel
            sk.data[i].co = v
    hull = add_outline(ob, 0.0035)
    return {'obj': ob, 'hull': hull, 'side': side}

def set_gesture(hand, gesture, amount=1.0):
    for ob in (hand['obj'], hand['hull']):
        if ob.data.shape_keys:
            for kb in ob.data.shape_keys.key_blocks[1:]:
                kb.value = amount if kb.name == gesture else 0.0

def orient_hand(hand, wrist, finger_dir, palm_normal):
    y = Vector(finger_dir).normalized()
    z = -Vector(palm_normal).normalized()          # punggung tangan
    x = y.cross(z).normalized(); z = x.cross(y).normalized()
    m = Matrix((x, y, z)).transposed().to_4x4() @ Matrix.Diagonal((1.08, 1.08, 1.08, 1))
    m.translation = Vector(wrist)
    hand['obj'].matrix_local = m
    hand['hull'].matrix_local = m

# ---------------------------------------------------------------- karakter
CHARS = {
 'darto': dict(H=0.471, torso_h=1.05, arm=1.05, leg=1.25, hip_z=0.66,
               torso_mat=lambda: cel_mat('koko_cel', texfile='koko.png', repeat=(1.6, 1.2)),
               sleeve='#D9C9A3', leg_mat=('#F3EDE2', None), darto=True,
               hexes=[('kepala', '#F7F4EE'), ('koko', '#D9C9A3'), ('sarung', '#1E3A5F'),
                      ('peci', '#15151B'), ('sandal', '#2E7D4F')]),
 'rani': dict(H=0.470, torso_h=1.00, arm=1.00, leg=1.20, hip_z=0.645,
              torso_mat=lambda: cel_mat('tunik_cel', texfile='tunik.png', repeat=(3, 2)),
              sleeve='#2FA39A', leg_mat=('#22304F', None), darto=False,
              hexes=[('kepala', '#F7F4EE'), ('tunik', '#2FA39A'), ('celana', '#22304F'),
                     ('rambut', '#241A16'), ('sneaker', '#F2F2EE')]),
 'dito': dict(H=0.448, torso_h=0.80, arm=0.85, leg=0.90, hip_z=0.50,
              torso_mat=lambda: cel_mat('kaus_cel', texfile='kaus_kuning.png', repeat=(3, 2)),
              sleeve='#F2C230', leg_mat=('#22304F', '#F3EDE2'), darto=False,
              hexes=[('kepala', '#F7F4EE'), ('kaus', '#F2C230'), ('celana', '#22304F'),
                     ('sepatu', '#D7263D'), ('rambut', '#241A16')]),
}

def ik_elbow(S, T, L1, L2, pole):
    S, T = Vector(S), Vector(T)
    d = T - S; dist = max(0.05, min(d.length, (L1 + L2) * 0.999))
    dirv = d.normalized(); T = S + dirv * dist
    a = (L1*L1 - L2*L2 + dist*dist) / (2 * dist)
    h = math.sqrt(max(0.0, L1*L1 - a*a))
    pole = Vector(pole)
    perp = pole - dirv * pole.dot(dirv)
    if perp.length < 1e-4: perp = Vector((0, -1, 0)) - dirv * dirv.y
    perp.normalize()
    return T, S + dirv * a + perp * h

class Character:
    def __init__(self, key):
        spec = CHARS[key]; self.key = key; self.spec = spec; H = spec['H']; self.H = H
        root = bpy.data.objects.new(f"root_{key}", None)
        bpy.context.collection.objects.link(root); self.root = root
        skin = cel_mat('kulit_cel', '#F7F4EE')
        limb = cel_mat('anggota_cel', '#F3EDE2')
        # torso lunak kacang
        th = spec['torso_h'] * H
        prof = profile_smooth([(0.02*H, -0.14*H), (0.30*H, -0.11*H), (0.375*H, 0.02*H),
                               (0.355*H, 0.34*th), (0.40*H, 0.62*th), (0.425*H, 0.86*th),
                               (0.31*H, 0.97*th), (0.14*H, th)], 30)
        self.torso = lathe(f"torso_{key}", prof, spec['torso_mat'](), root,
                           sides=40, scale_xy=(1, 0.70))
        self.torso_hull = add_outline(self.torso, 0.009)
        # leher + kepala bola
        self.neck = Tube(f"leher_{key}", limb, root, outline=0.007)
        self.head = prim('sphere', f"kepala_{key}", (0, 0, 1.3), (1, 1, 1),
                         skin, root, segments=48, ring_count=32)
        self.head.data.transform(Matrix.Diagonal((0.5*H, 0.485*H, 0.5*H, 1)))
        sub = self.head.modifiers.new("sub", 'SUBSURF'); sub.levels = 1; sub.render_levels = 1
        self.head_hull = add_outline(self.head, 0.009)
        self.face = face_patch(f"wajah_{key}", 0.5*H, mat_face('netral', spec['darto']), self.head)
        self.face.scale = (1, 0.985, 1)
        # anggota: satu tabung kontinu per lengan/kaki
        sleeve = cel_mat(f"lengan_{key}", spec['sleeve'])
        self.arm_r = Tube(f"lengan_kanan_{key}", sleeve, root, mat2=limb)
        self.arm_l = Tube(f"lengan_kiri_{key}", sleeve, root, mat2=limb)
        legm = cel_mat(f"kaki_{key}", spec['leg_mat'][0])
        legm2 = cel_mat(f"kaki2_{key}", spec['leg_mat'][1]) if spec['leg_mat'][1] else None
        self.leg_r = Tube(f"kaki_kanan_{key}", legm, root, mat2=legm2)
        self.leg_l = Tube(f"kaki_kiri_{key}", legm, root, mat2=legm2)
        self.hand_r = build_hand(f"tangan_kanan_{key}", H, +1, limb, root)
        self.hand_l = build_hand(f"tangan_kiri_{key}", H, -1, limb, root)
        self.foot_r = self._foot(+1); self.foot_l = self._foot(-1)
        self.extra = {}
        if key == 'darto': self._darto_extra()
        elif key == 'rani': self._rani_extra()
        elif key == 'dito': self._dito_extra()
        self.expr = 'netral'

    def _foot(self, side):
        key, H = self.key, self.H
        grp = bpy.data.objects.new(f"kaki_alas_{key}_{side}", None)
        bpy.context.collection.objects.link(grp); grp.parent = self.root
        if key == 'darto':   # sandal jepit 3D hijau: sol + tali Y
            sole = rounded_box(f"sandal_sol_{side}", (0, 0.05*H, 0.018*H),
                               (0.165*H, 0.42*H, 0.035*H), cel_mat('sandal', '#2E7D4F'), grp)
            add_outline(sole, 0.006)
            strap = Tube(f"sandal_tali_{side}", cel_mat('sandal_tali', '#256B42'), grp, outline=0.004)
            strap.set([(0, 0.24*H, 0.03*H), (0, 0.16*H, 0.11*H), (-0.085*H, 0.02*H, 0.035*H)],
                      [0.016*H]*3)
            strap2 = Tube(f"sandal_tali2_{side}", cel_mat('sandal_tali', '#256B42'), grp, outline=0.004)
            strap2.set([(0, 0.24*H, 0.03*H), (0, 0.16*H, 0.11*H), (0.085*H, 0.02*H, 0.035*H)],
                       [0.016*H]*3)
        else:                # sneaker / sepatu merah sol putih
            col = '#F2F2EE' if key == 'rani' else '#D7263D'
            accent = '#2FA39A' if key == 'rani' else '#F7F4EE'
            sole = rounded_box(f"sol_{key}_{side}", (0, 0.05*H, 0.035*H),
                               (0.19*H, 0.46*H, 0.06*H), cel_mat('sol_putih', '#F7F4EE'), grp)
            add_outline(sole, 0.006)
            upper = prim('sphere', f"sepatu_{key}_{side}", (0, 0.03*H, 0.10*H),
                         (0.088*H, 0.21*H, 0.078*H), cel_mat(f'sepatu_{key}', col), grp,
                         segments=28, ring_count=18)
            add_outline(upper, 0.007)
            for i in range(3):  # tali sepatu
                prim('torus', f"tali_{key}_{side}_{i}", (0, (0.10 - i*0.07)*H, 0.165*H),
                     (1, 1, 0.45), cel_mat(f'tali_{key}', accent), grp,
                     rot=(math.radians(72), 0, 0), major_radius=0.062*H, minor_radius=0.011*H,
                     major_segments=20, minor_segments=8)
            if key == 'dito':  # kaus kaki putih
                prim('cyl', f"kauskaki_{side}", (0, -0.06*H, 0.17*H), (0.055*H, 0.055*H, 0.07*H),
                     cel_mat('kauskaki', '#F7F4EE'), grp, vertices=20)
        return grp

    def _darto_extra(self):
        H = self.H
        # songkok: lathe membulat (bawah lebar, atas menyempit + kubah landai)
        peci = lathe('peci_darto', profile_smooth(
            [(0.001, 0.30*H), (0.30*H, 0.30*H), (0.345*H, 0.34*H), (0.335*H, 0.44*H),
             (0.305*H, 0.53*H), (0.24*H, 0.575*H), (0.12*H, 0.595*H), (0.001, 0.60*H)], 30),
            cel_mat('peci', '#23232C'), self.head, sides=40, scale_xy=(1, 0.92))
        peci.location = (0.01*H, -0.05*H, 0)
        peci.rotation_euler = (math.radians(4), math.radians(-3), 0)
        add_outline(peci, 0.005)
        band = prim('torus', 'peci_band', (0.01*H, -0.05*H, 0.345*H), (1, 0.92, 0.55),
                    cel_mat('peci_band', '#33333F'), self.head,
                    rot=(math.radians(4), math.radians(-3), 0),
                    major_radius=0.338*H, minor_radius=0.016*H,
                    major_segments=40, minor_segments=8)
        # kerah koko + 4 kancing 3D (parent torso)
        th = self.spec['torso_h'] * H
        collar = prim('torus', 'kerah_koko', (0, 0.01*H, 0.965*th), (1, 0.72, 0.5),
                      cel_mat('kerah', '#C9B586'), self.torso, major_radius=0.15*H,
                      minor_radius=0.032*H, major_segments=28, minor_segments=10)
        for i in range(4):
            z = th * (0.84 - i * 0.17)
            y = 0.70 * (0.415 - i * 0.012) * H
            prim('sphere', f"kancing_{i}", (0, y, z), (0.026*H,)*3,
                 cel_mat('kancing', '#8A7648'), self.torso, segments=14, ring_count=10)
        # sarung kotak biru: mesh lonceng, diperbarui per pose (drape duduk)
        self.sarung = self._bell('sarung_darto', cel_mat('sarung_cel', texfile='sarung_plaid.png',
                                                         repeat=(3, 1.6)))
    def _bell(self, name, mat):
        sides, rings = 36, 9
        verts, faces, uvs = [], [], []
        for j in range(rings):
            for k in range(sides):
                verts.append((0.4*math.cos(2*math.pi*k/sides), 0.3*math.sin(2*math.pi*k/sides), -j*0.05))
                uvs.append((k/sides, j/(rings-1)))
        for j in range(rings - 1):
            for k in range(sides):
                a, b = j*sides+k, j*sides+(k+1) % sides
                faces.append((a, b, b+sides, a+sides))
        ob = mesh_obj(name, verts, faces, mat, self.root, uvs)
        hull = add_outline(ob, 0.006)
        return {'obj': ob, 'hull': hull, 'sides': sides, 'rings': rings}
    def _set_bell(self, bell, waist_z, length, seated, lean_y=0.0):
        H = self.H; sides, rings = bell['sides'], bell['rings']
        verts = []
        for j in range(rings):
            t = j / (rings - 1)
            r = (0.395 + 0.055 * t) * H
            cy = lean_y + seated * 0.34*H * (t ** 1.3)
            cz = waist_z - t * length * (1 - 0.38 * seated) + seated * 0.04*H * t
            for k in range(sides):
                a = 2 * math.pi * k / sides
                fold = 1 + 0.035 * math.sin(a * 9 + t * 2)
                verts.append((r * fold * math.cos(a), cy + r * 0.72 * fold * math.sin(a), cz - seated * t * 0.20*H * max(0.0, math.sin(a))))
        for i, v in enumerate(verts): bell['obj'].data.vertices[i].co = v
        bell['obj'].data.update()
        update_hull(bell['obj'], bell['hull'])

    def _rani_extra(self):
        H = self.H
        hair = cel_mat('rambut_rani', '#241A16')
        cap = prim('sphere', 'rambut_rani', (0, -0.10*H, 0.16*H), (0.505*H, 0.49*H, 0.50*H),
                   hair, self.head, segments=40, ring_count=26)
        add_outline(cap, 0.009)
        self.ponytail = Tube('kuncir_rani', hair, self.root, outline=0.007)
        # kacamata cincin 3D
        gm = mat_color('kacamata', '#2A2A33', rough=0.35, metallic=0.4)
        for s in (-1, 1):
            prim('torus', f"kacamata_{s}", (s*0.185*H, 0.455*H, 0.045*H), (1, 1, 1), gm,
                 self.head, rot=(math.radians(90), 0, 0), major_radius=0.145*H, minor_radius=0.013*H,
                 major_segments=32, minor_segments=8)
            prim('cyl', f"gagang_kacamata_{s}", (s*0.42*H, 0.22*H, 0.10*H),
                 (0.011*H, 0.011*H, 0.24*H), gm, self.head,
                 rot=(math.radians(78), 0, math.radians(s*8)), vertices=10)
        prim('cyl', 'jembatan_kacamata', (0, 0.475*H, 0.09*H), (0.011*H, 0.011*H, 0.06*H),
             gm, self.head, rot=(0, math.radians(90), 0), vertices=10)
        # lencana palang hijau di dada
        th = self.spec['torso_h'] * H
        badge = prim('cyl', 'lencana_rani', (-0.20*H, 0.265*H, 0.72*th),
                     (0.075*H, 0.075*H, 0.014*H), cel_mat('lencana', '#F7F4EE'), self.torso,
                     rot=(math.radians(90), 0, 0), vertices=24)
        prim('cube', 'palang_v', (-0.20*H, 0.285*H, 0.72*th), (0.020*H, 0.010*H, 0.052*H),
             cel_mat('palang', '#1E9E57'), self.torso)
        prim('cube', 'palang_h', (-0.20*H, 0.285*H, 0.72*th), (0.052*H, 0.010*H, 0.020*H),
             cel_mat('palang', '#1E9E57'), self.torso)
        # rok tunik lonceng pendek
        self.skirt = self._bell('rok_tunik_rani', cel_mat('tunik_cel', texfile='tunik.png',
                                                          repeat=(3, 1)))
    def _dito_extra(self):
        H = self.H
        hair = cel_mat('rambut_dito', '#241A16')
        cap = prim('sphere', 'rambut_dito', (0, -0.12*H, 0.20*H), (0.50*H, 0.48*H, 0.49*H),
                   hair, self.head, segments=40, ring_count=26)
        add_outline(cap, 0.009)
        for i, (x, tilt) in enumerate([(-0.16, -28), (0.0, 0), (0.16, 28)]):
            spike = prim('cone', f"jambul_{i}", (x*H, 0.02*H, 0.62*H), (0.11*H, 0.11*H, 0.20*H),
                         hair, self.head, rot=(math.radians(-14), math.radians(tilt), 0),
                         vertices=16)
            add_outline(spike, 0.007)
        # bintang kecil di kaus
        th = self.spec['torso_h'] * H
        star_v, star_f = [], []
        for i in range(10):
            a = math.pi/2 + i * math.pi/5
            r = 0.11*H if i % 2 == 0 else 0.047*H
            star_v.append((r*math.cos(a), 0, r*math.sin(a)))
        star_v.append((0, 0.012*H, 0))
        for i in range(10): star_f.append((10, i, (i+1) % 10))
        star = mesh_obj('bintang_dito', star_v, star_f, cel_mat('bintang', '#FFF3C4'), self.torso)
        star.location = (0.10*H, 0.285*H, 0.62*th)
        # luka dua goresan betis kiri: decal tipis mengikuti pose kaki (diperbarui di pose)
        self.wound = Tube('luka_dito', mat_color('luka', '#C0392B', rough=0.6), self.root,
                          outline=None)
        self.wound2 = Tube('luka_dito2', mat_color('luka', '#C0392B', rough=0.6), self.root,
                           outline=None)

    def set_expr(self, expr):
        if expr != self.expr:
            self.face.data.materials[0] = mat_face(expr, self.spec['darto'])
            self.expr = expr

    def pose(self, p=None):
        """Pose lokal (menghadap +Y). p: hip_z, lean(deg), torso_roll, head_yaw/pitch/roll,
        wrist_r/l (xyz), finger_r/l, palm_r/l, gesture_r/l, ankle_r/l, foot_yaw_r/l,
        seated 0..1, breath fase, expr, sway kuncir."""
        p = p or {}; H = self.H; spec = self.spec
        hip_z = p.get('hip_z', spec['hip_z'])
        lean = math.radians(p.get('lean', 3))
        breath = 1 + 0.012 * math.sin(p.get('breath', 0) * 2 * math.pi)
        th = spec['torso_h'] * H
        self.torso.location = (0, 0, hip_z)
        self.torso.rotation_euler = (-lean, math.radians(p.get('torso_roll', 0)),
                                     math.radians(p.get('torso_yaw', 0)))
        self.torso.scale = (breath, breath, 1)
        sync_outline(self.torso, self.torso_hull)
        # titik tubuh mengikuti lean
        from mathutils import Euler
        rotm = Euler((-lean, math.radians(p.get('torso_roll', 0)),
                      math.radians(p.get('torso_yaw', 0))), 'XYZ').to_matrix()
        def lean_pt(x, y, z):
            return Vector((0, 0, hip_z)) + rotm @ Vector((x, y, z))
        neck_base = lean_pt(0, 0, th * 0.96)
        head_c = lean_pt(0, 0.01*H, th + 0.40*H)
        self.head.location = head_c
        self.head.rotation_euler = (math.radians(p.get('head_pitch', 0)),
                                    math.radians(p.get('head_roll', 0)),
                                    math.radians(p.get('head_yaw', 0)))
        sync_outline(self.head, self.head_hull)
        self.neck.set([tuple(neck_base), tuple(lean_pt(0, 0, th + 0.10*H)),
                       tuple(head_c - Vector((0, 0, 0.30*H)))],
                      [0.11*H, 0.105*H, 0.10*H])
        self.head_c = head_c; self.hip_z = hip_z
        # lengan IK
        armL = spec['arm'] * H
        for side, tube, hand in ((1, self.arm_r, self.hand_r), (-1, self.arm_l, self.hand_l)):
            nm = 'r' if side > 0 else 'l'
            S = lean_pt(side * 0.34*H, 0, th * 0.88)
            T = Vector(p.get(f'wrist_{nm}', (side * 0.52*H, 0.06*H, hip_z - 0.02)))
            pole = Vector((side * 0.8, -0.55, -0.35))
            T, E = ik_elbow(S, T, armL * 0.52, armL * 0.48, pole)
            # diameter tabung ~0.06H (spesifikasi 0.045H, dibesarkan sedikit agar terbaca di ponsel)
            tube.set([tuple(S), tuple(E), tuple(T)], [0.052*H, 0.034*H, 0.026*H], split_v=0.30)
            fdir = p.get(f'finger_{nm}', (side * 0.15, 0.25, -1))
            pnorm = p.get(f'palm_{nm}', (-side * 0.85, 0.3, 0.1))
            orient_hand(hand, T, fdir, pnorm)
            set_gesture(hand, p.get(f'gesture_{nm}', 'rileks'))
            setattr(self, f'wrist_{nm}_pos', T)
        # kaki IK
        legL = spec['leg'] * H
        for side, tube, foot in ((1, self.leg_r, self.foot_r), (-1, self.leg_l, self.foot_l)):
            nm = 'r' if side > 0 else 'l'
            S = Vector((side * 0.17*H, 0, hip_z - 0.04*H))
            T = Vector(p.get(f'ankle_{nm}', (side * 0.20*H, 0.02*H, 0.10*H)))
            pole = Vector((side * 0.38, 1.0, 0.05))
            T, K = ik_elbow(S, T, legL * 0.53, legL * 0.47, pole)
            r0 = (0.040 if self.key == 'dito' else 0.038) * H
            tube.set([tuple(S), tuple(K), tuple(T)], [r0, r0*0.85, r0*0.72],
                     split_v=0.38 if self.key == 'dito' else None)
            foot.location = (T.x, T.y - 0.02*H, max(0.0, T.z - 0.10*H))
            foot.rotation_euler = (math.radians(p.get(f'foot_pitch_{nm}', 0)), 0,
                                   math.radians(p.get(f'foot_yaw_{nm}', side * 4)))
            setattr(self, f'knee_{nm}_pos', K); setattr(self, f'ankle_{nm}_pos', T)
        seated = p.get('seated', 0)
        if self.key == 'darto':
            self._set_bell(self.sarung, hip_z + 0.16*H, 0.78*H, seated,
                           lean_y=math.sin(lean) * 0.1*H)
        elif self.key == 'rani':
            self._set_bell(self.skirt, hip_z + 0.20*H, 0.52*H, seated)
            sway = p.get('ponytail_sway', 0)
            top = head_c + Vector((0, -0.42*H, 0.34*H))
            self.ponytail.set([tuple(top),
                               tuple(top + Vector((sway*0.4, -0.30*H, -0.42*H))),
                               tuple(top + Vector((sway, -0.36*H, -0.92*H)))],
                              [0.085*H, 0.075*H, 0.045*H])
        elif self.key == 'dito':
            K, T = self.knee_l_pos, self.ankle_l_pos   # luka betis KIRI di atas kaus kaki
            a = K.lerp(T, 0.62); b = K.lerp(T, 0.88)
            off = Vector((-0.035*H, 0.045*H, 0))
            self.wound.set([tuple(a + off), tuple(b + off)], [0.009*H, 0.007*H])
            off2 = Vector((0.01*H, 0.052*H, 0))
            self.wound2.set([tuple(a + off2), tuple(b + off2)], [0.008*H, 0.006*H])
        if 'expr' in p: self.set_expr(p['expr'])
        return self

def standing_pose(char, phase=0.0, walk=0.0):
    """walk 0=diam, 1=langkah penuh (fase 0..1 siklus)."""
    H = char.H; spec = char.spec
    sw = math.sin(phase * 2 * math.pi) * walk
    bob = abs(math.cos(phase * 2 * math.pi)) * 0.03 * walk
    return dict(hip_z=spec['hip_z'] + bob, lean=3 + 4 * walk, breath=phase * 2,
        wrist_r=(0.52*H, (0.06 - 0.30 * sw)*H, spec['hip_z'] - 0.02),
        wrist_l=(-0.52*H, (0.06 + 0.30 * sw)*H, spec['hip_z'] - 0.02),
        ankle_r=(0.20*H, (0.02 + 0.42 * sw)*H, (0.10 + 0.16 * max(0, math.cos(phase*2*math.pi)) * walk)*H),
        ankle_l=(-0.20*H, (0.02 - 0.42 * sw)*H, (0.10 + 0.16 * max(0, -math.cos(phase*2*math.pi)) * walk)*H),
        gesture_r='rileks', gesture_l='rileks', expr='netral')

# ---------------------------------------------------------------- anjing + Si Peluru
class Dog:
    def __init__(self):
        root = bpy.data.objects.new("root_anjing", None)
        bpy.context.collection.objects.link(root); self.root = root
        fur = cel_mat('anjing_bulu', '#C99A5B'); cream = cel_mat('anjing_krem', '#EFE3CC')
        dark = cel_mat('anjing_gelap', '#4A3626')
        self.body = prim('sphere', 'badan_anjing', (0, 0, 0.44), (0.20, 0.34, 0.21), fur, root,
                         segments=36, ring_count=24)
        add_outline(self.body, 0.009)
        prim('sphere', 'dada_anjing', (0, 0.21, 0.35), (0.125, 0.14, 0.15), cream, root,
             segments=28, ring_count=18)
        self.head_grp = bpy.data.objects.new("kepala_anjing_grp", None)
        bpy.context.collection.objects.link(self.head_grp); self.head_grp.parent = root
        self.head_grp.location = (0, 0.40, 0.62)
        head = prim('sphere', 'kepala_anjing', (0, 0, 0), (0.185, 0.19, 0.185), fur,
                    self.head_grp, segments=36, ring_count=24)
        add_outline(head, 0.009)
        muzzle = prim('sphere', 'moncong_anjing', (0, 0.16, -0.05), (0.105, 0.135, 0.085), cream,
                             self.head_grp, segments=28, ring_count=18)
        add_outline(muzzle, 0.006)
        prim('sphere', 'hidung_anjing', (0, 0.275, -0.01), (0.045, 0.035, 0.035), dark,
             self.head_grp, segments=18, ring_count=12)
        for s in (-1, 1):
            prim('sphere', f"mata_anjing_{s}", (s*0.085, 0.155, 0.055), (0.026,)*3, dark,
                 self.head_grp, segments=14, ring_count=10)
            ear = prim('cone', f"telinga_anjing_{s}", (s*0.175, -0.03, -0.02), (0.075, 0.038, 0.15),
                       cel_mat('telinga_anjing', '#A87B42'), self.head_grp,
                       rot=(math.radians(155), math.radians(s*18), math.radians(-s*38)), vertices=18)
            add_outline(ear, 0.006)
        self.legs = []
        for sx, sy in ((1, 0.22), (-1, 0.22), (1, -0.24), (-1, -0.24)):
            self.legs.append((sx, sy, Tube(f"kaki_anjing_{sx}_{sy}", fur, root, outline=0.006)))
        self.tail = Tube('ekor_anjing', fur, root, outline=0.006)
        self.pose()
    def pose(self, phase=0.0, walk=0.0, head_pitch=0.0, wag=0.0, crouch=0.0):
        self.head_grp.rotation_euler = (math.radians(head_pitch), 0, 0)
        self.head_grp.location = (0, 0.40, 0.62 - crouch * 0.10)
        self.body.location = (0, 0, 0.44 - crouch * 0.07)
        for i, (sx, sy, tube) in enumerate(self.legs):
            sw = math.sin(phase * 2 * math.pi + (0 if i in (0, 3) else math.pi)) * walk
            hip = (sx*0.13, sy, 0.38 - crouch*0.07)
            ankle = (sx*0.14, sy + 0.16*sw, 0.035)
            knee = (sx*0.15, sy + 0.05*sw + (0.05 if sy > 0 else -0.05), 0.20)
            tube.set([hip, knee, ankle], [0.038, 0.030, 0.026])
        wagx = math.sin(wag * 2 * math.pi) * 0.10
        self.tail.set([(0, -0.33, 0.50), (wagx*0.5, -0.48, 0.62), (wagx, -0.52, 0.78)],
                      [0.032, 0.026, 0.018])

class Peluru:
    def __init__(self, V=0.44):
        root = bpy.data.objects.new("root_peluru", None)
        bpy.context.collection.objects.link(root); self.root = root; self.V = V
        # material gradien merah mengilap
        m = bpy.data.materials.new('peluru_mat'); m.use_nodes = True
        nt = m.node_tree; bsdf = nt.nodes["Principled BSDF"]
        bsdf.inputs['Roughness'].default_value = 0.24
        tc = nt.nodes.new('ShaderNodeTexCoord')
        sep = nt.nodes.new('ShaderNodeSeparateXYZ')
        ramp = nt.nodes.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].color = srgb('#5A0B14')
        ramp.color_ramp.elements[1].color = srgb('#E8323E')
        nt.links.new(tc.outputs['Object'], sep.inputs['Vector'])
        nt.links.new(sep.outputs['Z'], ramp.inputs['Fac'])
        nt.links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
        _noise_bump(nt, bsdf, 9, 0.12)
        self.mat = m
        prof = profile_smooth([(0.02*V, -0.5*V), (0.19*V, -0.48*V), (0.21*V, -0.30*V),
                               (0.205*V, 0.02*V), (0.17*V, 0.26*V), (0.10*V, 0.42*V),
                               (0.015*V, 0.5*V)], 34)
        self.body = lathe('badan_peluru', prof, m, root, sides=40)
        add_outline(self.body, 0.008)
        prim('torus', 'cincin_peluru', (0, 0, -0.40*V), (1, 1, 0.7),
             mat_color('cincin_peluru', '#7A101C', rough=0.35), root,
             major_radius=0.20*V, minor_radius=0.028*V, major_segments=36, minor_segments=10)
        prim('sphere', 'ujung_peluru', (0, 0, 0.47*V), (0.045*V,)*3,
             mat_emissive('ujung_peluru', '#FF5A5F', 1.6), root, segments=18, ring_count=12)
        spike_mat = mat_color('duri_peluru', '#8E1622', rough=0.4)
        for ring, (z, rr, n) in enumerate([(-0.24, 0.21, 9), (0.02, 0.205, 10), (0.24, 0.165, 8)]):
            for i in range(n):
                a = 2 * math.pi * (i + ring * 0.37) / n
                x, y = rr*V*math.cos(a), rr*V*math.sin(a)
                sp = prim('cone', f"duri_peluru_{ring}_{i}", (x, y, z*V),
                          (0.035*V, 0.035*V, 0.055*V), spike_mat, root,
                          rot=(math.radians(90) * math.sin(a) * -1, math.radians(90) * math.cos(a), 0),
                          vertices=10)
    def set_stealth(self, on):
        if on:
            m = mat_glass('peluru_siluman', alpha=0.25, tint='#E88A90')
            self.body.data.materials[0] = m
        else:
            self.body.data.materials[0] = self.mat

# ---------------------------------------------------------------- kamera / lampu / render
def make_camera(name="kamera"):
    cd = bpy.data.cameras.new(name)
    cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24
    cd.clip_start = 0.03; cd.clip_end = 60
    cd.dof.use_dof = True; cd.dof.aperture_fstop = 2.8
    ob = bpy.data.objects.new(name, cd)
    bpy.context.collection.objects.link(ob)
    bpy.context.scene.camera = ob
    return ob

def aim_camera(cam, pos, target, fov_deg, roll_deg=0, fstop=2.8, focus_dist=None):
    cam.location = pos
    direction = Vector(target) - Vector(pos)
    quat = direction.to_track_quat('-Z', 'Y')
    roll = Quaternion(direction.normalized(), math.radians(roll_deg))
    cam.rotation_euler = (roll @ quat).to_euler()
    cam.data.lens = 12 / math.tan(math.radians(fov_deg) / 2)
    cam.data.dof.aperture_fstop = fstop
    cam.data.dof.focus_distance = focus_dist or direction.length

def plan_cam(key):
    """Kunci rencana §9.1 A[px,py,pz|tx,ty,tz|fov|roll] -> Blender (x,-z,y)."""
    px, py, pz, tx, ty, tz, fov, roll = key
    return (px, -pz, py), (tx, -tz, ty), fov, roll

def add_light(name, kind, loc, energy, color_hex, rot=None, size=1.0, shadow=True):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy; ld.color = srgb(color_hex)[:3]
    ld.use_shadow = shadow
    if kind == 'AREA': ld.shape = 'RECTANGLE'; ld.size = size; ld.size_y = size * 0.4
    if kind == 'POINT': ld.shadow_soft_size = size
    if kind == 'SUN': ld.angle = math.radians(4)
    ob = bpy.data.objects.new(name, ld); ob.location = loc
    if rot: ob.rotation_euler = rot
    bpy.context.collection.objects.link(ob)
    return ob

def aim_light(ob, target):
    direction = Vector(target) - Vector(ob.location)
    ob.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()

def setup_render(res=(1080, 1920), samples=64, backend='eevee', filmic=True):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.fps = 30
    sc.render.image_settings.file_format = 'PNG'
    sc.render.film_transparent = False
    try: sc.view_settings.view_transform = 'AgX'
    except Exception:
        try: sc.view_settings.view_transform = 'Filmic'
        except Exception: pass
    sc.view_settings.look = 'Medium Contrast' if 'Medium Contrast' in \
        [i.identifier for i in sc.view_settings.bl_rna.properties['look'].enum_items] else 'None'
    if backend == 'cycles':
        sc.render.engine = 'CYCLES'
        sc.cycles.samples = samples; sc.cycles.use_denoising = True
        try: sc.cycles.denoiser = 'OPENIMAGEDENOISE'
        except Exception: pass
        sc.cycles.max_bounces = 4
        sc.cycles.device = 'CPU'
    else:
        try: sc.render.engine = 'BLENDER_EEVEE_NEXT'
        except Exception: sc.render.engine = 'BLENDER_EEVEE'
        ee = sc.eevee
        for attr, val in (('taa_render_samples', samples), ('use_shadow', True),
                          ('shadow_ray_count', 1), ('shadow_step_count', 6),
                          ('use_raytracing', True), ('use_bloom', False),
                          ('use_ssr', False), ('use_ssr_refraction', False),
                          ('use_gtao', False), ('gtao_distance', 0.6),
                          ('use_soft_shadows', True), ('shadow_cube_size', '512'),
                          ('shadow_cascade_size', '512'), ('volumetric_tile_size', '4')):
            try: setattr(ee, attr, val)
            except Exception: pass
    sc.render.use_motion_blur = False
    return sc

def setup_world(color_hex='#141A20', strength=0.55):
    w = bpy.data.worlds.new("dunia"); bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs['Color'].default_value = srgb(color_hex)
    bg.inputs['Strength'].default_value = strength
    return w

def setup_post(bloom_threshold=0.92, vignette=0.22, warm=0.10):
    sc = bpy.context.scene; sc.use_nodes = True
    nt = sc.node_tree; nt.nodes.clear()
    rl = nt.nodes.new('CompositorNodeRLayers')
    glare = nt.nodes.new('CompositorNodeGlare')
    try:
        glare.glare_type = 'FOG_GLOW'; glare.threshold = bloom_threshold
        glare.size = 6; glare.mix = -0.88
    except Exception:
        try:
            glare.inputs['Threshold'].default_value = bloom_threshold
        except Exception: pass
    bal = nt.nodes.new('CompositorNodeColorBalance')
    bal.lift = (1.02, 1.0, 0.96); bal.gamma = (1.02, 1.0, 0.97)
    bal.gain = (1.0 + warm, 1.0, 1.0 - warm)
    # vignette: ellipse mask buram dikali
    ell = nt.nodes.new('CompositorNodeEllipseMask')
    ell.width = 0.86; ell.height = 0.72; ell.x = 0.5; ell.y = 0.52
    blur = nt.nodes.new('CompositorNodeBlur'); blur.size_x = 42; blur.size_y = 42
    inv = nt.nodes.new('CompositorNodeInvert')
    mul = nt.nodes.new('CompositorNodeMath'); mul.operation = 'MULTIPLY_ADD'
    mul.inputs[1].default_value = -vignette; mul.inputs[2].default_value = 1.0
    mix = nt.nodes.new('CompositorNodeMixRGB'); mix.blend_type = 'MULTIPLY'
    mix.inputs['Fac'].default_value = 1
    out = nt.nodes.new('CompositorNodeComposite')
    nt.links.new(rl.outputs['Image'], glare.inputs['Image'])
    nt.links.new(glare.outputs['Image'], bal.inputs['Image'])
    nt.links.new(ell.outputs['Mask'], blur.inputs['Image'])
    nt.links.new(blur.outputs['Image'], inv.inputs['Color'])
    nt.links.new(inv.outputs['Color'], mul.inputs[0])
    nt.links.new(bal.outputs['Image'], mix.inputs[1])
    nt.links.new(mul.outputs['Value'], mix.inputs[2])
    nt.links.new(mix.outputs['Image'], out.inputs['Image'])

def render_to(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)

# ---------------------------------------------------------------- interpolasi
def clamp01(t): return max(0.0, min(1.0, t))
def smoothstep(t): t = clamp01(t); return t * t * (3 - 2 * t)
def track(F, points):
    """points [(frame, value)] value float atau tuple; interpolasi smoothstep."""
    if F <= points[0][0]: return points[0][1]
    if F >= points[-1][0]: return points[-1][1]
    for (f0, v0), (f1, v1) in zip(points, points[1:]):
        if f0 <= F <= f1:
            t = smoothstep((F - f0) / max(1, f1 - f0))
            if isinstance(v0, (tuple, list)):
                return tuple(a + (b - a) * t for a, b in zip(v0, v1))
            return v0 + (v1 - v0) * t

# ---------------------------------------------------------------- properti
def make_cup(name, parent, scale=1.0):
    grp = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(grp); grp.parent = parent
    glass = mat_glass('gelas_kaca', alpha=0.10, tint='#F2FAFC')
    prof = profile_smooth([(0.001, -0.055), (0.034, -0.055), (0.038, -0.02),
                           (0.042, 0.03), (0.044, 0.058)], 16)
    body = lathe(name + '_badan', prof, glass, grp, sides=36)
    no_shadow(body)
    water = prim('cyl', name + '_air', (0, 0, 0.028), (0.039, 0.039, 0.030),
                 mat_glass('air_gelas', alpha=0.32, tint='#C4E4F2'), grp, vertices=32)
    no_shadow(water)
    prim('torus', name + '_bibir', (0, 0, 0.058), (1, 1, 0.5),
         mat_color('bibir_gelas', '#EAF6FA', rough=0.15), grp,
         major_radius=0.0435, minor_radius=0.0035, major_segments=36, minor_segments=8)
    prim('cyl', name + '_dasar', (0, 0, -0.052), (0.036, 0.036, 0.006),
         mat_color('dasar_gelas', '#DCEEF4', rough=0.2), grp, vertices=32)
    grp.scale = (scale,)*3
    return {'grp': grp, 'water': water}

def make_teapot(parent, loc):
    grp = bpy.data.objects.new('teko_enamel', None)
    bpy.context.collection.objects.link(grp); grp.parent = parent; grp.location = loc
    enamel = mat_color('enamel_putih', '#E8E4DA', rough=0.32)
    prof = profile_smooth([(0.001, 0), (0.075, 0.005), (0.098, 0.05), (0.09, 0.11),
                           (0.055, 0.145), (0.058, 0.16)], 20)
    lathe('badan_teko', prof, enamel, grp, sides=36)
    prim('sphere', 'tutup_teko', (0, 0, 0.165), (0.045, 0.045, 0.028),
         mat_color('enamel_biru', '#2E5F8A', rough=0.35), grp, segments=24, ring_count=14)
    spout = Tube('corong_teko', enamel, grp, outline=None)
    spout.set([(0.08, 0, 0.07), (0.14, 0, 0.11), (0.17, 0, 0.16)], [0.026, 0.020, 0.014])
    handle = Tube('gagang_teko', mat_color('gagang_teko', '#3A3A40', rough=0.5), grp, outline=None)
    handle.set([(-0.085, 0, 0.12), (-0.15, 0, 0.10), (-0.145, 0, 0.04), (-0.09, 0, 0.03)],
               [0.011]*4)
    # retak enamel: garis gelap tipis
    crack = Tube('retak_teko', mat_color('retak', '#6A6258', rough=0.7), grp, outline=None)
    crack.set([(0.03, 0.092, 0.13), (0.045, 0.096, 0.09), (0.03, 0.098, 0.05)],
              [0.0022]*3)
    return grp

def make_petromak(parent, loc):
    grp = bpy.data.objects.new('petromak', None)
    bpy.context.collection.objects.link(grp); grp.parent = parent; grp.location = loc
    metal = mat_color('petromak_logam', '#7A4A2E', rough=0.42, metallic=0.55)
    prim('cyl', 'tangki_petromak', (0, 0, 0.045), (0.075, 0.075, 0.045), metal, grp, vertices=28)
    prim('cyl', 'leher_petromak', (0, 0, 0.105), (0.030, 0.030, 0.025), metal, grp, vertices=20)
    chimney = lathe('kaca_petromak', profile_smooth(
        [(0.052, 0.12), (0.062, 0.17), (0.048, 0.24), (0.040, 0.28)], 14),
        mat_glass('kaca_petromak', alpha=0.13), grp, sides=28)
    no_shadow(chimney)
    flame = prim('sphere', 'nyala_petromak', (0, 0, 0.185), (0.026, 0.026, 0.052),
                 mat_emissive('nyala', '#FFB45A', 9.0), grp, segments=20, ring_count=14)
    no_shadow(flame)
    prim('cone', 'tudung_petromak', (0, 0, 0.315), (0.085, 0.085, 0.045), metal, grp, vertices=28)
    handle = Tube('gagang_petromak', metal, grp, outline=None)
    handle.set([(-0.07, 0, 0.08), (-0.10, 0, 0.22), (0, 0, 0.38), (0.10, 0, 0.22), (0.07, 0, 0.08)],
               [0.007]*5)
    return {'grp': grp, 'flame': flame}

def make_book(parent, loc, rot=(0, 0, 0), scale=1.0):
    grp = bpy.data.objects.new('buku_register', None)
    bpy.context.collection.objects.link(grp); grp.parent = parent
    grp.location = loc; grp.rotation_euler = rot; grp.scale = (scale,)*3
    cover = rounded_box('sampul_register', (0, 0, -0.016), (0.34, 0.46, 0.018),
                        mat_tex('sampul_register_mat', 'sampul_register.png', rough=0.6), grp)
    pages = rounded_box('halaman_register', (0, 0, 0.004), (0.325, 0.445, 0.026),
                        mat_tex('register_mat', 'register.png', rough=0.9), grp)
    return grp

# ---------------------------------------------------------------- Set B ruang periksa L4
def build_set_b():
    S = {}
    root = bpy.data.objects.new('set_b_pos', None)
    bpy.context.collection.objects.link(root); S['root'] = root
    floor_m = mat_tex('lantai_mat', 'lantai_keramik.png', rough=0.42, repeat=(3, 3), bump=0.18)
    wall_low = mat_tex('dinding_keramik_mat', 'dinding_keramik.png', rough=0.38, repeat=(4, 1), bump=0.15)
    wall_up = mat_tex('plester_mat', 'plester_hijau.png', rough=0.92, repeat=(3, 1.4), bump=0.12)
    wood_m = mat_tex('kayu_mat', 'kayu.png', rough=0.72, repeat=(1.4, 1), bump=0.15)
    wood_g = mat_tex('kayu_hijau_mat', 'kayu_cat_hijau.png', rough=0.75, repeat=(1.2, 1), bump=0.12)
    iron = mat_color('besi_ranjang', '#3E4A4A', rough=0.45, metallic=0.6)
    # lantai, dinding belakang + kiri, plafon
    fl = prim('plane', 'lantai_keramik', (0, -0.2, 0), (2.9, 2.5, 1), floor_m, root)
    prim('cube', 'dinding_belakang_bawah', (0, 2.02, 0.60), (2.9, 0.06, 0.60), wall_low, root)
    prim('cube', 'dinding_belakang_atas', (0, 2.02, 2.10), (2.9, 0.06, 0.90), wall_up, root)
    prim('cube', 'dinding_kiri_bawah', (-2.72, -0.2, 0.60), (0.06, 2.5, 0.60), wall_low, root)
    prim('cube', 'dinding_kiri_atas', (-2.72, -0.2, 2.10), (0.06, 2.5, 0.90), wall_up, root)
    prim('cube', 'plafon', (0, -0.2, 3.02), (2.9, 2.5, 0.05),
         mat_color('plafon_mat', '#CFC8B4', rough=0.95, noise_scale=4), root)
    prim('cube', 'lis_dinding', (0, 1.97, 1.21), (2.9, 0.035, 0.025), wood_g, root)
    # ---- ranjang besi + seprai tenun berlipat + bantal
    bed = bpy.data.objects.new('ranjang_besi', None)
    bpy.context.collection.objects.link(bed); bed.parent = root; S['bed'] = bed
    for x in (-1.52, 0.52):
        for y in (0.30, 1.26):
            prim('cyl', f"tiang_ranjang_{x}_{y}", (x, y, 0.48), (0.026, 0.026, 0.48), iron, bed, vertices=16)
            prim('sphere', f"bola_ranjang_{x}_{y}", (x, y, 0.99), (0.038,)*3, iron, bed,
                 segments=16, ring_count=10)
    for x in (-1.52, 0.52):  # palang kepala/kaki
        for z in (0.92, 0.62):
            prim('cyl', f"palang_ranjang_{x}_{z}", (x, 0.78, z), (0.020, 0.020, 0.48), iron, bed,
                 rot=(math.radians(90), 0, 0), vertices=12)
        for i in range(5):
            prim('cyl', f"jeruji_ranjang_{x}_{i}", (x, 0.42 + i*0.18, 0.77),
                 (0.011, 0.011, 0.16), iron, bed, vertices=10)
    for y in (0.30, 1.26):
        prim('cyl', f"rel_ranjang_{y}", (-0.5, y, 0.46), (0.022, 0.022, 1.02), iron, bed,
             rot=(0, math.radians(90), 0), vertices=12)
    mattress = rounded_box('kasur_ranjang', (-0.5, 0.78, 0.545), (2.0, 0.94, 0.17),
                           mat_tex('kasur_mat', 'seprai.png', rough=0.9, tint='#D8CDB8'), bed, bevel=0.30)
    # seprai: grid berlipat menjuntai di tepi depan
    verts, faces, uvs = [], [], []
    nx, ny = 44, 26
    for j in range(ny + 1):
        v = j / ny   # 0 belakang -> 1 juntai bawah depan
        if v < 0.78:
            y = 1.24 - (v / 0.78) * 0.92; z = 0.645
        else:
            t = (v - 0.78) / 0.22; y = 0.32 - 0.015 * math.sin(t * math.pi); z = 0.645 - t * 0.34
        for i in range(nx + 1):
            u = i / nx; x = -1.52 + u * 2.04
            fold = 0.006 * math.sin(u * 30 + v * 5) + 0.004 * math.sin(u * 15 - v * 8)
            zz = z + (fold if v < 0.78 else fold * 0.4)
            yy = y + (0.02 * math.sin(u * 38) * (v - 0.78) / 0.22 if v >= 0.78 else 0)
            verts.append((x, yy, zz)); uvs.append((u * 2.2, v * 1.4))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            faces.append((a, a + 1, a + nx + 2, a + nx + 1))
    sheet = mesh_obj('seprai_tenun_berlipat', verts, faces,
                     mat_tex('seprai_mat', 'seprai.png', rough=0.92, bump=0.14), bed, uvs)
    sol = sheet.modifiers.new('tebal', 'SOLIDIFY'); sol.thickness = 0.008
    pillow = rounded_box('bantal_ranjang', (-1.30, 0.86, 0.69), (0.52, 0.66, 0.15),
                         mat_color('bantal_mat', '#DCD2BE', rough=0.95, noise_scale=10), bed,
                         rot=(0, math.radians(-6), math.radians(4)), bevel=0.42)
    # nampan + gelas hero di ranjang sisi kanan Darto (diisi ACT-CUP)
    tray = rounded_box('nampan_gelas', (-0.70, 0.50, 0.655), (0.30, 0.24, 0.018),
                       mat_color('nampan_mat', '#8A9BA3', rough=0.35, metallic=0.7), bed)
    # ---- meja samping + teko + gelas + petromak
    tbl = bpy.data.objects.new('meja_samping', None)
    bpy.context.collection.objects.link(tbl); tbl.parent = root; tbl.location = (-1.30, 0.24, 0)
    rounded_box('atas_meja', (0, 0, 0.72), (0.72, 0.52, 0.045), wood_m, tbl)
    for sx, sy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        prim('cube', f"kaki_meja_{sx}_{sy}", (sx*0.31, sy*0.21, 0.35), (0.028, 0.028, 0.35), wood_m, tbl)
    rounded_box('laci_meja', (0, 0.20, 0.60), (0.62, 0.10, 0.16), wood_g, tbl)
    prim('sphere', 'knop_laci', (0, 0.26, 0.60), (0.022,)*3,
         mat_color('knop', '#8A6A34', rough=0.4, metallic=0.6), tbl, segments=14, ring_count=10)
    make_teapot(tbl, (-0.16, -0.08, 0.745))
    cup2 = make_cup('gelas_meja', tbl); cup2['grp'].location = (0.14, 0.10, 0.80)
    petro = make_petromak(tbl, (0.22, -0.13, 0.745)); S['petromak'] = petro
    # ---- lemari obat kaca + botol
    cab = bpy.data.objects.new('lemari_obat_kaca', None)
    bpy.context.collection.objects.link(cab); cab.parent = root; cab.location = (-2.38, 1.80, 0)
    rounded_box('badan_lemari', (0, 0, 1.12), (0.94, 0.34, 2.0), wood_g, cab)
    rounded_box('rongga_lemari', (0, 0.11, 1.28), (0.82, 0.04, 1.55),
                mat_color('dalam_lemari', '#B9C2BC', rough=0.9), cab)
    bottle_cols = ['#7A4A2E', '#2E6B8A', '#3E7A4A', '#8A2E3E', '#C8C2B2', '#2E5F8A']
    for sh in range(4):
        z = 0.72 + sh * 0.38
        prim('cube', f"rak_lemari_{sh}", (0, -0.07, z), (0.40, 0.13, 0.014), wood_m, cab)
        for i in range(6):
            x = -0.33 + i * 0.132
            h = 0.13 + (i * 37 % 5) * 0.016
            bm = mat_color(f'botol_{sh}_{i}', bottle_cols[(sh + i) % 6], rough=0.25)
            prim('cyl', f"botol_obat_{sh}_{i}", (x, -0.07, z + 0.015 + h/2),
                 (0.042, 0.042, h/2), bm, cab, vertices=16)
            prim('cyl', f"tutup_botol_{sh}_{i}", (x, -0.07, z + 0.03 + h),
                 (0.020, 0.020, 0.018), mat_color('tutup_botol', '#E8E4DA', rough=0.5), cab, vertices=12)
            prim('cyl', f"label_botol_{sh}_{i}", (x, -0.07, z + 0.015 + h/2),
                 (0.0435, 0.0435, h*0.26), mat_tex('label_mat', 'label_botol.png', rough=0.85), cab, vertices=16)
    for s in (-1, 1):  # pintu kaca + bingkai
        gp = prim('plane', f"kaca_pintu_lemari_{s}", (s*0.21, -0.205, 1.28), (0.20, 0.78, 1),
                  mat_glass('kaca_lemari', alpha=0.12), cab, rot=(math.radians(90), 0, 0))
        no_shadow(gp)
        prim('cube', f"bingkai_pintu_{s}", (s*0.415, -0.20, 1.28), (0.018, 0.016, 0.80), wood_g, cab)
        prim('sphere', f"knop_lemari_{s}", (s*0.045, -0.23, 1.28), (0.020,)*3,
             mat_color('knop2', '#8A6A34', rough=0.4, metallic=0.6), cab, segments=12, ring_count=8)
    prim('cube', 'bingkai_lemari_atas', (0, -0.20, 2.08), (0.46, 0.016, 0.035), wood_g, cab)
    prim('cube', 'bingkai_lemari_bawah', (0, -0.20, 0.48), (0.46, 0.016, 0.035), wood_g, cab)
    # ---- poster + jam dinding + kalender
    for name, tex, loc, rot, size in [
            ('poster_cuci_tangan', 'poster_cuci.png', (-1.52, 1.955, 1.90), (0, 0, 0), (0.52, 0.73)),
            ('poster_rabies', 'poster_rabies.png', (-2.655, 1.05, 1.82), (0, 0, math.radians(90)), (0.52, 0.73))]:
        prim('cube', name + '_papan', loc, (size[0]/2 + 0.015, 0.012, size[1]/2 + 0.015),
             wood_m, root, rot=rot)
        off = Vector((0, -0.016, 0)) if rot[2] == 0 else Vector((0.016, 0, 0))
        p = prim('plane', name, tuple(Vector(loc) + off), (size[0]/2, size[1]/2, 1),
                 mat_tex(name + '_mat', tex, rough=0.9), root,
                 rot=(math.radians(90), 0, rot[2]))
    clock = bpy.data.objects.new('jam_dinding', None)
    bpy.context.collection.objects.link(clock); clock.parent = root
    clock.location = (-1.02, 1.93, 2.36); S['clock'] = clock
    prim('cyl', 'badan_jam', (0, 0, 0), (0.21, 0.21, 0.035),
         mat_color('jam_hijau', '#2E6B4F', rough=0.5), clock, rot=(math.radians(90), 0, 0), vertices=36)
    prim('plane', 'muka_jam', (0, -0.038, 0), (0.19, 0.19, 1),
         mat_tex('jam_mat', 'jam.png', rough=0.7), clock, rot=(math.radians(90), 0, 0))
    S['clock_hands'] = {}
    for nm, ln, wd in (('jam', 0.10, 0.012), ('menit', 0.155, 0.009), ('detik', 0.165, 0.004)):
        hand = prim('cube', f"jarum_{nm}", (0, -0.045, ln/2), (wd, 0.004, ln/2),
                    mat_color('jarum', '#22262B', rough=0.5), clock)
        # pivot di pusat: geser geometri lewat origin kosong
        piv = bpy.data.objects.new(f"pivot_jarum_{nm}", None)
        bpy.context.collection.objects.link(piv); piv.parent = clock
        hand.parent = piv; S['clock_hands'][nm] = piv
    # ---- jendela hujan dinding kiri + luar (siluet bangunan 3D + lampu jalan)
    win = bpy.data.objects.new('jendela_hujan', None)
    bpy.context.collection.objects.link(win); win.parent = root; win.location = (-2.68, 1.18, 1.72)
    prim('cube', 'bingkai_jendela', (0, 0, 0), (0.035, 0.55, 0.68), wood_g, win)
    for dy in (-0.26, 0.26):
        for dz in (-0.32, 0.32):
            gp = prim('plane', f"kaca_jendela_{dy}_{dz}", (0.01, dy, dz), (0.24, 0.30, 1),
                      mat_tex('kaca_hujan_mat', 'kaca_hujan.png', rough=0.15), win,
                      rot=(math.radians(90), 0, math.radians(90)))
            no_shadow(gp)
    prim('cube', 'palang_jendela_v', (0.02, 0, 0), (0.025, 0.03, 0.66), wood_g, win)
    prim('cube', 'palang_jendela_h', (0.02, 0, 0), (0.025, 0.53, 0.03), wood_g, win)
    prim('cube', 'ambang_jendela', (0.07, 0, -0.72), (0.09, 0.60, 0.03), wood_m, win)
    for i, (y, z, w, h) in enumerate([(-1.3, 0.8, 0.9, 1.7), (-0.2, 0.65, 1.1, 1.35), (0.85, 0.9, 0.8, 1.9)]):
        prim('cube', f"siluet_bangunan_luar_{i}", (-3.85, y, z), (0.3, w/2, h/2),
             mat_color('bangunan_malam', '#16222E', rough=1), root)
        for wy in range(3):
            for wz in range(3):
                if (i + wy + wz) % 3 == 0:
                    prim('plane', f"jendela_menyala_{i}_{wy}_{wz}",
                         (-3.53, y - w/2 + 0.18 + wy * w/3, z - h/2 + 0.3 + wz * h/3),
                         (0.09, 0.12, 1), mat_emissive('jendela_menyala', '#FFC978', 2.2), root,
                         rot=(math.radians(90), 0, math.radians(90)))
    prim('cyl', 'tiang_lampu_jalan', (-3.35, -1.45, 1.1), (0.03, 0.03, 1.1),
         mat_color('tiang_lampu', '#2A3238', rough=0.6, metallic=0.5), root, vertices=12)
    prim('sphere', 'bola_lampu_jalan', (-3.35, -1.45, 2.28), (0.11,)*3,
         mat_emissive('lampu_jalan', '#FFD9A0', 6), root, segments=20, ring_count=14)
    # hujan: garis tipis 3D di luar jendela, bergerak turun
    rain = bpy.data.objects.new('hujan_luar', None)
    bpy.context.collection.objects.link(rain); rain.parent = root; S['rain'] = rain
    import random as _r; _r.seed(7)
    rain_m = mat_emissive('hujan_mat', '#AFCBDE', 0.22)
    for i in range(70):
        prim('cyl', f"rintik_hujan_{i}", (-3.05 - _r.random()*0.5, -1.5 + _r.random()*2.2,
                                          _r.random()*3.0), (0.0016, 0.0016, 0.07), rain_m, rain,
             rot=(math.radians(9), 0, 0), vertices=5)
    # ---- tiang infus FG kiri + kantong
    iv = bpy.data.objects.new('tiang_infus', None)
    bpy.context.collection.objects.link(iv); iv.parent = root; iv.location = (0.62, -0.85, 0)
    prim('cyl', 'tiang_infus_batang', (0, 0, 1.0), (0.016, 0.016, 1.0), iron, iv, vertices=14)
    for a in range(4):
        ang = a * math.pi / 2 + 0.4
        prim('cyl', f"kaki_infus_{a}", (0.16*math.cos(ang), 0.16*math.sin(ang), 0.05),
             (0.011, 0.011, 0.19), iron, iv,
             rot=(math.radians(72)*math.sin(ang), math.radians(-72)*math.cos(ang), 0), vertices=8)
    prim('cyl', 'gantungan_infus', (0, 0, 1.98), (0.010, 0.010, 0.17), iron, iv,
         rot=(0, math.radians(90), 0), vertices=10)
    bag = rounded_box('kantong_infus', (0.15, 0, 1.78), (0.13, 0.035, 0.24),
                      mat_glass('kantong_infus_mat', alpha=0.42, tint='#DCE9E2'), iv, bevel=0.3)
    tube_iv = Tube('selang_infus', mat_glass('selang_infus_mat', alpha=0.5, tint='#E4EEE8'), iv, outline=None)
    tube_iv.set([(0.15, 0, 1.66), (0.19, 0.02, 1.30), (0.13, 0.05, 0.95), (0.22, 0.10, 0.70)],
                [0.0045]*4)
    # ---- tirai hijau FG kanan di rel
    # tirai hijau FG: panel divider di tepi kanan kerucut kamera S21
    import math as _m
    cdir = Vector((0.63, 0.77, 0)).normalized()       # arah kanan layar dunia
    cperp = Vector((-0.77, 0.63, 0)).normalized()     # arah pandang kamera
    ccen = Vector((1.05, 0.10, 0))
    rail = Tube('rel_tirai', iron, root, outline=None)
    rail.set([tuple(ccen - cdir*0.34 + Vector((0, 0, 2.42))),
              tuple(ccen + cdir*0.34 + Vector((0, 0, 2.42)))], [0.016, 0.016])
    verts, faces, uvs = [], [], []
    nu, nv = 30, 16
    for j in range(nv + 1):
        v = j / nv; z = 2.40 - v * 1.92
        for i in range(nu + 1):
            u = i / nu
            p = ccen + cdir * ((u - 0.5) * 0.50) + cperp * (0.07 * _m.sin(u * 26) * (0.5 + 0.5 * v))
            verts.append((p.x, p.y, z)); uvs.append((u * 2, v * 1.6))
    for j in range(nv):
        for i in range(nu):
            a = j * (nu + 1) + i
            faces.append((a, a + 1, a + nu + 2, a + nu + 1))
    curtain = mesh_obj('tirai_hijau_fg', verts, faces,
                       mat_tex('tirai_mat', 'tirai_hijau.png', rough=0.95, bump=0.18), root, uvs)
    sol = curtain.modifiers.new('tebal', 'SOLIDIFY'); sol.thickness = 0.006
    for i in range(9):
        p = ccen + cdir * ((i / 8 - 0.5) * 0.58)
        prim('torus', f"cincin_tirai_{i}", (p.x, p.y, 2.42), (1, 1, 1), iron, root,
             major_radius=0.032, minor_radius=0.006, major_segments=16, minor_segments=6)
    # ---- bangku panjang + ember gayung + kipas meja + rak dinding
    bench = bpy.data.objects.new('bangku_panjang', None)
    bpy.context.collection.objects.link(bench); bench.parent = root; bench.location = (-0.62, 1.74, 0)
    rounded_box('dudukan_bangku', (0, 0, 0.46), (1.5, 0.38, 0.05), wood_m, bench)
    rounded_box('sandaran_bangku', (0, 0.20, 0.82), (1.5, 0.045, 0.42), wood_m, bench)
    for sx in (-0.66, 0.66):
        prim('cube', f"kaki_bangku_{sx}", (sx, 0, 0.22), (0.035, 0.16, 0.22), wood_g, bench)
    bucket = bpy.data.objects.new('ember_gayung', None)
    bpy.context.collection.objects.link(bucket); bucket.parent = root; bucket.location = (-0.30, 1.08, 0)
    lathe('ember', profile_smooth([(0.13, 0.0), (0.155, 0.05), (0.185, 0.30), (0.19, 0.33)], 12),
          mat_color('ember_biru', '#2E6B9E', rough=0.55), bucket, sides=30)
    prim('cyl', 'air_ember', (0, 0, 0.27), (0.168, 0.168, 0.008),
         mat_glass('air_ember_mat', alpha=0.6, tint='#8FB8CC'), bucket, vertices=28)
    lathe('gayung', profile_smooth([(0.055, 0), (0.07, 0.03), (0.075, 0.09)], 8),
          mat_color('gayung_merah', '#C0392B', rough=0.55), bucket, sides=24)
    S['bucket'] = bucket
    bucket.children[-1].location = (0.10, 0.05, 0.30)
    gh = Tube('gagang_gayung', mat_color('gayung_merah', '#C0392B', rough=0.55), bucket, outline=None)
    gh.set([(0.10, 0.05, 0.36), (0.20, 0.10, 0.44), (0.27, 0.13, 0.46)], [0.011]*3)
    fan = bpy.data.objects.new('kipas_meja', None)
    bpy.context.collection.objects.link(fan); fan.parent = root; fan.location = (-0.38, 1.58, 0)
    rounded_box('meja_kipas', (0, 0, 0.40), (0.55, 0.45, 0.80), wood_g, fan)
    prim('cyl', 'kaki_kipas', (0, 0, 0.90), (0.09, 0.09, 0.10),
         mat_color('kipas_mat', '#D8D2C2', rough=0.5), fan, vertices=20)
    prim('cyl', 'leher_kipas', (0, 0, 1.08), (0.035, 0.035, 0.12),
         mat_color('kipas_mat', '#D8D2C2', rough=0.5), fan, vertices=14)
    blades = bpy.data.objects.new('baling_kipas', None)
    bpy.context.collection.objects.link(blades); blades.parent = fan
    blades.location = (0, -0.10, 1.24); S['fan_blades'] = blades
    for i in range(3):
        b = prim('sphere', f"baling_{i}", (0, 0, 0), (0.085, 0.012, 0.16),
                 mat_color('baling_mat', '#B9C4C9', rough=0.4), blades, segments=18, ring_count=12)
        b.location = (0.13*math.cos(i*2.09), 0, 0.13*math.sin(i*2.09))
        b.rotation_euler = (0, -i*2.09, math.radians(28))
    for r in (0.24, 0.17, 0.10):
        prim('torus', f"kerangka_kipas_{r}", (0, -0.16, 1.24), (1, 1, 1),
             mat_color('kerangka_kipas', '#8A9299', rough=0.4, metallic=0.6), fan,
             major_radius=r, minor_radius=0.004, major_segments=36, minor_segments=6)
    # rak dinding + kotak obat + tensimeter di meja kecil kanan ranjang
    prim('cube', 'rak_dinding', (-1.30, 1.88, 1.50), (0.55, 0.11, 0.025), wood_m, root)
    for i, col in enumerate(['#E8E4DA', '#2FA39A', '#C0392B', '#E8C84A']):
        rounded_box(f"kotak_obat_{i}", (-1.67 + i*0.24, 1.88, 1.61), (0.19, 0.16, 0.20),
                    mat_color(f'kotak_{i}', col, rough=0.8), root)
        prim('plane', f"label_kotak_{i}", (-1.67 + i*0.24, 1.795, 1.62), (0.065, 0.055, 1),
             mat_tex('label_mat', 'label_botol.png', rough=0.85), root,
             rot=(math.radians(90), 0, 0))
    tens = bpy.data.objects.new('tensimeter', None)
    bpy.context.collection.objects.link(tens); tens.parent = root; tens.location = (0.18, 0.72, 0)
    rounded_box('meja_tensi', (0, 0, 0.34), (0.44, 0.36, 0.68), wood_m, tens)
    rounded_box('kotak_tensi', (0, 0, 0.72), (0.30, 0.22, 0.07),
                mat_color('tensi_mat', '#2A2E33', rough=0.5), tens)
    prim('cyl', 'dial_tensi', (-0.06, -0.06, 0.80), (0.055, 0.055, 0.025),
         mat_tex('jam_mat', 'jam.png', rough=0.6), tens, rot=(math.radians(65), 0, 0), vertices=24)
    cuff = Tube('manset_tensi', mat_color('manset', '#3E5A7A', rough=0.85), tens, outline=None)
    cuff.set([(0.08, 0.02, 0.76), (0.16, -0.06, 0.74), (0.15, -0.14, 0.70)], [0.035, 0.04, 0.035])
    # ---- neon plafon + lampu nyata
    prim('cube', 'rumah_neon', (-0.1, 0.55, 2.95), (0.75, 0.14, 0.035),
         mat_color('rumah_neon', '#D8D8D2', rough=0.6), root)
    neon_tube = prim('cyl', 'tabung_neon', (-0.1, 0.55, 2.905), (0.026, 0.026, 0.68),
                     mat_emissive('neon_4000k', '#FFF3DC', 5.0), root,
                     rot=(0, math.radians(90), 0), vertices=18)
    no_shadow(neon_tube)
    S['neon'] = add_light('lampu_neon_4000k', 'AREA', (-0.1, 0.55, 2.86), 150, '#FFF0D8', size=1.35)
    aim_light(S['neon'], (-0.1, 0.45, 0))
    S['petro_light'] = add_light('lampu_petromak_2700k', 'POINT', (-1.08, 0.11, 1.02), 55, '#FFB45A', size=0.09)
    S['window_light'] = add_light('lampu_jendela_hujan', 'AREA', (-2.55, 1.18, 1.85), 45, '#9DB8CC', size=1.1)
    aim_light(S['window_light'], (0.2, 0.3, 0.9))
    S['rim'] = add_light('lampu_rim_hangat', 'SPOT', (1.9, 1.75, 2.45), 180, '#FFD9A8', size=0.25)
    S['rim'].data.spot_size = math.radians(55); S['rim'].data.spot_blend = 0.65
    aim_light(S['rim'], (-0.25, 0.25, 1.15))
    S['fill'] = add_light('lampu_isi_lembut', 'POINT', (1.5, -1.7, 1.9), 34, '#FFE4C4', size=0.5, shadow=False)
    # debu melayang di berkas cahaya
    import random as _r; _r.seed(11)
    verts, faces = [], []
    for i in range(110):
        cx, cy, cz = _r.uniform(-1.9, 1.3), _r.uniform(-0.9, 1.6), _r.uniform(0.35, 2.5)
        r = _r.uniform(0.0022, 0.005)
        off = len(verts)
        verts += [(cx, cy, cz + r), (cx + r, cy, cz - r), (cx, cy + r, cz - r), (cx - r, cy, cz - r)]
        faces += [(off, off+1, off+2), (off, off+2, off+3), (off, off+3, off+1), (off+1, off+3, off+2)]
    dust = mesh_obj('debu_melayang', verts, faces, mat_emissive('debu_mat', '#FFE9C9', 0.85), root)
    dust.hide_render = True  # tetrahedron emissive terbaca glitch; dimatikan
    no_shadow(dust)
    S['dust'] = dust
    return S

# ---------------------------------------------------------------- studio G0
def build_studio(dark=False):
    root = bpy.data.objects.new('studio_g0', None)
    bpy.context.collection.objects.link(root)
    # cyclorama melengkung: lantai naik jadi dinding belakang
    verts, faces, uvs = [], [], []
    nu, nv = 24, 30
    for j in range(nv + 1):
        v = j / nv
        if v < 0.55:
            y = -2.6 + (v / 0.55) * 3.4; z = 0
        else:
            t = (v - 0.55) / 0.45
            y = 0.8 + 0.85 * math.sin(t * math.pi / 2); z = 2.6 * (1 - math.cos(t * math.pi / 2)) * 1.35
        for i in range(nu + 1):
            u = i / nu; x = -2.6 + u * 5.2
            verts.append((x, y, z)); uvs.append((u * 3, v * 3))
    for j in range(nv):
        for i in range(nu):
            a = j * (nu + 1) + i
            faces.append((a, a + 1, a + nu + 2, a + nu + 1))
    bg = '#343A44' if dark else '#C9BFA9'
    mesh_obj('cyclorama_studio', verts, faces,
             mat_color('studio_mat_' + ('gelap' if dark else 'terang'), bg, rough=0.96,
                       noise_scale=2.2, var=0.05), root, uvs)
    # papan lantai kayu di bawah karakter
    prim('cube', 'lantai_studio', (0, -0.15, -0.021), (1.35, 1.05, 0.02),
         mat_tex('kayu_mat', 'kayu.png', rough=0.7, repeat=(1.6, 1.2)), root)
    if dark:  # lampu set contoh: petromak hangat + rim bulan
        key = add_light('studio_petromak', 'POINT', (-1.05, -0.85, 1.25), 30, '#FFB45A', size=0.09)
        rim = add_light('studio_rim_bulan', 'SPOT', (1.5, 1.3, 2.2), 220, '#7FA6C9', size=0.3)
        rim.data.spot_size = math.radians(50); rim.data.spot_blend = 0.7
        aim_light(rim, (0, 0, 0.9))
        fill = add_light('studio_isi', 'POINT', (0.9, -1.6, 1.2), 4, '#FFE4C4', size=0.5, shadow=False)
        petro = make_petromak(root, (-1.05, -0.85, 0.72))
        prim('cube', 'meja_studio_petromak', (-1.05, -0.85, 0.35), (0.24, 0.24, 0.35),
             mat_tex('kayu_mat', 'kayu.png', rough=0.75), root)
    else:
        key = add_light('studio_key', 'AREA', (-1.7, -2.1, 2.3), 330, '#FFF1DE', size=1.6)
        aim_light(key, (0, 0, 0.85))
        fill = add_light('studio_fill', 'AREA', (1.8, -1.9, 1.4), 120, '#E4EEFF', size=1.4)
        aim_light(fill, (0, 0, 0.85))
        rim = add_light('studio_rim', 'SPOT', (0.7, 1.6, 2.6), 260, '#FFD9A8', size=0.3)
        rim.data.spot_size = math.radians(55); rim.data.spot_blend = 0.65
        aim_light(rim, (0, 0, 0.95))
    return root

# ---------------------------------------------------------------- ACT-CUP S21/S22 (satu timeline, dua kamera)
CAM_S21 = [(2076, (2.3, 1.3, 1.9, 0, 1.0, 0, 34, 0)),
           (2109, (2.2, 1.25, 1.8, 0, 1.05, 0, 32, 0)),
           (2142, (2.0, 1.2, 1.6, 0, 1.1, 0, 30, 0))]
CAM_S22 = [(2142, (0.33, 1.25, 1.25, 0, 1.18, 0, 24, 0)),
           (2172, (0.30, 1.25, 1.20, 0, 1.18, 0, 24, -2)),
           (2202, (0.28, 1.25, 1.15, 0, 1.17, 0, 22, -3))]

def bench_camera(cam, F, which):
    keys = CAM_S21 if which == 's21' else CAM_S22
    key = track(F, keys)
    pos, tgt, fov, roll = plan_cam(key)
    off = (-0.25, 0.42, 0.10)
    pos = tuple(a + b for a, b in zip(pos, off))
    tgt = tuple(a + b for a, b in zip(tgt, off))
    if which == 's22':
        tgt = (tgt[0] - 0.04, tgt[1] - 0.06, tgt[2] - 0.20)
        pos = tuple(t + (p - t) * 2.95 for p, t in zip(pos, tgt))
    else:
        tgt = (tgt[0] + 0.05, tgt[1], tgt[2] - 0.16)
        pos = tuple(t + (p - t) * 1.42 for p, t in zip(pos, tgt))
    aim_camera(cam, pos, tgt, fov, roll, fstop=3.2 if which == 's22' else 4.0)

class Bench:
    """Keluarga B + Darto/Rani + ACT-CUP. pose(F) deterministik per frame rencana."""
    def __init__(self):
        self.set = build_set_b()
        self.darto = Character('darto')
        self.darto.root.location = (-0.25, 0.42, 0)
        self.darto.root.rotation_euler = (0, 0, math.radians(180))
        self.rani = Character('rani')
        self.rani.root.location = (-0.64, 1.42, 0)
        self.rani.root.rotation_euler = (0, 0, math.radians(167))
        self.cup = make_cup('gelas_hero', self.darto.root, scale=1.38)
        # tumpahan air di seprai (lokal Darto)
        self.spill = prim('cyl', 'tumpahan_air', (-0.32, 0.04, 0.652), (0.001, 0.001, 0.004),
                          mat_glass('tumpahan_mat', alpha=0.35, tint='#B9DCEC'),
                          self.darto.root, vertices=28)
        no_shadow(self.spill)
        self.book = make_book(self.rani.root, (0.02, 0.36, 0.94),
                              rot=(math.radians(-58), 0, math.radians(-6)), scale=0.92)
        self.socket_name = 'cup.wrap_R'
    def cup_local(self, F):
        """Posisi pusat gelas lokal Darto + tilt (rad, rotasi X lokal)."""
        if F < 2094:
            return Vector((0.45, -0.08, 0.715)), 0.0
        if F <= 2180:
            pos = track(F, [(2094, (0.45, -0.08, 0.715)), (2106, (0.44, 0.02, 0.86)),
                            (2124, (0.30, 0.20, 1.02)), (2138, (0.06, 0.34, 1.08)),
                            (2144, (0.0, 0.385, 1.10)), (2170, (0.0, 0.385, 1.10)),
                            (2180, (-0.14, 0.30, 1.04))])
            tilt = track(F, [(2094, 0.0), (2138, -0.08), (2146, -0.30), (2170, -0.27),
                             (2180, -0.12)])
            pos = Vector(pos)
            if 2146 <= F <= 2170:  # tremor halus 5 Hz (per detik, bukan per frame)
                tt = (F - 2146) / 30.0
                pos.x += 0.003 * math.sin(tt * 2 * math.pi * 5)
                pos.z += 0.002 * math.sin(tt * 2 * math.pi * 5 + 1.2)
            return pos, tilt
        # jatuh ke seprai, terguling miring
        t = clamp01((F - 2180) / 11)
        fall = t * t
        pos = Vector((-0.14 - 0.18 * t, 0.30 - 0.26 * t, 1.04 - 0.36 * fall))
        if F > 2191: pos.z = 0.685 + 0.006 * math.sin((F - 2191) * 1.8) * math.exp(-(F - 2191) / 4)
        return pos, -0.15 - 1.25 * smoothstep(t)
    def pose(self, F):
        H = self.darto.H
        cup_pos, cup_tilt = self.cup_local(F)
        self.cup['grp'].location = cup_pos
        self.cup['grp'].rotation_euler = (cup_tilt, 0, math.radians(
            track(F, [(2180, 0), (2192, 78), (2202, 82)]) if F > 2180 else 0))
        # riak air saat kejang
        ripple = 1 + (0.05 * math.sin((F - 2146) / 30.0 * 2 * math.pi * 4) if 2146 <= F <= 2172 else 0)
        self.cup['water'].scale = (0.039 * ripple, 0.039 / ripple, 0.030)
        self.cup['water'].rotation_euler = (0.05 * math.sin((F - 2146) / 30.0 * 2 * math.pi * 4) if 2146 <= F <= 2172 else 0, 0, 0)
        spill_s = 0.001 + 0.13 * smoothstep((F - 2182) / 16)
        self.spill.scale = (spill_s, spill_s * 0.72, 0.004)
        # --- Darto duduk tepi ranjang
        grip_off = Vector((0.082, -0.015, 0.0))
        if F < 2084:
            wrist_r = track(F, [(2076, (0.34, 0.36, 0.70)), (2082, (0.36, 0.30, 0.72)),
                                (2084, (0.40, 0.18, 0.74))])
            gesture_r = 'rileks'
        elif F < 2094:
            wrist_r = track(F, [(2084, (0.40, 0.18, 0.74)), (2092, (0.545, -0.075, 0.725)),
                                (2094, tuple(cup_pos + grip_off))])
            gesture_r = 'terbuka'
        elif F <= 2176:
            wrist_r = tuple(cup_pos + grip_off)
            gesture_r = 'genggam' if F < 2172 else 'terbuka'
        else:
            wrist_r = track(F, [(2176, tuple(Vector((-0.14, 0.30, 1.04)) + grip_off)),
                                (2186, (0.05, 0.34, 1.06)), (2202, (0.20, 0.30, 1.00))])
            gesture_r = 'terbuka' if F < 2188 else 'kepal'
        expr = ('lelah' if F < 2084 else 'gelisah' if F < 2100 else 'serius' if F < 2146
                else 'ngeri' if F < 2186 else 'pasrah')
        if F in (2090, 2091, 2092, 2127, 2128, 2129): expr = 'kedip'
        head_shake = 1.1 * math.sin((F - 2146) / 30.0 * 2 * math.pi * 5) if 2146 <= F <= 2170 else 0
        self.darto.pose(dict(
            hip_z=0.64, seated=1.0,
            lean=track(F, [(2076, 7), (2090, 13), (2124, 10), (2146, 13), (2172, 15), (2202, 6)]),
            torso_yaw=track(F, [(2076, -4), (2092, -14), (2124, -6), (2146, 0), (2202, 7)]),
            torso_roll=track(F, [(2076, 0), (2092, 5), (2146, 0), (2202, -3)]),
            head_yaw=track(F, [(2076, -12), (2092, -18), (2124, -9), (2146, 0), (2172, 6),
                               (2202, 26)]) + head_shake,
            head_pitch=track(F, [(2076, -8), (2092, -14), (2124, -6), (2146, 4), (2172, -4),
                                 (2202, -12)]),
            breath=F / 30 * (0.25 if F < 2146 else 0.55),
            wrist_r=wrist_r, gesture_r=gesture_r,
            finger_r=track(F, [(2076, (0.2, 0.5, -1)), (2088, (0.1, 0.9, -0.25)),
                               (2146, (0.05, 1, -0.05)), (2186, (0.3, 0.4, -0.8))]),
            palm_r=track(F, [(2076, (-0.6, 0.2, -0.7)), (2088, (-1, 0.1, 0)),
                             (2202, (-0.4, -0.6, -0.4))]),
            wrist_l=(-0.40, 0.18, 0.66), gesture_l='datar',
            finger_l=(-0.15, 1, -0.25), palm_l=(0.2, 0.1, -1),
            ankle_r=(0.21*H, 0.94*H, 0.10*H), ankle_l=(-0.23*H, 0.90*H, 0.10*H),
            foot_yaw_r=6, foot_yaw_l=-8, expr=expr))
        # --- Rani berdiri sisi seberang, buku register, tanpa tangan dekat wajah
        step_back = 0.10 * smoothstep((F - 2172) / 12)
        self.rani.root.location = (-0.64 + step_back * 0.3, 1.42 + step_back, 0)
        r_expr = 'peduli' if F < 2146 else 'gelisah' if F < 2186 else 'peduli'
        if F in (2111, 2112, 2113): r_expr = 'kedip'
        wrist_r_rani = track(F, [(2076, (0.21, 0.33, 1.00)), (2146, (0.21, 0.33, 1.00)),
                                 (2158, (0.16, 0.30, 1.14)), (2202, (0.18, 0.31, 1.08))])
        self.rani.pose(dict(
            lean=4, torso_yaw=6, breath=F / 30 * 0.25,
            head_yaw=14, head_pitch=-7,
            wrist_r=wrist_r_rani, gesture_r='datar' if F < 2146 else 'terbuka',
            finger_r=(0.1, 1, 0.15), palm_r=(0, 0.25, -1) if F < 2146 else (-0.4, -0.8, 0.2),
            wrist_l=(-0.17, 0.37, 0.88), gesture_l='datar',
            finger_l=(-0.1, 1, 0.1), palm_l=(0, 0.2, 1),
            ankle_r=(0.20*self.rani.H, 0.04*self.rani.H, 0.10*self.rani.H),
            ankle_l=(-0.22*self.rani.H, -0.06*self.rani.H, 0.10*self.rani.H),
            ponytail_sway=0.02 * math.sin(F / 30 * 2 * math.pi * 0.5),
            expr=r_expr))
        # --- set hidup TANPA flicker glitch: neon stabil, api napas lambat,
        # kipas pelan, hujan lambat, jarum detik nyata 6deg/dtk
        self.set['neon'].data.energy = 150
        flame = self.set['petromak']['flame']
        fs = 1 + 0.035 * math.sin(F / 30.0 * 2 * math.pi * 0.8)
        flame.scale = (0.026 * (2 - fs) * 0.92, 0.026 * 0.92, 0.052 * fs)
        self.set['petro_light'].data.energy = 55 * (1 + 0.025 * math.sin(F / 30.0 * 2 * math.pi * 0.8 + 1))
        self.set['fan_blades'].rotation_euler = (0, F * 0.22, 0)
        self.set['rain'].location = (0, 0, -(((F - 2076) * 0.018) % 0.85))
        hands = self.set['clock_hands']
        hands['detik'].rotation_euler = (0, 0, -math.radians((F - 2076) / 30.0 * 6 % 360))
        hands['menit'].rotation_euler = (0, 0, -math.radians(38 + (F - 2076) / 30.0 * 0.1))
        hands['jam'].rotation_euler = (0, 0, -math.radians(305))
        # socket kontak untuk lint
        wrist_world = self.darto.root.matrix_world @ self.darto.wrist_r_pos
        socket_world = self.darto.root.matrix_world @ (cup_pos + grip_off)
        self.contact_dist = (wrist_world - socket_world).length
        return self

# ---------------------------------------------------------------- lint (§11.2)
def scene_lint(cam=None, label="scene", depth_check=True):
    sc = bpy.context.scene
    problems = []
    meshes = [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render]
    if len(meshes) < 12: problems.append(f"mesh terlihat {len(meshes)} < 12")
    if any('canvas' in o.name.lower() or 'plane2d' in o.name.lower() for o in meshes):
        problems.append("objek canvas/plane2d terlarang")
    lights = [o for o in bpy.data.objects if o.type == 'LIGHT' and o.data.use_shadow
              and o.data.energy > 0]
    if len(lights) < 3: problems.append(f"lampu bershadow {len(lights)} < 3")
    if cam is not None:
        if not cam.data.dof.use_dof: problems.append("DOF kamera mati")
        cam_pos = cam.matrix_world.translation
        bands = {'dekat': 0, 'tengah': 0, 'jauh': 0}
        for o in meshes:
            d = (o.matrix_world.translation - cam_pos).length
            bands['dekat' if d < 3.4 else 'tengah' if d < 5.0 else 'jauh'] += 1  # kamera dilonggarkan fix1
        if depth_check:
            for b, n in bands.items():
                if n < 3: problems.append(f"kedalaman {b} hanya {n} objek")
    else:
        bands = {}
    if sc.render.resolution_x < 720 or sc.render.resolution_y < 1280:
        problems.append(f"resolusi {sc.render.resolution_x}x{sc.render.resolution_y} < 720x1280")
    if sc.world is None or sc.world.node_tree.nodes["Background"].inputs['Strength'].default_value <= 0:
        problems.append("dunia hitam polos")
    # material permukaan: harus punya tekstur gambar / noise prosedural
    plain = []
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        types = {n.type for n in m.node_tree.nodes}
        if not types & {'TEX_IMAGE', 'TEX_NOISE', 'TEX_VORONOI', 'TEX_WAVE'}:
            if m.name not in ('kontur',) and not m.name.startswith(('wajah', 'nyala', 'neon',
                    'lampu', 'debu', 'hujan', 'jendela_menyala', 'ujung')):
                plain.append(m.name)
    result = dict(label=label, mesh=len(meshes), lights_shadow=len(lights), bands=bands,
                  plain_materials=plain, problems=problems, ok=not problems)
    print("SCENE_LINT", result)
    return result
