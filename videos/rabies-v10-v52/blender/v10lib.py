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
    for attr in ('visible_shadow',):
        try: setattr(obj, attr, False)
        except Exception: pass
    try: obj.cycles_visibility.shadow = False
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

def mat_contact_shadow(name='bayangan_kontak', alpha=0.34):
    if name in _mats: return _mats[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.inputs['Base Color'].default_value = srgb('#1A140E')
    bsdf.inputs['Roughness'].default_value = 1.0
    bsdf.inputs['Alpha'].default_value = alpha
    _noise_bump(nt, bsdf, 9.0, 0.05)
    nt.links.new(bsdf.outputs[0], out.inputs['Surface'])
    try: m.surface_render_method = 'BLENDED'
    except Exception:
        try: m.blend_method = 'BLEND'
        except Exception: pass
    _mats[name] = m; return m

def contact_blob(name, loc, scale, parent, alpha=0.34):
    verts = [(0, 0, 0)]; faces = []; uvs = [(0.5, 0.5)]
    n = 40
    for k in range(n):
        a = 2 * math.pi * k / n
        verts.append((math.cos(a), math.sin(a), 0))
        uvs.append((0.5 + 0.5 * math.cos(a), 0.5 + 0.5 * math.sin(a)))
    for k in range(n):
        faces.append((0, 1 + k, 1 + (k + 1) % n))
    m = bpy.data.materials.new(name + '_mat'); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.inputs['Base Color'].default_value = srgb('#241A10')
    bsdf.inputs['Roughness'].default_value = 1.0
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (alpha, alpha, alpha, 1)
    ramp.color_ramp.elements[1].position = 0.5
    ramp.color_ramp.elements[1].color = (0, 0, 0, 1)
    # jarak UV dari pusat: pakai panjang vektor (u-0,5, v-0,5)
    sub = nt.nodes.new('ShaderNodeVectorMath'); sub.operation = 'SUBTRACT'
    sub.inputs[1].default_value = (0.5, 0.5, 0)
    length = nt.nodes.new('ShaderNodeVectorMath'); length.operation = 'LENGTH'
    nt.links.new(tc.outputs['UV'], sub.inputs[0])
    nt.links.new(sub.outputs['Vector'], length.inputs[0])
    nt.links.new(length.outputs['Value'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bsdf.inputs['Alpha'])
    _noise_bump(nt, bsdf, 9.0, 0.03)
    nt.links.new(bsdf.outputs[0], out.inputs['Surface'])
    try: m.surface_render_method = 'BLENDED'
    except Exception:
        try: m.blend_method = 'BLEND'
        except Exception: pass
    try: m.shadow_method = 'NONE'
    except Exception: pass
    ob = mesh_obj(name, verts, faces, m, parent, uvs)
    ob.location = loc; ob.scale = (scale[0], scale[1], 1)
    no_shadow(ob); return ob

def outline_mat():
    if 'kontur' in _mats: return _mats['kontur']
    m = bpy.data.materials.new('kontur'); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    e = nt.nodes.new('ShaderNodeEmission')
    e.inputs['Color'].default_value = INK; e.inputs['Strength'].default_value = 1.0
    nt.links.new(e.outputs[0], out.inputs['Surface'])
    m.use_backface_culling = True
    try: m.shadow_method = 'NONE'
    except Exception: pass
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
 'rileks':   ((0.55, 0.70, 0.85), 0.10, 'rest', 1.0),
 'terbuka':  ((0.02, 0.02, 0.05), 0.34, 'out', 1.0),
 'menunjuk': ((0.0, 2.6, 2.7), 0.05, 'across', 1.30),
 'genggam':  ((1.55, 1.65, 1.75), 0.14, 'wrap', 1.0),
 'kepal':    ((2.75, 2.85, 2.95), 0.02, 'across', 0.92),
 'jepit':    ((1.05, 2.6, 2.7), 0.04, 'pinch', 1.0),
 'datar':    ((0.04, 0.04, 0.06), 0.05, 'side', 1.0),
 'lambai':   ((0.22, 0.08, 0.30), 0.48, 'out', 1.06),
 'gosok':    ((1.25, 1.30, 1.35), -0.03, 'pinch', 0.95),
 'jempol':   ((2.75, 2.85, 2.95), 0.02, 'up', 0.92),
}
GESTURE_ORDER = list(GESTURES.keys())

def _capsule_verts(base, direction, length, radius, sides=12, rings=7):
    d = Vector(direction).normalized()
    n0 = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))
    n = (n0 - d * n0.dot(d)).normalized(); b = d.cross(n)
    verts, faces = [], []
    # profil jari: pangkal, buku jari 1 menonjol, ruas, buku 2, ujung membulat
    prof = [(0.0, 0.62), (0.10, 0.98), (0.24, 1.08), (0.38, 0.94), (0.55, 1.0),
            (0.68, 0.90), (0.84, 0.88), (0.94, 0.68), (1.0, 0.28)]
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
    nu, nv = 16, 12
    pw, pl, pt = 0.084*H, 0.078*H, 0.027*H   # setengah lebar/panjang/tebal telapak
    for j in range(nv + 1):
        v = j / nv; y = -0.018*H + v * (pl + 0.018*H)
        # pergelangan sempit -> telapak lebar -> pangkal jari sedikit menyempit
        taper = 0.66 + 0.42 * math.sin(min(1.0, v * 1.25) * math.pi * 0.62)
        for i in range(nu + 1):
            a = 2 * math.pi * i / nu
            # punggung tangan (+Z) lebih rata, telapak (-Z) sedikit cekung
            zz = pt * math.sin(a) * (0.82 if math.sin(a) > 0 else 1.0)
            pv.append((pw * taper * math.cos(a), y, zz))
    for j in range(nv):
        for i in range(nu):
            a = j * (nu + 1) + i
            pf.append((a, a + 1, a + nu + 2, a + nu + 1))
    parts.append((pv, pf, 'palm'))
    # tonjolan pangkal jempol (thenar) menyatu telapak
    tv, tf = _capsule_verts((side * 0.052*H, -0.006*H, -0.014*H),
                            (side * 0.45, 0.89, -0.05), 0.062*H, 0.034*H)
    parts.append((tv, tf, 'palm'))
    # jari terpisah nyata: jarak 0,056H vs diameter 0,040H -> celah terbaca
    finger_x = [side * 0.056*H, 0.0, -side * 0.056*H]
    finger_len = [0.126*H, 0.140*H, 0.112*H]
    finger_base_y = 0.066*H
    for fi in range(3):
        v, f = _capsule_verts((finger_x[fi], finger_base_y, 0), (0, 1, 0),
                              finger_len[fi], 0.020*H)
        parts.append((v, f, f'finger{fi}'))
    thumb_base = (side * 0.074*H, 0.006*H, -0.010*H)
    v, f = _capsule_verts(thumb_base, (side * 0.58, 0.80, -0.10), 0.100*H, 0.025*H)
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
                # curl busur sendi: jari melengkung sebagai busur lingkaran
                # ke arah telapak (-Z), pangkal ikut menekuk (bukan kait kaku)
                L = finger_len[fi] * (ext if fi == 0 else 1.0)
                s = max(0.0, rel.y); curl = curls[fi]
                if curl > 0.02:
                    phi = curl * s / L
                    y_arc = L * math.sin(phi) / curl
                    z_arc = -L * (1 - math.cos(phi)) / curl
                    rel = Vector((rel.x, y_arc + rel.z * math.sin(phi),
                                  z_arc + rel.z * math.cos(phi)))
                v = base + rel
            elif g == 'thumb':
                base = Vector(thumb_base); rel = v - base
                if thumb_mode == 'out':
                    a = -side * 0.42
                    rel = Vector((rel.x * math.cos(a) - rel.y * math.sin(a),
                                  rel.x * math.sin(a) + rel.y * math.cos(a), rel.z))
                elif thumb_mode in ('across', 'wrap'):
                    # jempol melintang di depan jari (ke -X*side, sedikit -Z)
                    a = side * (1.25 if thumb_mode == 'across' else 1.0)
                    rel = Vector((rel.x * math.cos(a) - rel.y * math.sin(a),
                                  rel.x * math.sin(a) + rel.y * math.cos(a), rel.z - 0.016*H))
                elif thumb_mode == 'up':
                    # jempol tegak lurus telapak: putar ke sumbu +Y penuh
                    a = side * 0.62
                    rel = Vector((rel.x * math.cos(a) - rel.y * math.sin(a),
                                  rel.x * math.sin(a) + rel.y * math.cos(a), rel.z))
                    rel.y *= 1.18
                elif thumb_mode == 'pinch':
                    # ujung jempol naik bertemu ujung telunjuk yang menekuk
                    a = side * 0.78
                    rel = Vector((rel.x * math.cos(a) - rel.y * math.sin(a),
                                  rel.x * math.sin(a) + rel.y * math.cos(a), rel.z - 0.006*H))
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
 'darto': dict(H=0.471, torso_h=1.05, arm=1.05, leg=1.42, hip_z=0.66,
               torso_mat=lambda: cel_mat('koko_cel', texfile='koko.png', repeat=(1.6, 1.2)),
               sleeve='#D9C9A3', leg_mat=('#F3EDE2', None), darto=True,
               hexes=[('kepala', '#F7F4EE'), ('koko', '#D9C9A3'), ('sarung', '#1E3A5F'),
                      ('peci', '#15151B'), ('sandal', '#2E7D4F')]),
 'rani': dict(H=0.470, torso_h=1.00, arm=1.00, leg=1.38, hip_z=0.645,
              torso_mat=lambda: cel_mat('tunik_cel', texfile='tunik.png', repeat=(3, 2)),
              sleeve='#2FA39A', leg_mat=('#22304F', None), darto=False,
              hexes=[('kepala', '#F7F4EE'), ('tunik', '#2FA39A'), ('celana', '#22304F'),
                     ('rambut', '#241A16'), ('sneaker', '#F2F2EE')]),
 'dito': dict(H=0.448, torso_h=0.80, arm=0.85, leg=1.06, hip_z=0.50,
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

def footprint(name, length, width, thick, mat, parent, toe_lift=0.0):
    """Sol bentuk tapak nyata: tumit sempit membulat, lengkung kaki,
    bantalan jari lebar, ujung jari membulat (bukan slab kotak).
    Lokal: tumit y=-0.22L, ujung jari y=+0.78L, dasar z=0."""
    # (t sepanjang kaki 0=tumit..1=jari, setengah lebar relatif)
    outline = [(0.0, 0.30), (0.06, 0.52), (0.18, 0.58), (0.38, 0.55),
               (0.58, 0.72), (0.76, 0.92), (0.90, 1.0), (0.98, 0.82), (1.0, 0.42)]
    rings = [(0.0, 0.86), (0.35, 1.0), (0.78, 1.0), (1.0, 0.90)]  # (z/thick, skala lebar)
    verts, faces = [], []
    pts = []
    for t, w in outline: pts.append((w, t))
    for t, w in reversed(outline[:-1]): pts.append((-w, t))
    n = len(pts)
    for zf, ws in rings:
        for w, t in pts:
            y = (t - 0.22) * length
            z = zf * thick + toe_lift * max(0.0, t - 0.8) / 0.2
            verts.append((w * width / 2 * ws, y, z))
    for j in range(len(rings) - 1):
        for k in range(n):
            a, b = j*n + k, j*n + (k + 1) % n
            faces.append((a, b, b + n, a + n))
    # tutup atas/bawah kipas ke pusat
    ct = len(verts); verts.append((0, 0.28*length, thick + toe_lift*0.4))
    cb = len(verts); verts.append((0, 0.28*length, 0))
    top = (len(rings) - 1) * n
    for k in range(n):
        faces.append((ct, top + k, top + (k + 1) % n))
        faces.append((cb, (k + 1) % n, k))
    return mesh_obj(name, verts, faces, mat, parent)

class Character:
    def __init__(self, key):
        spec = CHARS[key]; self.key = key; self.spec = spec; H = spec['H']; self.H = H
        root = bpy.data.objects.new(f"root_{key}", None)
        bpy.context.collection.objects.link(root); self.root = root
        skin = cel_mat('kulit_cel', '#F7F4EE')
        limb = cel_mat('anggota_cel', '#F3EDE2')
        # torso lunak beranatomi: pinggul -> pinggang -> dada -> bahu -> trapezius
        th = spec['torso_h'] * H
        torso_prof = {
         # Darto berisi: perut/pinggul lebar, dada bidang, bahu turun landai
         'darto': [(0.02, -0.17), (0.32, -0.14), (0.405, -0.03), (0.395, 0.16),
                   (0.375, 0.38), (0.410, 0.62), (0.425, 0.82), (0.36, 0.94), (0.16, 1.0)],
         # Rani: pinggul, pinggang ramping jelas, dada, bahu lebih sempit
         'rani':  [(0.02, -0.16), (0.31, -0.13), (0.395, -0.02), (0.345, 0.20),
                   (0.315, 0.42), (0.385, 0.66), (0.400, 0.84), (0.33, 0.95), (0.15, 1.0)],
         # Dito anak: lurus berisi, perut kecil, bahu sempit
         'dito':  [(0.02, -0.15), (0.29, -0.12), (0.365, -0.02), (0.345, 0.22),
                   (0.335, 0.45), (0.375, 0.68), (0.390, 0.85), (0.32, 0.95), (0.15, 1.0)],
        }[key]
        prof = profile_smooth([(r*H, z*th if z > 0 else z*H) for r, z in torso_prof], 36)
        self.torso = lathe(f"torso_{key}", prof, spec['torso_mat'](), root,
                           sides=44, scale_xy=(1, 0.72))
        self.torso_hull = add_outline(self.torso, 0.009)
        # pelvis + pantat utuh (sebelumnya TIDAK ADA: torso lathe berakhir
        # melayang, pose duduk terbaca pantat terpotong kasur). Dua belahan
        # pantat + sakrum menyatu torso-paha; duduk: memipih+melebar berbobot.
        pelvis_mat = (cel_mat('sarung_cel', texfile='sarung_plaid.png', repeat=(3, 1.6))
                      if key == 'darto' else cel_mat(f'kaki_{key}', spec['leg_mat'][0]))
        self.pelvis = []
        for nm, off, scl in (
                ('pantat_kiri', (-0.155, -0.140, -0.020), (0.185, 0.155, 0.155)),
                ('pantat_kanan', (0.155, -0.140, -0.020), (0.185, 0.155, 0.155)),
                ('sakrum', (0.0, -0.120, 0.045), (0.300, 0.175, 0.200)),
                ('selangkangan', (0.0, 0.020, -0.055), (0.270, 0.200, 0.135))):
            ob = prim('sphere', f"{nm}_{key}", (0, 0, hip0 := spec['hip_z']),
                      (1, 1, 1), pelvis_mat, root, segments=32, ring_count=20)
            hull = add_outline(ob, 0.007)
            self.pelvis.append((ob, hull, off, scl))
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
        skin = cel_mat('anggota_cel', '#F3EDE2')
        if key == 'darto':   # sandal jepit hijau + kaki nyata di dalamnya
            sole = footprint(f"sandal_sol_{side}", 0.50*H, 0.20*H, 0.035*H,
                             cel_mat('sandal', '#2E6B45'), grp)
            add_outline(sole, 0.005)
            insole = footprint(f"sandal_insole_{side}", 0.47*H, 0.185*H, 0.012*H,
                               cel_mat('sandal_insole', '#3E8A5C'), grp)
            insole.location.z = 0.033*H
            # punggung kaki + tumit kulit menyatu pergelangan
            foot = prim('sphere', f"kaki_darto_{side}", (0, 0.06*H, 0.075*H),
                        (0.072*H, 0.19*H, 0.055*H), skin, grp, segments=28, ring_count=18)
            add_outline(foot, 0.005)
            prim('sphere', f"tumit_darto_{side}", (0, -0.075*H, 0.085*H),
                 (0.062*H, 0.075*H, 0.075*H), skin, grp, segments=22, ring_count=14)
            # jari kaki: jempol besar di sisi dalam, mengecil ke luar
            for i, (dx, r, ln) in enumerate([(0.052, 0.030, 0.075), (0.018, 0.024, 0.065),
                                             (-0.014, 0.021, 0.055), (-0.043, 0.018, 0.045)]):
                toe = prim('sphere', f"jari_kaki_{side}_{i}",
                           (side*dx*H, (0.30 + ln*0.3)*H, 0.055*H),
                           (r*H, ln*H, r*0.82*H), skin, grp, segments=16, ring_count=10)
                add_outline(toe, 0.003)
            # tali Y ramping: tiang antar-jempol -> dua cabang ke sisi sol
            for s2 in (-1, 1):
                strap = Tube(f"sandal_tali_{side}_{s2}", cel_mat('sandal_tali', '#256B42'),
                             grp, outline=0.003)
                strap.set([(side*0.035*H, 0.315*H, 0.045*H),
                           (s2*0.045*H, 0.20*H, 0.135*H),
                           (s2*0.092*H, 0.03*H, 0.045*H)],
                          [0.011*H, 0.013*H, 0.011*H])
        else:                # sneaker Rani / sepatu merah Dito, sol tapak putih
            col = '#F2F2EE' if key == 'rani' else '#D7263D'
            accent = '#2FA39A' if key == 'rani' else '#F7F4EE'
            sole = footprint(f"sol_{key}_{side}", 0.54*H, 0.215*H, 0.055*H,
                             cel_mat('sol_putih', '#F7F4EE'), grp, toe_lift=0.018*H)
            add_outline(sole, 0.005)
            mid = footprint(f"midsole_{key}_{side}", 0.525*H, 0.205*H, 0.022*H,
                            cel_mat(f'midsole_{key}', accent), grp, toe_lift=0.016*H)
            mid.location.z = 0.052*H
            # toe box lebar meruncing ke depan + badan sepatu + tumit tegak
            toe = prim('sphere', f"toebox_{key}_{side}", (0, 0.20*H, 0.095*H),
                       (0.092*H, 0.17*H, 0.062*H), cel_mat(f'sepatu_{key}', col), grp,
                       segments=28, ring_count=18)
            add_outline(toe, 0.006)
            body = prim('sphere', f"sepatu_{key}_{side}", (0, -0.01*H, 0.115*H),
                        (0.088*H, 0.16*H, 0.085*H), cel_mat(f'sepatu_{key}', col), grp,
                        segments=28, ring_count=18)
            add_outline(body, 0.006)
            heel = rounded_box(f"tumit_sepatu_{key}_{side}", (0, -0.105*H, 0.115*H),
                               (0.155*H, 0.09*H, 0.17*H), cel_mat(f'sepatu_{key}', col), grp)
            add_outline(heel, 0.005)
            # lidah sepatu + 3 tali palang melintang
            tongue = rounded_box(f"lidah_{key}_{side}", (0, 0.035*H, 0.185*H),
                                 (0.105*H, 0.13*H, 0.035*H), cel_mat(f'lidah_{key}', accent),
                                 grp, rot=(math.radians(-32), 0, 0))
            for i in range(3):
                y = (0.115 - i*0.062)*H; z = (0.165 + i*0.026)*H
                prim('cyl', f"tali_{key}_{side}_{i}", (0, y, z),
                     (0.012*H, 0.012*H, 0.072*H), cel_mat(f'tali_{key}', accent), grp,
                     rot=(math.radians(-18), math.radians(90), 0), vertices=10)
            if key == 'dito':  # kaus kaki putih menyatu pergelangan betis
                sock = Tube(f"kauskaki_{side}", cel_mat('kauskaki', '#F7F4EE'), grp,
                            outline=0.004)
                sock.set([(0, -0.045*H, 0.13*H), (0, -0.05*H, 0.24*H),
                          (0, -0.05*H, 0.33*H)], [0.058*H, 0.056*H, 0.060*H])
                prim('torus', f"kauskaki_lipatan_{side}", (0, -0.05*H, 0.325*H),
                     (1, 1, 0.6), cel_mat('kauskaki', '#F7F4EE'), grp,
                     major_radius=0.056*H, minor_radius=0.012*H,
                     major_segments=20, minor_segments=8)
        return grp

    def _darto_extra(self):
        H = self.H
        # songkok pas kepala: dinding tegak r=0,42H mengikuti lengkung kepala
        # (kepala r=0,5H), tinggi 0,32H, kubah landai, miring khas Darto
        peci = lathe('peci_darto', profile_smooth(
            [(0.001, 0.20*H), (0.36*H, 0.20*H), (0.415*H, 0.24*H), (0.425*H, 0.34*H),
             (0.415*H, 0.44*H), (0.38*H, 0.51*H), (0.29*H, 0.555*H), (0.15*H, 0.575*H),
             (0.001, 0.58*H)], 34),
            cel_mat('peci', '#23232C'), self.head, sides=44, scale_xy=(1, 0.94))
        peci.location = (0.015*H, -0.04*H, 0)
        peci.rotation_euler = (math.radians(5), math.radians(-4), 0)
        add_outline(peci, 0.005)
        band = prim('torus', 'peci_band', (0.015*H, -0.04*H, 0.255*H), (1, 0.94, 0.55),
                    cel_mat('peci_band', '#33333F'), self.head,
                    rot=(math.radians(5), math.radians(-4), 0),
                    major_radius=0.418*H, minor_radius=0.018*H,
                    major_segments=44, minor_segments=8)
        # kerah koko melingkari leher + 4 kancing 3D di dada (parent torso)
        th = self.spec['torso_h'] * H
        collar = prim('torus', 'kerah_koko', (0, 0.01*H, 0.975*th), (1, 0.78, 0.55),
                      cel_mat('kerah', '#C9B586'), self.torso, major_radius=0.135*H,
                      minor_radius=0.034*H, major_segments=28, minor_segments=10)
        for i, (zf, rf) in enumerate([(0.82, 0.425), (0.64, 0.412),
                                      (0.46, 0.388), (0.28, 0.392)]):
            prim('sphere', f"kancing_{i}", (0, 0.72*rf*H, zf*th), (0.027*H,)*3,
                 cel_mat('kancing', '#8A7648'), self.torso, segments=14, ring_count=10)
        # sarung kotak biru: mesh lonceng, diperbarui per pose (drape duduk)
        self.sarung = self._bell('sarung_darto', cel_mat('sarung_cel', texfile='sarung_plaid.png',
                                                         repeat=(3, 1.6)))
    def _bell(self, name, mat):
        sides, rings = 48, 14
        verts, faces, uvs = [], [], []
        for j in range(rings):
            for k in range(sides):
                verts.append((0.4*math.cos(2*math.pi*k/sides), 0.3*math.sin(2*math.pi*k/sides), -j*0.05))
                uvs.append((k/sides, j/(rings-1)))
        for j in range(rings - 1):
            for k in range(sides):
                a, b = j*sides+k, j*sides+(k+1) % sides
                faces.append((a, b, b+sides, a+sides))
        # tutup kelim bawah (kipas ke titik pusat): lonceng terbuka melempar
        # bayangan cincin elips di lantai; tertutup = bayangan kain utuh
        ci = len(verts); verts.append((0, 0, -(rings-1)*0.05)); uvs.append((0.5, 1.0))
        base = (rings-1)*sides
        for k in range(sides):
            faces.append((base+k, ci, base+(k+1) % sides))
        # tutup lubang pinggang juga: solid tertutup penuh
        ti = len(verts); verts.append((0, 0, 0.02)); uvs.append((0.5, 0.0))
        for k in range(sides):
            faces.append((k, (k+1) % sides, ti))
        ob = mesh_obj(name, verts, faces, mat, self.root, uvs)
        hull = add_outline(ob, 0.006)
        # lonceng kain terbuka di bawah: bayangannya cincin elips di lantai
        no_shadow(ob); no_shadow(hull)
        try: mat.shadow_method = 'NONE'
        except Exception: pass
        # ban pinggang/gulungan atas mengikuti pose bell
        band = prim('torus', name + '_ban', (0, 0, 0), (1, 0.74, 0.62), mat, self.root,
                    major_radius=0.40*self.H, minor_radius=0.030*self.H,
                    major_segments=40, minor_segments=10)
        no_shadow(band); no_shadow(add_outline(band, 0.004))
        return {'obj': ob, 'hull': hull, 'sides': sides, 'rings': rings, 'band': band}
    def _set_bell(self, bell, waist_z, length, seated, lean_y=0.0, seat_z=None, seat_front_y=0.20):
        """Drape kain: pinggang pas -> pinggul berisi -> mengikuti paha ->
        kelim sedikit melebar bergelombang, lipatan vertikal makin dalam
        ke bawah; duduk: kain maju menutupi paha dan jatuh di depan lutut."""
        H = self.H; sides, rings = bell['sides'], bell['rings']
        verts = []
        for j in range(rings):
            t = j / (rings - 1)
            # profil radius: pas pinggang, berisi pinggul, ramping paha, kelim lepas
            r = (0.398 + 0.038*math.sin(min(1.0, t*1.6)*math.pi*0.72)
                 - 0.030*t + 0.052*(t**3) + seated*0.085*t) * H
            cy = lean_y + seated * 0.40*H * (t ** 1.25)
            cz = waist_z - t * length * (1 - 0.42 * seated) + seated * 0.05*H * t
            for k in range(sides):
                a = 2 * math.pi * k / sides
                # lipatan vertikal drape (dalam di bawah, halus di pinggang)
                fold = 1 + (0.012 + 0.055*t) * math.sin(a*11 + 0.8*math.sin(a*3) + t*1.5)
                fold += 0.02*t*math.sin(a*5 - t*2)
                # kelim bergelombang mengikuti lipatan
                hem = (t**6) * 0.022*H * math.sin(a*11 + 1.2)
                vx = r * fold * math.cos(a)
                vy = cy + r * 0.74 * fold * math.sin(a)
                vz = (cz + hem - seated * t * 0.24*H * max(0.0, math.sin(a))
                      - seated * t * length * 0.10 * max(0.0, -math.sin(a)))
                # duduk: kain belakang/samping BERHENTI di permukaan kasur
                # (tidak menembus kasur); hanya drape depan melewati tepi
                # ranjang (vy > seat_front_y) yang boleh jatuh ke bawah.
                if seated > 0 and seat_z is not None and vy <= seat_front_y:
                    vz = max(vz, seat_z + 0.004)
                verts.append((vx, vy, vz))
        hem = verts[-sides:]
        verts.append((sum(v[0] for v in hem)/sides, sum(v[1] for v in hem)/sides,
                      sum(v[2] for v in hem)/sides + 0.03*H))
        top = verts[:sides]
        verts.append((sum(v[0] for v in top)/sides, sum(v[1] for v in top)/sides,
                      sum(v[2] for v in top)/sides + 0.02*H))
        for i, v in enumerate(verts): bell['obj'].data.vertices[i].co = v
        bell['obj'].data.update()
        update_hull(bell['obj'], bell['hull'])
        bell['band'].location = (0, lean_y, waist_z + 0.012*H)
        bell['band'].scale = (1.0, 0.74, 0.62)

    def _rani_extra(self):
        H = self.H
        hair = cel_mat('rambut_rani', '#241A16')
        # rambut bervolume: cap mengikuti kepala + poni melengkung + sisi ke rahang
        cap = prim('sphere', 'rambut_rani', (0, -0.085*H, 0.175*H), (0.515*H, 0.50*H, 0.505*H),
                   hair, self.head, segments=44, ring_count=28)
        add_outline(cap, 0.008)
        fringe = prim('sphere', 'poni_rani', (0, 0.30*H, 0.335*H), (0.42*H, 0.24*H, 0.20*H),
                      hair, self.head, segments=36, ring_count=22)
        add_outline(fringe, 0.007)
        for s in (-1, 1):  # rambut samping turun di depan telinga sampai rahang
            lock = prim('sphere', f"rambut_samping_rani_{s}", (s*0.44*H, 0.10*H, -0.02*H),
                        (0.105*H, 0.16*H, 0.30*H), hair, self.head,
                        segments=26, ring_count=18)
            add_outline(lock, 0.006)
        # ikat rambut teal di pangkal kuncir (mengikuti kepala)
        prim('sphere', 'ikat_rambut_rani', (0, -0.44*H, 0.40*H), (0.095*H,)*3,
             cel_mat('ikat_rambut', '#2FA39A'), self.head, segments=20, ring_count=14)
        self.ponytail = Tube('kuncir_rani', hair, self.root, outline=0.007)
        # kacamata bulat menempel wajah: cincin di permukaan, gagang ke telinga
        gm = mat_color('kacamata', '#2A2A33', rough=0.35, metallic=0.4)
        for s in (-1, 1):
            prim('torus', f"kacamata_{s}", (s*0.185*H, 0.472*H, 0.045*H), (1, 1, 1), gm,
                 self.head, rot=(math.radians(90), 0, 0), major_radius=0.145*H, minor_radius=0.013*H,
                 major_segments=36, minor_segments=8)
            temple = Tube(f"gagang_kacamata_{s}", gm, self.head, outline=None)
            temple.set([(s*0.325*H, 0.455*H, 0.085*H), (s*0.46*H, 0.26*H, 0.10*H),
                        (s*0.485*H, 0.02*H, 0.06*H), (s*0.47*H, -0.10*H, -0.02*H)],
                       [0.011*H]*4)
            prim('sphere', f"bantalan_hidung_{s}", (s*0.055*H, 0.478*H, 0.01*H),
                 (0.018*H, 0.012*H, 0.026*H), gm, self.head, segments=12, ring_count=8)
        prim('cyl', 'jembatan_kacamata', (0, 0.488*H, 0.095*H), (0.011*H, 0.011*H, 0.055*H),
             gm, self.head, rot=(0, math.radians(90), 0), vertices=10)
        # lencana palang hijau di dada kiri, mengikuti lengkung dada
        th = self.spec['torso_h'] * H
        badge = prim('cyl', 'lencana_rani', (-0.20*H, 0.262*H, 0.72*th),
                     (0.075*H, 0.075*H, 0.016*H), cel_mat('lencana', '#F7F4EE'), self.torso,
                     rot=(math.radians(96), 0, math.radians(-14)), vertices=24)
        prim('cube', 'palang_v', (-0.20*H, 0.282*H, 0.72*th), (0.020*H, 0.010*H, 0.052*H),
             cel_mat('palang', '#1E9E57'), self.torso, rot=(0, 0, math.radians(-14)))
        prim('cube', 'palang_h', (-0.20*H, 0.282*H, 0.72*th), (0.052*H, 0.010*H, 0.020*H),
             cel_mat('palang', '#1E9E57'), self.torso, rot=(0, 0, math.radians(-14)))
        # rok tunik lonceng pendek
        self.skirt = self._bell('rok_tunik_rani', cel_mat('tunik_cel', texfile='tunik.png',
                                                          repeat=(3, 1)))
    def _dito_extra(self):
        H = self.H
        hair = cel_mat('rambut_dito', '#241A16')
        # cap rambut bervolume + poni pendek, jambul 3 helaian menyatu cap
        cap = prim('sphere', 'rambut_dito', (0, -0.10*H, 0.19*H), (0.51*H, 0.495*H, 0.50*H),
                   hair, self.head, segments=44, ring_count=28)
        add_outline(cap, 0.008)
        fringe = prim('sphere', 'poni_dito', (0, 0.27*H, 0.32*H), (0.40*H, 0.20*H, 0.18*H),
                      hair, self.head, segments=36, ring_count=22)
        add_outline(fringe, 0.007)
        for s in (-1, 1):
            prim('sphere', f"rambut_samping_dito_{s}", (s*0.45*H, 0.06*H, 0.02*H),
                 (0.09*H, 0.15*H, 0.24*H), hair, self.head, segments=24, ring_count=16)
        for i, (x, tilt, ln) in enumerate([(-0.17, -30, 0.20), (0.0, -4, 0.26),
                                           (0.17, 26, 0.20)]):
            # helaian jambul: kerucut pipih membulat, pangkal tenggelam di cap
            spike = prim('cone', f"jambul_{i}", (x*H, 0.10*H, 0.56*H),
                         (0.105*H, 0.062*H, ln*H), hair, self.head,
                         rot=(math.radians(-20), math.radians(tilt), 0), vertices=18)
            add_outline(spike, 0.006)
            prim('sphere', f"jambul_pangkal_{i}", (x*0.92*H, 0.10*H, 0.47*H),
                 (0.11*H, 0.09*H, 0.10*H), hair, self.head, segments=18, ring_count=12)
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
        star.location = (0.10*H, 0.262*H, 0.62*th)
        star.rotation_euler = (0, 0, math.radians(8))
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
        neck_base = lean_pt(0, 0, th * 0.94)
        # kepala terangkat: dagu di atas puncak torso, leher pendek terlihat
        head_c = lean_pt(0, 0.01*H, th + 0.50*H)
        self.head.location = head_c
        self.head.rotation_euler = (math.radians(p.get('head_pitch', 0)),
                                    math.radians(p.get('head_roll', 0)),
                                    math.radians(p.get('head_yaw', 0)))
        sync_outline(self.head, self.head_hull)
        self.neck.set([tuple(neck_base), tuple(lean_pt(0, 0, th + 0.08*H)),
                       tuple(head_c - Vector((0, 0, 0.34*H)))],
                      [0.115*H, 0.088*H, 0.082*H])
        self.head_c = head_c; self.hip_z = hip_z
        seated_f = p.get('seated', 0)
        for ob, hull, off, scl in self.pelvis:
            # duduk: pantat memipih (z x0,80), melebar (x x1,14), maju sedikit;
            # dasar pantat duduk = hip_z - 0,155H (kontak permukaan duduk)
            ob.location = lean_pt(off[0] * H * (1 + 0.10 * seated_f),
                                  (off[1] + 0.035 * seated_f) * H,
                                  (off[2] + 0.020 * seated_f) * H)
            ob.rotation_euler = (-lean * (1 - 0.55 * seated_f),
                                 math.radians(p.get('torso_roll', 0)),
                                 math.radians(p.get('torso_yaw', 0)))
            ob.scale = (scl[0] * H * (1 + 0.14 * seated_f),
                        scl[1] * H * (1 + 0.10 * seated_f),
                        scl[2] * H * (1 - 0.20 * seated_f))
            sync_outline(ob, hull)
        # lengan IK: satu tabung kontinu 6 titik beranatomi
        # pangkal di dalam torso -> deltoid -> otot lengan atas -> siku
        # menyempit jelas -> otot lengan bawah -> pergelangan
        armL = spec['arm'] * H
        sleeve_split = {'darto': 0.42, 'rani': 0.60, 'dito': 0.38}[self.key]
        for side, tube, hand in ((1, self.arm_r, self.hand_r), (-1, self.arm_l, self.hand_l)):
            nm = 'r' if side > 0 else 'l'
            S = lean_pt(side * 0.33*H, 0, th * 0.88)
            T = Vector(p.get(f'wrist_{nm}', (side * 0.54*H, 0.06*H, hip_z - 0.02)))
            pole = Vector((side * 0.7, -0.45, -1.25))
            T, E = ik_elbow(S, T, armL * 0.52, armL * 0.48, pole)
            delt = lean_pt(side * 0.405*H, 0, th * 0.905)
            upper = S.lerp(E, 0.52); fore = E.lerp(T, 0.42)
            tube.set([tuple(lean_pt(side * 0.20*H, 0, th * 0.86)), tuple(delt),
                      tuple(upper), tuple(E), tuple(fore), tuple(T)],
                     [0.095*H, 0.108*H, 0.084*H, 0.058*H, 0.069*H, 0.043*H],
                     split_v=sleeve_split)
            fdir = p.get(f'finger_{nm}', (side * 0.15, 0.25, -1))
            pnorm = p.get(f'palm_{nm}', (-side * 0.85, 0.3, 0.1))
            orient_hand(hand, T, fdir, pnorm)
            set_gesture(hand, p.get(f'gesture_{nm}', 'rileks'))
            setattr(self, f'wrist_{nm}_pos', T)
        # kaki IK: satu tabung kontinu 6 titik beranatomi
        # pangkal pinggul -> paha berisi -> atas lutut -> lutut menyempit
        # jelas -> otot betis -> pergelangan kaki
        legL = spec['leg'] * H
        for side, tube, foot in ((1, self.leg_r, self.foot_r), (-1, self.leg_l, self.foot_l)):
            nm = 'r' if side > 0 else 'l'
            S = Vector((side * 0.175*H, 0, hip_z - 0.02*H))
            T = Vector(p.get(f'ankle_{nm}', (side * 0.21*H, 0.02*H, 0.10*H)))
            pole = Vector((side * 0.38, 1.0, 0.05))
            T, K = ik_elbow(S, T, legL * 0.53, legL * 0.47, pole)
            thigh = S.lerp(K, 0.45); above_knee = S.lerp(K, 0.86)
            calf = K.lerp(T, 0.34)
            tube.set([tuple(Vector((side * 0.15*H, 0, hip_z + 0.10*H))), tuple(thigh),
                      tuple(above_knee), tuple(K), tuple(calf), tuple(T)],
                     [0.108*H, 0.106*H, 0.080*H, 0.071*H, 0.083*H, 0.046*H],
                     split_v=0.44 if self.key == 'dito' else None)
            foot.location = (T.x, T.y - 0.02*H, max(0.0, T.z - 0.10*H))
            foot.rotation_euler = (math.radians(p.get(f'foot_pitch_{nm}', 0)), 0,
                                   math.radians(p.get(f'foot_yaw_{nm}', side * 4)))
            setattr(self, f'knee_{nm}_pos', K); setattr(self, f'ankle_{nm}_pos', T)
        seated = p.get('seated', 0)
        if self.key == 'darto':
            self._set_bell(self.sarung, hip_z + 0.14*H, 0.80*H, seated,
                           lean_y=math.sin(lean) * 0.1*H,
                           seat_z=p.get('seat_z'), seat_front_y=p.get('seat_front_y', 0.20))
        elif self.key == 'rani':
            self._set_bell(self.skirt, hip_z + 0.18*H, 0.50*H, seated,
                           seat_z=p.get('seat_z'), seat_front_y=p.get('seat_front_y', 0.20))
            sway = p.get('ponytail_sway', 0)
            # kuncir tabung melengkung meruncing, berayun dari pangkal ikat rambut
            top = head_c + Vector((0, -0.44*H, 0.40*H))
            self.ponytail.set([tuple(top),
                               tuple(top + Vector((sway*0.25, -0.26*H, -0.30*H))),
                               tuple(top + Vector((sway*0.65, -0.30*H, -0.68*H))),
                               tuple(top + Vector((sway, -0.24*H, -1.02*H)))],
                              [0.082*H, 0.088*H, 0.068*H, 0.034*H])
        elif self.key == 'dito':
            K, T = self.knee_l_pos, self.ankle_l_pos   # luka betis KIRI di atas kaus kaki
            a = K.lerp(T, 0.40); b = K.lerp(T, 0.66)
            off = Vector((-0.038*H, 0.068*H, 0))
            self.wound.set([tuple(a + off), tuple(a.lerp(b, 0.5) + off + Vector((0.006*H, 0.004*H, 0))),
                            tuple(b + off)], [0.011*H, 0.010*H, 0.008*H])
            off2 = Vector((0.014*H, 0.076*H, 0))
            self.wound2.set([tuple(a + off2), tuple(b + off2)], [0.010*H, 0.007*H])
        if 'expr' in p: self.set_expr(p['expr'])
        return self

def standing_pose(char, phase=0.0, walk=0.0):
    """walk 0=diam, 1=langkah penuh (fase 0..1 siklus)."""
    H = char.H; spec = char.spec
    sw = math.sin(phase * 2 * math.pi) * walk
    bob = abs(math.cos(phase * 2 * math.pi)) * 0.03 * walk
    return dict(hip_z=spec['hip_z'] + bob, lean=3 + 4 * walk, breath=phase * 2,
        wrist_r=(0.55*H, (0.06 - 0.30 * sw)*H, spec['hip_z'] - 0.02),
        wrist_l=(-0.55*H, (0.06 + 0.30 * sw)*H, spec['hip_z'] - 0.02),
        ankle_r=(0.21*H, (0.02 + 0.42 * sw)*H, (0.10 + 0.16 * max(0, math.cos(phase*2*math.pi)) * walk)*H),
        ankle_l=(-0.21*H, (0.02 - 0.42 * sw)*H, (0.10 + 0.16 * max(0, -math.cos(phase*2*math.pi)) * walk)*H),
        gesture_r='rileks', gesture_l='rileks', expr='netral')

def seated_pose(char, seat_z, seat_front_y=0.20, lean=6):
    """Duduk berbobot: dasar pantat memipih tepat di permukaan duduk
    (hip_z = seat_z + 0,155H - lesakan 0,01), paha ke depan melewati tepi,
    betis turun, alas kaki menapak lantai (z sol = 0)."""
    H = char.H; legL = char.spec['leg'] * H
    hip_z = seat_z + 0.155 * H - 0.01
    ankle_y = min(0.88 * H, 0.66 * legL)
    return dict(hip_z=hip_z, seated=1.0, seat_z=seat_z, seat_front_y=seat_front_y,
        lean=lean, breath=0.3,
        wrist_r=(0.30*H, 0.34*H, hip_z + 0.03), wrist_l=(-0.42*H, 0.02*H, seat_z + 0.05),
        finger_r=(0.05, 1, -0.25), palm_r=(0.1, 0.1, -1),
        finger_l=(0.05, 1, -0.1), palm_l=(0.1, 0.1, -1),
        gesture_r='datar', gesture_l='datar',
        ankle_r=(0.27*H, ankle_y, 0.10*H), ankle_l=(-0.29*H, ankle_y * 0.95, 0.10*H),
        foot_yaw_r=6, foot_yaw_l=-8, expr='netral')

def lying_pose(char, mat_z=0.06):
    """Berbaring telentang di matras: pantat/punggung menekan permukaan,
    kaki lurus ke depan tumit menapak, lengan di sisi badan."""
    H = char.H; legL = char.spec['leg'] * H
    return dict(hip_z=mat_z + 0.155 * H, seated=0.35, seat_z=mat_z,
        seat_front_y=10.0, lean=-74, head_pitch=58, breath=0.3,
        wrist_r=(0.52*H, 0.10*H, mat_z + 0.07), wrist_l=(-0.52*H, 0.10*H, mat_z + 0.07),
        finger_r=(0.1, 1, -0.2), palm_r=(0, 0.2, -1),
        finger_l=(-0.1, 1, -0.2), palm_l=(0, 0.2, -1),
        gesture_r='datar', gesture_l='datar',
        ankle_r=(0.20*H, 0.92 * legL, 0.10*H), ankle_l=(-0.22*H, 0.90 * legL, 0.10*H),
        foot_pitch_r=-38, foot_pitch_l=-38, expr='netral')

# ---------------------------------------------------------------- anjing + Si Peluru
class Dog:
    def __init__(self):
        root = bpy.data.objects.new("root_anjing", None)
        bpy.context.collection.objects.link(root); self.root = root
        fur = cel_mat('anjing_bulu', '#C99A5B'); cream = cel_mat('anjing_krem', '#EFE3CC')
        dark = cel_mat('anjing_gelap', '#4A3626')
        # badan kacang: dada dalam di depan, perut terangkat, pinggul belakang
        self.body = prim('sphere', 'badan_anjing', (0, -0.01, 0.45), (0.195, 0.335, 0.205),
                         fur, root, segments=40, ring_count=26)
        self.body_hull = add_outline(self.body, 0.008)
        self.chest = prim('sphere', 'dada_anjing', (0, 0.20, 0.42), (0.145, 0.16, 0.175), cream,
                     root, segments=32, ring_count=20)
        self.chest_hull = add_outline(self.chest, 0.006)
        # leher menyatu badan-kepala
        self.neck = Tube('leher_anjing', fur, root, outline=0.007)
        self.neck.set([(0, 0.24, 0.47), (0, 0.34, 0.56), (0, 0.40, 0.62)],
                      [0.145, 0.135, 0.125])
        self.head_grp = bpy.data.objects.new("kepala_anjing_grp", None)
        bpy.context.collection.objects.link(self.head_grp); self.head_grp.parent = root
        self.head_grp.location = (0, 0.42, 0.64)
        head = prim('sphere', 'kepala_anjing', (0, 0, 0), (0.175, 0.185, 0.175), fur,
                    self.head_grp, segments=40, ring_count=26)
        add_outline(head, 0.008)
        # moncong meruncing ke depan-bawah + rahang bawah + garis mulut
        muzzle = prim('sphere', 'moncong_anjing', (0, 0.155, -0.055), (0.098, 0.145, 0.082),
                      cream, self.head_grp, segments=32, ring_count=20)
        add_outline(muzzle, 0.006)
        jaw = prim('sphere', 'rahang_anjing', (0, 0.115, -0.125), (0.075, 0.115, 0.045),
                   cream, self.head_grp, segments=26, ring_count=16)
        add_outline(jaw, 0.005)
        prim('sphere', 'hidung_anjing', (0, 0.285, -0.015), (0.046, 0.038, 0.036), dark,
             self.head_grp, segments=20, ring_count=14)
        mouth = Tube('mulut_anjing', dark, self.head_grp, outline=None)
        mouth.set([(-0.055, 0.24, -0.105), (0, 0.27, -0.115), (0.055, 0.24, -0.105)],
                  [0.007, 0.007, 0.007])
        for s in (-1, 1):
            prim('sphere', f"mata_anjing_{s}", (s*0.082, 0.140, 0.052), (0.027,)*3, dark,
                 self.head_grp, segments=16, ring_count=12)
            prim('sphere', f"kilau_mata_anjing_{s}", (s*0.076, 0.160, 0.066), (0.008,)*3,
                 cel_mat('kilau_mata', '#FFFFFF'), self.head_grp, segments=10, ring_count=8)
            # telinga flap terkulai di sisi kepala (bukan segitiga menunjuk)
            ear = prim('sphere', f"telinga_anjing_{s}", (s*0.175, -0.015, -0.055),
                       (0.052, 0.095, 0.155), cel_mat('telinga_anjing', '#A87B42'),
                       self.head_grp, rot=(math.radians(6), math.radians(s*14),
                                           math.radians(-s*10)),
                       segments=28, ring_count=18)
            add_outline(ear, 0.006)
            prim('sphere', f"telinga_dalam_anjing_{s}", (s*0.205, 0.005, -0.06),
                 (0.020, 0.062, 0.105), cel_mat('telinga_dalam', '#D9B98A'),
                 self.head_grp, rot=(math.radians(6), math.radians(s*14),
                                     math.radians(-s*10)),
                 segments=22, ring_count=14)
        # kaki beruas + paw berjari (paw mengikuti pose)
        self.legs = []; self.paws = []
        for sx, sy in ((1, 0.22), (-1, 0.22), (1, -0.24), (-1, -0.24)):
            self.legs.append((sx, sy, Tube(f"kaki_anjing_{sx}_{sy}", fur, root, outline=0.006)))
            paw_grp = bpy.data.objects.new(f"paw_anjing_{sx}_{sy}", None)
            bpy.context.collection.objects.link(paw_grp); paw_grp.parent = root
            paw = prim('sphere', f"telapak_anjing_{sx}_{sy}", (0, 0.035, 0.028),
                       (0.048, 0.075, 0.030), cream, paw_grp, segments=24, ring_count=16)
            add_outline(paw, 0.005)
            for i, dx in enumerate((-0.032, 0.0, 0.032)):
                toe = prim('sphere', f"jari_anjing_{sx}_{sy}_{i}", (dx, 0.105, 0.026),
                           (0.017, 0.030, 0.020), cream, paw_grp, segments=14, ring_count=10)
                add_outline(toe, 0.003)
            self.paws.append(paw_grp)
        self.tail = Tube('ekor_anjing', fur, root, outline=0.006)
        self.pose()
    def pose(self, phase=0.0, walk=0.0, head_pitch=0.0, wag=0.0, crouch=0.0, sit=0.0, lie=0.0):
        self.head_grp.rotation_euler = (math.radians(head_pitch), 0, 0)
        self.head_grp.location = (0, 0.42 - lie * 0.06, 0.64 - crouch * 0.10
                                  - sit * 0.04 - lie * 0.34)
        self.body.location = (0, -0.01 - sit * 0.05, 0.45 - crouch * 0.07
                              - sit * 0.10 - lie * 0.20)
        self.body.rotation_euler = (math.radians(-38 * sit + 4 * lie), 0, 0)
        self.chest.location = (0, 0.20 - sit * 0.03 - lie * 0.04,
                               0.42 - crouch * 0.07 - sit * 0.05 - lie * 0.19)
        self.chest.rotation_euler = (math.radians(-30 * sit), 0, 0)
        sync_outline(self.body, self.body_hull)
        sync_outline(self.chest, self.chest_hull)
        self.neck.set([(0, 0.24 - lie*0.04, 0.47 - crouch*0.07 - sit*0.04 - lie*0.20),
                       (0, 0.34 - lie*0.05, 0.56 - crouch*0.09 - sit*0.04 - lie*0.28),
                       (0, 0.40 - lie*0.06, 0.62 - crouch*0.10 - sit*0.04 - lie*0.34)],
                      [0.145, 0.135, 0.125])
        for i, (sx, sy, tube) in enumerate(self.legs):
            sw = math.sin(phase * 2 * math.pi + (0 if i in (0, 3) else math.pi)) * walk
            lift = max(0.0, math.cos(phase * 2 * math.pi +
                       (0 if i in (0, 3) else math.pi))) * walk * 0.05
            front = sy > 0
            # pangkal di dalam badan -> bahu/paha berisi -> siku/hock ->
            # pergelangan -> paw; kaki belakang paha jauh lebih berisi
            hip = (sx*0.115, sy - sit * (0.02 if front else 0.06),
                   0.42 - crouch*0.07 - sit * (0.02 if front else 0.20) - lie * 0.20)
            upper = (sx*0.145, sy + 0.03*sw + (0.015 if front else -0.045)
                     + sit * (0.0 if front else 0.10) + lie * (0.16 if front else 0.05),
                     0.30 - crouch*0.05 - sit * (0.0 if front else 0.16) - lie * 0.17)
            joint = (sx*0.15, sy + 0.07*sw + (0.045 if front else -0.075)
                     + sit * (0.0 if front else 0.20) + lie * (0.30 if front else 0.14),
                     0.185 + lift*0.5 - sit * (0.0 if front else 0.10) - lie * 0.12)
            ankle = (sx*0.145, sy + 0.15*sw + (0.0 if front else 0.045)
                     + sit * (0.02 if front else 0.26) + lie * (0.42 if front else 0.20),
                     0.055 + lift - lie * 0.01)
            tube.set([hip, upper, joint, ankle],
                     [0.062 if front else 0.082, 0.056 if front else 0.070,
                      0.040, 0.033])
            self.paws[i].location = (ankle[0], ankle[1] - 0.01, lift)
            self.paws[i].rotation_euler = (math.radians(-18*lift*10), 0, 0)
        wagx = math.sin(wag * 2 * math.pi) * 0.10
        ground_tail = max(sit, lie)
        self.tail.set([(0, -0.32 - sit*0.05, 0.52 - crouch*0.07 - sit*0.24 - lie*0.22),
                       (wagx*0.4 + 0.10*ground_tail, -0.47, 0.63 - ground_tail*0.55),
                       (wagx*0.8 + 0.20*ground_tail, -0.52, 0.76 - ground_tail*0.70),
                       (wagx + 0.28*ground_tail, -0.50, 0.86 - ground_tail*0.80)],
                      [0.040, 0.034, 0.026, 0.016])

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
        for ring, (z, rr, n) in enumerate([(-0.24, 0.205, 9), (0.02, 0.20, 10), (0.24, 0.16, 8)]):
            for i in range(n):
                a = 2 * math.pi * (i + ring * 0.37) / n
                x, y = rr*V*math.cos(a), rr*V*math.sin(a)
                # pangkal duri membulat menyatu badan + duri tegak keluar
                prim('sphere', f"duri_pangkal_{ring}_{i}", (x*0.97, y*0.97, z*V),
                     (0.040*V,)*3, spike_mat, root, segments=14, ring_count=10)
                sp = prim('cone', f"duri_peluru_{ring}_{i}",
                          (x*1.10, y*1.10, z*V + 0.012*V),
                          (0.036*V, 0.036*V, 0.075*V), spike_mat, root,
                          rot=(math.radians(90) * math.sin(a) * -1, math.radians(90) * math.cos(a), 0),
                          vertices=12)
    def set_stealth(self, on):
        if on:
            # siluman: alfa 0,25 + tepi bercahaya fresnel (rencana §4.4)
            if 'peluru_siluman' not in _mats:
                m = bpy.data.materials.new('peluru_siluman'); m.use_nodes = True
                nt = m.node_tree; nt.nodes.clear()
                out = nt.nodes.new('ShaderNodeOutputMaterial')
                fres = nt.nodes.new('ShaderNodeFresnel')
                fres.inputs['IOR'].default_value = 1.25
                ramp = nt.nodes.new('ShaderNodeValToRGB')
                ramp.color_ramp.elements[0].position = 0.55
                ramp.color_ramp.elements[0].color = (0, 0, 0, 1)
                ramp.color_ramp.elements[1].position = 0.95
                ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
                nt.links.new(fres.outputs['Fac'], ramp.inputs['Fac'])
                glass = nt.nodes.new('ShaderNodeBsdfPrincipled')
                glass.inputs['Base Color'].default_value = srgb('#E88A90')
                glass.inputs['Roughness'].default_value = 0.08
                glass.inputs['Alpha'].default_value = 0.25
                emis = nt.nodes.new('ShaderNodeEmission')
                emis.inputs['Color'].default_value = srgb('#FF5A5F')
                emis.inputs['Strength'].default_value = 1.8
                mix = nt.nodes.new('ShaderNodeMixShader')
                nt.links.new(ramp.outputs['Color'], mix.inputs['Fac'])
                nt.links.new(glass.outputs[0], mix.inputs[1])
                nt.links.new(emis.outputs[0], mix.inputs[2])
                nt.links.new(mix.outputs[0], out.inputs['Surface'])
                try: m.surface_render_method = 'BLENDED'
                except Exception:
                    try: m.blend_method = 'BLEND'
                    except Exception: pass
                _mats['peluru_siluman'] = m
            self.body.data.materials[0] = _mats['peluru_siluman']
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
# Helper benda set (audit benda G1): box3 = bevel UNIFORM nyata (rounded_box lama
# bevel-nya anisotropik thd skala objek -> benda tipis terbaca balok). Tekstur
# poster/register/label/jam/seprai/lantai digambar prosedural di sini karena
# GitHub menjalankan gen_textures.py sebelum render (file PNG baru tak aman).
def box3(name, loc, size, mat=None, parent=None, rot=(0, 0, 0), bev=0.008):
    ob = prim('cube', name, loc, (1, 1, 1), mat, parent, rot)
    ob.data.transform(Matrix.Diagonal((size[0]/2, size[1]/2, size[2]/2, 1)))
    ob.scale = (1, 1, 1)
    if bev > 0:
        mod = ob.modifiers.new("bev", 'BEVEL')
        mod.width = min(bev, min(size) * 0.45); mod.segments = 3
        sub = ob.modifiers.new("sub", 'SUBSURF'); sub.levels = 1; sub.render_levels = 1
    return smooth(ob)

def quad_uv(name, loc, size, mat, parent=None, rot=(0, 0, 0), uv=(0, 0, 1, 1)):
    """Bidang XY menghadap +Z dgn sub-rect UV (halaman buku, label, poster)."""
    w, h = size[0]/2, size[1]/2
    verts = [(-w, -h, 0), (w, -h, 0), (w, h, 0), (-w, h, 0)]
    uvs = [(uv[0], uv[1]), (uv[2], uv[1]), (uv[2], uv[3]), (uv[0], uv[3])]
    ob = mesh_obj(name, verts, [(0, 1, 2, 3)], mat, parent, uvs)
    ob.location = loc; ob.rotation_euler = rot
    return ob

_FONT57 = {c: s.split('/') for c, s in {
 'A':'.###./#...#/#...#/#####/#...#/#...#/#...#', 'B':'####./#...#/#...#/####./#...#/#...#/####.',
 'C':'.####/#..../#..../#..../#..../#..../.####', 'D':'###../#..#./#...#/#...#/#...#/#..#./###..',
 'E':'#####/#..../#..../####./#..../#..../#####', 'F':'#####/#..../#..../####./#..../#..../#....',
 'G':'.####/#..../#..../#.###/#...#/#...#/.###.', 'H':'#...#/#...#/#...#/#####/#...#/#...#/#...#',
 'I':'.###./..#../..#../..#../..#../..#../.###.', 'J':'..###/...#./...#./...#./...#./#..#./.##..',
 'K':'#...#/#..#./#.#../##.../#.#../#..#./#...#', 'L':'#..../#..../#..../#..../#..../#..../#####',
 'M':'#...#/##.##/#.#.#/#.#.#/#...#/#...#/#...#', 'N':'#...#/##..#/#.#.#/#..##/#...#/#...#/#...#',
 'O':'.###./#...#/#...#/#...#/#...#/#...#/.###.', 'P':'####./#...#/#...#/####./#..../#..../#....',
 'Q':'.###./#...#/#...#/#...#/#.#.#/#..#./.##.#', 'R':'####./#...#/#...#/####./#.#../#..#./#...#',
 'S':'.####/#..../#..../.###./....#/....#/####.', 'T':'#####/..#../..#../..#../..#../..#../..#..',
 'U':'#...#/#...#/#...#/#...#/#...#/#...#/.###.', 'V':'#...#/#...#/#...#/#...#/#...#/.#.#./..#..',
 'W':'#...#/#...#/#...#/#.#.#/#.#.#/##.##/#...#', 'X':'#...#/.#.#./..#../..#../..#../.#.#./#...#',
 'Y':'#...#/#...#/.#.#./..#../..#../..#../..#..', 'Z':'#####/....#/...#./..#../.#.../#..../#####',
 '0':'.###./#..##/#.#.#/##..#/#...#/#...#/.###.', '1':'..#../.##../..#../..#../..#../..#../.###.',
 '2':'.###./#...#/....#/...#./..#../.#.../#####', '3':'#####/...#./..#../...#./....#/#...#/.###.',
 '4':'...#./..##./.#.#./#..#./#####/...#./...#.', '5':'#####/#..../####./....#/....#/#...#/.###.',
 '6':'..#../.#.../#..../####./#...#/#...#/.###.', '7':'#####/....#/...#./..#../..#../..#../..#..',
 '8':'.###./#...#/#...#/.###./#...#/#...#/.###.', '9':'.###./#...#/#...#/.####/....#/...#./..#..',
 '?':'.###./#...#/....#/...#./..#../...../..#..', '.':'...../...../...../...../...../.##../.##..',
 '-':'...../...../...../#####/...../...../.....', ':':'...../.##../.##../...../.##../.##../.....',
 '/':'....#/....#/...#./..#../.#.../#..../#....', '+':'...../..#../..#../#####/..#../..#../.....',
 ' ':'...../...../...../...../...../...../.....',
}.items()}

class _Kanvas:
    """Kanvas RGBA numpy asal-usul kiri-atas utk tekstur benda."""
    def __init__(self, w, h, bg):
        import numpy as np
        self.np = np; self.w, self.h = w, h
        self.a = np.zeros((h, w, 4), dtype=np.float32)
        self.a[:, :] = [c/255 for c in bg[:3]] + [(bg[3]/255 if len(bg) > 3 else 1.0)]
    def rect(self, x0, y0, x1, y1, col):
        x0, x1 = max(0, int(x0)), min(self.w, int(x1))
        y0, y1 = max(0, int(y0)), min(self.h, int(y1))
        if x1 > x0 and y1 > y0:
            self.a[y0:y1, x0:x1] = [c/255 for c in col[:3]] + [(col[3]/255 if len(col) > 3 else 1.0)]
    def ellipse(self, cx, cy, rx, ry, col, ring=0, y_min=None):
        np = self.np
        x0, x1 = max(0, int(cx-rx-1)), min(self.w, int(cx+rx+2))
        y0, y1 = max(0, int(cy-ry-1)), min(self.h, int(cy+ry+2))
        if x1 <= x0 or y1 <= y0: return
        yy, xx = np.mgrid[y0:y1, x0:x1]
        d = ((xx-cx)/max(rx, 1))**2 + ((yy-cy)/max(ry, 1))**2
        m = d <= 1.0
        if ring: m &= d >= (1-ring/max(rx, ry))**2
        if y_min is not None: m &= yy >= y_min
        sub = self.a[y0:y1, x0:x1]
        sub[m] = [c/255 for c in col[:3]] + [(col[3]/255 if len(col) > 3 else 1.0)]
    def line(self, x0, y0, x1, y1, w, col):
        n = max(2, int(math.hypot(x1-x0, y1-y0) / max(1.0, w*0.75)))
        for i in range(n+1):
            t = i/n
            self.ellipse(x0+(x1-x0)*t, y0+(y1-y0)*t, w/2, w/2, col)
    def poly(self, pts, col):
        ys = [p[1] for p in pts]
        for y in range(max(0, int(min(ys))), min(self.h, int(max(ys))+1)):
            xs = []
            for (ax, ay), (bx, by) in zip(pts, pts[1:]+pts[:1]):
                if (ay <= y < by) or (by <= y < ay):
                    xs.append(ax + (y-ay)/(by-ay)*(bx-ax))
            xs.sort()
            for i in range(0, len(xs)-1, 2):
                self.rect(xs[i], y, xs[i+1], y+1, col)
    def rrect(self, x0, y0, x1, y1, r, col):
        self.rect(x0+r, y0, x1-r, y1, col); self.rect(x0, y0+r, x1, y1-r, col)
        for cx, cy in ((x0+r, y0+r), (x1-r, y0+r), (x0+r, y1-r), (x1-r, y1-r)):
            self.ellipse(cx, cy, r, r, col)
    def text(self, cx, y, s, scale, col):
        w = len(s) * 6 * scale - scale
        x = cx - w/2
        for ch in s.upper():
            glyph = _FONT57.get(ch, _FONT57[' '])
            for ry, row in enumerate(glyph):
                for rx, px in enumerate(row):
                    if px == '#':
                        self.rect(x+rx*scale, y+ry*scale, x+(rx+1)*scale, y+(ry+1)*scale, col)
            x += 6*scale
    def noise(self, amt=0.03, seed=3):
        rng = self.np.random.default_rng(seed)
        self.a[:, :, :3] = self.np.clip(
            self.a[:, :, :3] + rng.normal(0, amt, (self.h, self.w, 1)), 0, 1)

_tex_benda = {}
def mat_kanvas(name, kanvas, rough=0.88, bump=0.04, alpha=False, repeat=(1, 1)):
    if name in _tex_benda: return _tex_benda[name]
    img = bpy.data.images.new(name + '_img', kanvas.w, kanvas.h, alpha=True)
    img.pixels = kanvas.np.flipud(kanvas.a).ravel().tolist()
    img.pack()
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs['Roughness'].default_value = rough
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (repeat[0], repeat[1], 1)
    node = nt.nodes.new('ShaderNodeTexImage'); node.image = img; node.extension = 'REPEAT'
    nt.links.new(tc.outputs['UV'], mp.inputs['Vector'])
    nt.links.new(mp.outputs['Vector'], node.inputs['Vector'])
    nt.links.new(node.outputs['Color'], bsdf.inputs['Base Color'])
    if alpha:
        nt.links.new(node.outputs['Alpha'], bsdf.inputs['Alpha'])
        try: m.surface_render_method = 'BLENDED'
        except Exception:
            try: m.blend_method = 'BLEND'
            except Exception: pass
    if bump > 0:
        bp = nt.nodes.new('ShaderNodeBump')
        bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = 0.01
        nt.links.new(node.outputs['Color'], bp.inputs['Height'])
        nt.links.new(bp.outputs['Normal'], bsdf.inputs['Normal'])
    _tex_benda[name] = m; return m

def _tex_poster_cuci():
    k = _Kanvas(512, 720, (243, 246, 241))
    k.rect(0, 0, 512, 118, (24, 112, 150)); k.rect(0, 118, 512, 128, (46, 163, 154))
    k.text(256, 34, "CUCI TANGAN", 7, (255, 255, 255))
    k.text(256, 148, "15 MENIT + SABUN", 4, (24, 90, 120))
    # keran: pipa tegak + lengan melengkung + mulut + tuas
    pipa, gelap, terang = (128, 142, 152), (92, 106, 118), (168, 182, 192)
    k.rrect(138, 268, 192, 566, 16, pipa); k.rect(150, 280, 164, 554, terang)
    k.rrect(138, 238, 348, 292, 24, pipa); k.rect(150, 248, 336, 260, terang)
    k.rrect(306, 238, 352, 338, 14, gelap); k.ellipse(329, 338, 23, 10, (60, 72, 82))
    k.rrect(112, 206, 218, 234, 12, (46, 140, 180))
    k.ellipse(165, 240, 17, 15, gelap)
    # air: aliran + tetes
    for i, x in enumerate(range(300, 360, 9)):
        k.line(x, 352, x + (i-3)*2, 486, 5, (96, 176, 224))
    for cx, cy, r in ((306, 452, 8), (352, 430, 7), (329, 500, 9)):
        k.ellipse(cx, cy, r*0.7, r, (120, 196, 238))
    # dua tangan di bawah air + busa
    kulit, kulit2 = (232, 186, 150), (216, 164, 128)
    k.ellipse(272, 528, 74, 34, kulit2); k.ellipse(352, 512, 70, 32, kulit)
    for i in range(4):
        k.line(318+i*22, 492, 330+i*22, 458, 15, kulit)
        k.line(232+i*20, 508, 222+i*20, 476, 14, kulit2)
    for cx, cy, r in ((238, 492, 20), (300, 472, 15), (386, 486, 18), (340, 540, 13), (262, 548, 12)):
        k.ellipse(cx, cy, r, r, (210, 238, 250)); k.ellipse(cx-r*0.3, cy-r*0.3, r*0.35, r*0.35, (255, 255, 255))
    # baskom
    k.ellipse(312, 556, 138, 52, (70, 130, 160), y_min=556)
    k.ellipse(312, 556, 138, 20, (140, 196, 224))
    k.ellipse(312, 552, 118, 15, (190, 226, 244))
    k.rect(0, 648, 512, 720, (24, 112, 90))
    k.text(256, 658, "POS KESEHATAN", 4, (255, 255, 255))
    k.text(256, 690, "DESA SUKAMAJU", 3, (214, 240, 226))
    k.noise(0.015, 5); return k

def _tex_poster_rabies():
    k = _Kanvas(512, 720, (247, 241, 227))
    k.rect(0, 0, 512, 118, (196, 38, 46)); k.rect(0, 118, 512, 128, (232, 150, 60))
    k.text(256, 34, "WASPADA RABIES", 6, (255, 255, 255))
    cok, cok2 = (104, 78, 52), (80, 58, 38)
    k.line(118, 330, 58, 238, 26, cok)                       # ekor
    k.ellipse(238, 372, 138, 82, cok)                        # badan
    k.ellipse(392, 292, 66, 62, cok)                         # kepala
    k.rrect(420, 306, 486, 344, 16, cok)                     # moncong
    k.ellipse(480, 322, 13, 11, (40, 30, 24))                # hidung
    k.poly([(356, 252), (378, 168), (406, 244)], cok2)       # telinga
    k.ellipse(404, 282, 9, 11, (247, 241, 227))              # mata
    k.line(348, 318, 360, 386, 20, (196, 38, 46))            # kalung
    for x in (150, 196, 300, 340):                           # kaki + cakar
        k.rrect(x, 420, x+30, 540, 10, cok)
        k.ellipse(x+18, 544, 22, 10, cok2)
    for i, t in enumerate(("DIGIGIT? CUCI LUKA", "DENGAN SABUN 15 MENIT", "LALU KE POS KESEHATAN")):
        k.text(256, 578 + i*42, t, 3, (70, 44, 30))
    k.noise(0.015, 6); return k

def _tex_register():
    k = _Kanvas(1024, 640, (246, 242, 230))
    k.rect(504, 0, 520, 640, (198, 186, 164))
    import random as _r; _r.seed(9)
    for side in (0, 512):
        k.rrect(side+26, 26, side+486, 84, 8, (226, 236, 238))
        k.text(side+256, 42, "REGISTER PASIEN", 4, (52, 84, 104))
        for cxx in (26, 96, 300, 396, 486):
            k.line(side+cxx, 100, side+cxx, 596, 2, (176, 190, 196))
        for r in range(10):
            y = 100 + r*55
            k.line(side+26, y, side+486, y, 2, (176, 190, 196))
            if r == 0:
                k.text(side+61, y+16, "NO", 2, (90, 110, 120))
                k.text(side+198, y+16, "NAMA", 2, (90, 110, 120))
                k.text(side+348, y+16, "KELUHAN", 2, (90, 110, 120))
                k.text(side+441, y+16, "TTD", 2, (90, 110, 120))
                continue
            k.text(side+61, y+18, str(r), 2, (70, 80, 110))
            for x0, x1 in ((112, 284), (316, 380)):
                x = side + x0
                while x < side + x1 - 24:
                    wlen = _r.randint(22, 48)
                    pts = [(x+i*4, y+34+4*math.sin(i*1.4+r)) for i in range(wlen//4)]
                    for a, b in zip(pts, pts[1:]):
                        k.line(a[0], a[1], b[0], b[1], 3, (62, 74, 116))
                    x += wlen + 14
            k.line(side+416, y+36, side+434, y+46, 4, (62, 74, 116))
            k.line(side+434, y+46, side+466, y+14, 4, (62, 74, 116))
        k.line(side+26, 596, side+486, 596, 2, (176, 190, 196))
    k.noise(0.012, 7); return k

def _tex_label_obat():
    k = _Kanvas(256, 256, (246, 244, 238))
    k.rect(0, 0, 256, 62, (34, 140, 130))
    k.text(128, 16, "OBAT", 5, (255, 255, 255))
    k.rect(112, 78, 144, 142, (196, 38, 46)); k.rect(96, 94, 160, 126, (196, 38, 46))
    for r in range(3):
        k.rect(34, 162+r*28, 222-r*36, 172+r*28, (140, 150, 156))
    k.noise(0.01, 8); return k

def _tex_jam():
    k = _Kanvas(512, 512, (244, 242, 234))
    k.ellipse(256, 256, 248, 248, (52, 58, 64))
    k.ellipse(256, 256, 232, 232, (244, 242, 234))
    for i in range(60):
        a = i*math.pi/30; big = i % 5 == 0
        r1, r2 = (186, 224) if big else (204, 224)
        k.line(256+r1*math.sin(a), 256-r1*math.cos(a),
               256+r2*math.sin(a), 256-r2*math.cos(a), 11 if big else 5, (40, 46, 52))
    for t, x, y in (("12", 256, 76), ("3", 402, 238), ("6", 256, 394), ("9", 110, 238)):
        k.text(x, y, t, 6, (40, 46, 52))
    k.text(256, 150, "POS", 4, (96, 112, 116))
    k.ellipse(256, 256, 15, 15, (40, 46, 52))
    k.noise(0.01, 9); return k

def _tex_dial_tensi():
    k = _Kanvas(256, 256, (246, 246, 242))
    k.ellipse(128, 128, 124, 124, (44, 48, 54))
    k.ellipse(128, 128, 112, 112, (246, 246, 242))
    for i in range(31):
        a = math.radians(-225 + i*9); big = i % 5 == 0
        r1, r2 = (80, 104) if big else (92, 104)
        col = (196, 38, 46) if i >= 24 else (44, 48, 54)
        k.line(128+r1*math.sin(a), 128-r1*math.cos(a),
               128+r2*math.sin(a), 128-r2*math.cos(a), 6 if big else 3, col)
    for t, x, y in (("0", 66, 188), ("100", 128, 52), ("200", 190, 188)):
        k.text(x, y, t, 3, (44, 48, 54))
    a = math.radians(38)
    k.line(128, 128, 128+88*math.sin(a), 128-88*math.cos(a), 7, (196, 38, 46))
    k.ellipse(128, 128, 11, 11, (44, 48, 54))
    return k

def _tex_seprai():
    k = _Kanvas(512, 512, (240, 236, 226))
    for x in range(0, 512, 64):
        k.rect(x, 0, x+13, 512, (206, 220, 232))
        k.rect(x+17, 0, x+21, 512, (172, 196, 216))
    k.noise(0.018, 10); return k

def _tex_lantai():
    k = _Kanvas(512, 512, (206, 198, 178))
    import random as _r; _r.seed(4)
    for gy in range(2):
        for gx in range(2):
            v = _r.randint(-9, 9)
            k.rect(gx*256+5, gy*256+5, gx*256+251, gy*256+251, (224+v, 216+v, 194+v))
            for _ in range(46):
                x = gx*256+_r.randrange(244); y = gy*256+_r.randrange(244)
                k.ellipse(x, y, _r.randint(2, 7), _r.randint(1, 4), (204, 194, 172))
    k.noise(0.016, 11); return k

def _tex_selimut():
    k = _Kanvas(512, 512, (46, 110, 104))
    for i in range(0, 512, 128):
        k.rect(i, 0, i+34, 512, (36, 88, 84)); k.rect(0, i, 512, i+34, (58, 128, 118))
        k.rect(i+52, 0, i+60, 512, (216, 170, 92)); k.rect(0, i+52, 512, i+60, (198, 96, 70))
    k.noise(0.02, 12); return k

def _tex_kaca_hujan():
    k = _Kanvas(512, 512, (170, 198, 218, 30))
    import random as _r; _r.seed(13)
    for _ in range(380):
        x, y, r = _r.randrange(512), _r.randrange(512), _r.randint(2, 6)
        k.ellipse(x, y, r, r, (216, 238, 250, 165))
    for _ in range(52):
        x, y = _r.randrange(512), _r.randrange(380)
        k.line(x, y, x+_r.randint(-3, 3), y+_r.randint(30, 96), 3, (206, 232, 246, 130))
    return k

def make_cup(name, parent, scale=1.0):
    """Gelas minum kaca: dasar tebal, dinding menirus, bibir, air + permukaan.
    Tinggi 0,113 m, Ø mulut 0,088 m pada skala 1 (pusat di tengah tinggi)."""
    grp = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(grp); grp.parent = parent
    glass = mat_glass('gelas_kaca', alpha=0.20, tint='#DFF2F6')
    prof = profile_smooth([(0.001, -0.056), (0.030, -0.056), (0.034, -0.050),
                           (0.036, -0.030), (0.040, 0.020), (0.044, 0.056)], 18)
    body = lathe(name + '_badan', prof, glass, grp, sides=36)
    no_shadow(body)
    prim('cyl', name + '_dasar_tebal', (0, 0, -0.050), (0.032, 0.032, 0.007),
         mat_glass('dasar_gelas', alpha=0.42, tint='#CDE9F0'), grp, vertices=32)
    water = prim('cyl', name + '_air', (0, 0, 0.012), (0.0375, 0.0375, 0.036),
                 mat_glass('air_gelas', alpha=0.42, tint='#A9D4EC'), grp, vertices=32)
    no_shadow(water)
    prim('cyl', name + '_permukaan_air', (0, 0, 0.0485), (0.0385, 0.0385, 0.0016),
         mat_glass('permukaan_air', alpha=0.66, tint='#D8EFFA'), grp, vertices=32)
    prim('torus', name + '_bibir', (0, 0, 0.056), (1, 1, 0.55),
         mat_color('bibir_gelas', '#F2FAFC', rough=0.12), grp,
         major_radius=0.0435, minor_radius=0.0032, major_segments=36, minor_segments=8)
    prim('torus', name + '_ring_dasar', (0, 0, -0.053), (1, 1, 0.6),
         mat_color('ring_gelas', '#E4F2F6', rough=0.2), grp,
         major_radius=0.0325, minor_radius=0.0028, major_segments=32, minor_segments=8)
    grp.scale = (scale,)*3
    return {'grp': grp, 'water': water}

def make_teapot(parent, loc, rotz=0.0):
    """Teko enamel: badan lathe, tutup+knop, corong bermulut, gagang+mount,
    ring dasar + strip biru. Tinggi total ±0,20 m, alas di z=0 lokal."""
    grp = bpy.data.objects.new('teko_enamel', None)
    bpy.context.collection.objects.link(grp); grp.parent = parent
    grp.location = loc; grp.rotation_euler = (0, 0, rotz)
    enamel = mat_color('enamel_putih', '#EDE8DC', rough=0.30, var=0.04)
    biru = mat_color('enamel_biru', '#2E5F8A', rough=0.35, var=0.04)
    prof = profile_smooth([(0.001, 0.004), (0.062, 0.004), (0.088, 0.020),
                           (0.098, 0.062), (0.090, 0.112), (0.062, 0.142),
                           (0.056, 0.152)], 22)
    lathe('badan_teko', prof, enamel, grp, sides=36)
    prim('torus', 'ring_dasar_teko', (0, 0, 0.008), (1, 1, 0.55), biru, grp,
         major_radius=0.070, minor_radius=0.006, major_segments=36, minor_segments=8)
    prim('torus', 'strip_teko', (0, 0, 0.128), (1, 1, 0.5), biru, grp,
         major_radius=0.074, minor_radius=0.004, major_segments=36, minor_segments=8)
    prim('cyl', 'leher_teko', (0, 0, 0.156), (0.052, 0.052, 0.008), enamel, grp, vertices=28)
    prim('sphere', 'tutup_teko', (0, 0, 0.166), (0.050, 0.050, 0.026), biru, grp,
         segments=28, ring_count=14)
    prim('sphere', 'knop_teko', (0, 0, 0.196), (0.016, 0.016, 0.014),
         mat_color('knop_teko', '#2A2E33', rough=0.45), grp, segments=16, ring_count=10)
    spout = Tube('corong_teko', enamel, grp, outline=None)
    spout.set([(0.072, 0, 0.058), (0.122, 0, 0.096), (0.152, 0, 0.142), (0.162, 0, 0.162)],
              [0.030, 0.023, 0.016, 0.013])
    prim('cyl', 'mulut_corong_teko', (0.164, 0, 0.166), (0.0125, 0.0125, 0.004),
         mat_color('mulut_teko', '#3A3630', rough=0.7), grp,
         rot=(0, math.radians(24), 0), vertices=16)
    handle = Tube('gagang_teko', mat_color('gagang_teko', '#33373D', rough=0.5), grp, outline=None)
    handle.set([(-0.078, 0, 0.128), (-0.138, 0, 0.118), (-0.148, 0, 0.066), (-0.092, 0, 0.036)],
               [0.0105]*4)
    for z in (0.128, 0.036):
        prim('sphere', f"mount_gagang_teko_{z}", (-0.082, 0, z), (0.017, 0.013, 0.017),
             biru, grp, segments=14, ring_count=10)
    crack = Tube('retak_teko', mat_color('retak', '#7A7062', rough=0.7), grp, outline=None)
    crack.set([(0.030, 0.090, 0.128), (0.046, 0.094, 0.090), (0.032, 0.096, 0.052)],
              [0.0020]*3)
    return grp

def make_petromak(parent, loc):
    """Petromak tekanan: tangki lathe + tutup isi + pompa, rangka 3 tiang,
    kaca cerobong, mantel menyala berinti, tudung ventilasi, gagang lengkung.
    Tinggi badan ±0,34 m, alas di z=0 lokal."""
    grp = bpy.data.objects.new('petromak', None)
    bpy.context.collection.objects.link(grp); grp.parent = parent; grp.location = loc
    metal = mat_color('petromak_logam', '#8A5A34', rough=0.40, metallic=0.55, var=0.08)
    gelap = mat_color('petromak_gelap', '#4A3626', rough=0.5, metallic=0.4)
    lathe('tangki_petromak', profile_smooth(
        [(0.001, 0.002), (0.058, 0.002), (0.076, 0.018), (0.080, 0.048),
         (0.068, 0.080), (0.040, 0.098), (0.034, 0.108)], 20), metal, grp, sides=32)
    prim('torus', 'ring_alas_petromak', (0, 0, 0.010), (1, 1, 0.55), gelap, grp,
         major_radius=0.068, minor_radius=0.007, major_segments=32, minor_segments=8)
    prim('cyl', 'tutup_isi_petromak', (0.048, -0.030, 0.096), (0.017, 0.017, 0.014),
         gelap, grp, rot=(math.radians(18), math.radians(-24), 0), vertices=16)
    pompa = Tube('pompa_petromak', gelap, grp, outline=None)
    pompa.set([(-0.055, -0.038, 0.070), (-0.088, -0.062, 0.058)], [0.009, 0.009])
    prim('sphere', 'knop_pompa_petromak', (-0.096, -0.068, 0.056), (0.016,)*3,
         mat_color('knop_pompa', '#2A2E33', rough=0.5), grp, segments=14, ring_count=10)
    prim('cyl', 'leher_petromak', (0, 0, 0.118), (0.030, 0.030, 0.016), gelap, grp, vertices=20)
    prim('cyl', 'piring_petromak', (0, 0, 0.132), (0.062, 0.062, 0.006), metal, grp, vertices=28)
    for a in (0.5, 2.6, 4.7):  # tiang rangka penahan tudung
        tiang = Tube(f"tiang_rangka_petromak_{a}", gelap, grp, outline=None)
        tiang.set([(0.058*math.cos(a), 0.058*math.sin(a), 0.132),
                   (0.052*math.cos(a), 0.052*math.sin(a), 0.272)], [0.0045, 0.0045])
    chimney = lathe('kaca_petromak', profile_smooth(
        [(0.046, 0.136), (0.058, 0.180), (0.052, 0.228), (0.040, 0.268)], 16),
        mat_glass('kaca_petromak', alpha=0.16), grp, sides=28)
    no_shadow(chimney)
    flame = prim('sphere', 'nyala_petromak', (0, 0, 0.196), (0.024, 0.024, 0.046),
                 mat_emissive('nyala', '#FFB45A', 9.0), grp, segments=20, ring_count=14)
    no_shadow(flame)
    inti = prim('sphere', 'inti_mantel_petromak', (0, 0, 0.190), (0.013, 0.013, 0.028),
                mat_emissive('nyala_inti', '#FFE9B8', 14.0), grp, segments=16, ring_count=12)
    no_shadow(inti)
    prim('cyl', 'cerobong_petromak', (0, 0, 0.282), (0.038, 0.038, 0.016), gelap, grp, vertices=20)
    lathe('tudung_petromak', profile_smooth(
        [(0.086, 0.292), (0.082, 0.306), (0.052, 0.332), (0.020, 0.344), (0.001, 0.346)], 16),
        metal, grp, sides=32)
    for i in range(8):  # lubang ventilasi tudung
        a = i * math.pi / 4
        prim('sphere', f"ventilasi_petromak_{i}",
             (0.062*math.cos(a), 0.062*math.sin(a), 0.318), (0.007, 0.007, 0.005),
             gelap, grp, segments=10, ring_count=8)
    handle = Tube('gagang_petromak', gelap, grp, outline=None)
    handle.set([(-0.066, 0, 0.096), (-0.098, 0, 0.240), (-0.052, 0, 0.352),
                (0.052, 0, 0.352), (0.098, 0, 0.240), (0.066, 0, 0.096)], [0.0055]*6)
    return {'grp': grp, 'flame': flame}

def make_book(parent, loc, rot=(0, 0, 0), scale=1.0):
    """Buku register TERBUKA: bentang 0,44 x 0,30 m, dua halaman miring dari
    punggung tengah, tiap halaman separuh tekstur register (header+tabel+
    tulisan kecil). Sampul teal berbingkai emas di bawah blok halaman."""
    grp = bpy.data.objects.new('buku_register', None)
    bpy.context.collection.objects.link(grp); grp.parent = parent
    grp.location = loc; grp.rotation_euler = rot; grp.scale = (scale,)*3
    sampul_m = mat_color('sampul_register_mat2', '#24586A', rough=0.62, var=0.05)
    emas_m = mat_color('bingkai_sampul', '#C8A85E', rough=0.45, metallic=0.35)
    kertas_m = mat_color('tepi_halaman', '#E9E2CE', rough=0.95, var=0.04)
    reg_m = mat_kanvas('register_mat2', _tex_register(), rough=0.92, bump=0.02)
    for s in (-1, 1):
        panel = bpy.data.objects.new(f"panel_buku_{s}", None)
        bpy.context.collection.objects.link(panel); panel.parent = grp
        panel.rotation_euler = (0, math.radians(-s*13), 0)  # halaman naik ke punggung
        box3(f"sampul_register_{s}", (s*0.112, 0, -0.014), (0.228, 0.308, 0.008),
             sampul_m, panel, bev=0.004)
        box3(f"bingkai_sampul_{s}", (s*0.112, 0, -0.019), (0.204, 0.284, 0.003),
             emas_m, panel, bev=0.0015)
        box3(f"blok_halaman_{s}", (s*0.108, 0, -0.004), (0.214, 0.294, 0.014),
             kertas_m, panel, bev=0.003)
        uv = (0.0, 0.0, 0.5, 1.0) if s < 0 else (0.5, 0.0, 1.0, 1.0)
        quad_uv(f"halaman_register_{s}", (s*0.108, 0, 0.0035), (0.210, 0.290),
                reg_m, panel, uv=uv)
    prim('cyl', 'punggung_buku', (0, 0, -0.012), (0.014, 0.014, 0.152),
         sampul_m, grp, rot=(math.radians(90), 0, 0), vertices=14)
    return grp

# ---------------------------------------------------------------- Set B ruang periksa L4
def build_set_b():
    S = {}
    root = bpy.data.objects.new('set_b_pos', None)
    bpy.context.collection.objects.link(root); S['root'] = root
    floor_m = mat_kanvas('lantai_mat2', _tex_lantai(), rough=0.42, bump=0.06, repeat=(8, 7))
    wall_low = mat_tex('dinding_keramik_mat', 'dinding_keramik.png', rough=0.38, repeat=(3.6, 3), bump=0.07)
    wall_up = mat_tex('plester_mat', 'plester_hijau.png', rough=0.92, repeat=(5, 2.2), bump=0.06)
    wood_m = mat_tex('kayu_mat', 'kayu.png', rough=0.72, repeat=(1, 1), bump=0.08)
    wood_g = mat_color('kayu_cat_hijau2', '#5E7263', rough=0.78, var=0.06)
    wood_dark = mat_color('kayu_gelap', '#6B4A30', rough=0.72, var=0.08)
    iron = mat_color('besi_ranjang', '#3E4A4A', rough=0.45, metallic=0.6)
    # lantai, dinding belakang + kiri, plafon, skirting + lis
    fl = prim('plane', 'lantai_keramik', (0, -0.2, 0), (2.9, 2.5, 1), floor_m, root)
    prim('cube', 'dinding_belakang_bawah', (0, 2.02, 0.60), (2.9, 0.06, 0.60), wall_low, root)
    prim('cube', 'dinding_belakang_atas', (0, 2.02, 2.10), (2.9, 0.06, 0.90), wall_up, root)
    prim('cube', 'dinding_kiri_bawah', (-2.72, -0.2, 0.60), (0.06, 2.5, 0.60), wall_low, root)
    prim('cube', 'dinding_kiri_atas', (-2.72, -0.2, 2.10), (0.06, 2.5, 0.90), wall_up, root)
    prim('cube', 'plafon', (0, -0.2, 3.02), (2.9, 2.5, 0.05),
         mat_color('plafon_mat', '#CFC8B4', rough=0.95, noise_scale=4), root)
    box3('lis_dinding', (0, 1.955, 1.21), (5.8, 0.03, 0.045), wood_g, root, bev=0.006)
    box3('lis_dinding_kiri', (-2.655, -0.2, 1.21), (0.03, 5.0, 0.045), wood_g, root, bev=0.006)
    box3('skirting_belakang', (0, 1.95, 0.045), (5.8, 0.025, 0.09), wood_g, root, bev=0.005)
    box3('skirting_kiri', (-2.65, -0.2, 0.045), (0.025, 5.0, 0.09), wood_g, root, bev=0.005)
    # ---- ranjang besi + seprai tenun berlipat + bantal
    bed = bpy.data.objects.new('ranjang_besi', None)
    bpy.context.collection.objects.link(bed); bed.parent = root; S['bed'] = bed
    for x in (-1.52, 0.52):
        for y in (0.30, 1.26):
            prim('cyl', f"tiang_ranjang_{x}_{y}", (x, y, 0.545), (0.024, 0.024, 0.425), iron, bed, vertices=16)
            prim('sphere', f"bola_ranjang_{x}_{y}", (x, y, 0.985), (0.036,)*3, iron, bed,
                 segments=16, ring_count=10)
            prim('torus', f"roda_ranjang_{x}_{y}", (x, y, 0.048), (1, 1, 1),
                 mat_color('roda_ranjang', '#2A2E33', rough=0.6), bed,
                 rot=(math.radians(90), 0, 0), major_radius=0.034, minor_radius=0.015,
                 major_segments=20, minor_segments=10)
            box3(f"garpu_roda_{x}_{y}", (x, y, 0.105), (0.02, 0.055, 0.06), iron, bed, bev=0.005)
    for x in (-1.52, 0.52):  # palang kepala/kaki + jeruji
        for z in (0.92, 0.56):
            prim('cyl', f"palang_ranjang_{x}_{z}", (x, 0.78, z), (0.019, 0.019, 0.48), iron, bed,
                 rot=(math.radians(90), 0, 0), vertices=12)
        for i in range(5):
            prim('cyl', f"jeruji_ranjang_{x}_{i}", (x, 0.42 + i*0.18, 0.74),
                 (0.010, 0.010, 0.18), iron, bed, vertices=10)
    for y in (0.30, 1.26):  # rangka bawah kasur (bukan rel pemotong badan)
        prim('cyl', f"rel_ranjang_{y}", (-0.5, y, 0.24), (0.020, 0.020, 1.02), iron, bed,
             rot=(0, math.radians(90), 0), vertices=12)
    for i in range(7):  # bilah penopang kasur
        box3(f"bilah_ranjang_{i}", (-1.38 + i*0.295, 0.78, 0.275), (0.07, 0.92, 0.025),
             wood_dark, bed, bev=0.005)
    mattress = box3('kasur_ranjang', (-0.5, 0.78, 0.385), (2.0, 0.94, 0.17),
                    mat_color('kasur_mat', '#C9B696', rough=0.95, noise_scale=5, var=0.05), bed, bev=0.035)
    piping = Tube('piping_kasur', mat_color('piping_kasur', '#A98F68', rough=0.9), bed, outline=None)
    piping.set([(-1.46, 0.35, 0.462), (0.46, 0.35, 0.462), (0.49, 0.78, 0.462),
                (0.46, 1.21, 0.462), (-1.46, 1.21, 0.462), (-1.49, 0.78, 0.462),
                (-1.46, 0.35, 0.462)], [0.0075]*7)
    # seprai: grid berlipat gelombang panjang, juntai depan pendek + hem
    verts, faces, uvs = [], [], []
    nx, ny = 44, 26
    for j in range(ny + 1):
        v = j / ny   # 0 belakang -> 1 juntai bawah depan
        if v < 0.82:
            y = 1.24 - (v / 0.82) * 0.90; z = 0.485
        else:
            t = (v - 0.82) / 0.18; y = 0.34 - 0.02 * math.sin(t * math.pi); z = 0.485 - t * 0.225
        for i in range(nx + 1):
            u = i / nx; x = -1.50 + u * 2.0
            fold = 0.0045 * math.sin(u * 19 + v * 4) + 0.003 * math.sin(u * 9 - v * 6)
            zz = z + (fold if v < 0.82 else fold * 0.35)
            if v < 0.82:  # lesakan berbobot di bawah pantat+paha Darto
                dx = (x + 0.34) / 0.34; dy = (y - 0.52) / 0.27
                zz -= 0.020 * math.exp(-(dx*dx + dy*dy))
            yy = y + (0.014 * math.sin(u * 25) * (v - 0.82) / 0.18 if v >= 0.82 else 0)
            verts.append((x, yy, zz)); uvs.append((u * 3.0, v * 1.8))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            faces.append((a, a + 1, a + nx + 2, a + nx + 1))
    sheet = mesh_obj('seprai_tenun_berlipat', verts, faces,
                     mat_kanvas('seprai_mat2', _tex_seprai(), rough=0.92, bump=0.05), bed, uvs)
    sol = sheet.modifiers.new('tebal', 'SOLIDIFY'); sol.thickness = 0.007
    hem = Tube('hem_seprai', mat_color('hem_seprai', '#D8DEE2', rough=0.92), bed, outline=None)
    hem.set([(-1.50 + i*0.25, 0.322 + 0.012*math.sin(i*1.42), 0.262) for i in range(9)],
            [0.006]*9)
    # bantal + flange sarung bantal
    pillow_m = mat_color('bantal_mat', '#E2D8C4', rough=0.95, noise_scale=10, var=0.04)
    box3('flange_bantal', (-1.20, 0.80, 0.492), (0.63, 0.45, 0.024), pillow_m, bed,
         rot=(0, 0, math.radians(3)), bev=0.010)
    pillow = box3('bantal_ranjang', (-1.20, 0.80, 0.540), (0.56, 0.38, 0.13), pillow_m, bed,
                  rot=(0, math.radians(-3), math.radians(3)), bev=0.055)
    prim('sphere', 'lekuk_bantal', (-1.20, 0.80, 0.602), (0.10, 0.07, 0.012),
         mat_color('lekuk_bantal', '#CFC2A8', rough=0.95), bed, segments=18, ring_count=10)
    # selimut lipat di kaki ranjang + gulungan lipatan + rumbai depan
    blanket_m = mat_kanvas('selimut_mat', _tex_selimut(), rough=0.95, bump=0.06, repeat=(1.6, 1.6))
    box3('selimut_lipat', (0.24, 0.78, 0.508), (0.56, 0.96, 0.045), blanket_m, bed, bev=0.020)
    box3('juntai_selimut', (0.24, 0.312, 0.435), (0.56, 0.032, 0.15), blanket_m, bed, bev=0.014)
    prim('cyl', 'gulungan_selimut', (-0.055, 0.78, 0.530), (0.028, 0.028, 0.46), blanket_m, bed,
         rot=(math.radians(90), 0, 0), vertices=18)
    for i in range(9):
        rumbai = Tube(f"rumbai_selimut_{i}", mat_color('rumbai_selimut', '#D8A85E', rough=0.95),
                      bed, outline=None)
        fx = 0.00 + i*0.06
        rumbai.set([(fx, 0.305, 0.495), (fx, 0.295, 0.440)], [0.0035, 0.0035])
    # nampan berbibir + gelas hero di ranjang sisi kanan Darto (diisi ACT-CUP)
    tray = bpy.data.objects.new('nampan_gelas', None)
    bpy.context.collection.objects.link(tray); tray.parent = bed; tray.location = (-0.70, 0.52, 0.486)
    box3('dasar_nampan', (0, 0, 0), (0.30, 0.22, 0.014), wood_m, tray, bev=0.005)
    for sy in (-1, 1):
        box3(f"bibir_nampan_y{sy}", (0, sy*0.104, 0.016), (0.30, 0.012, 0.032), wood_dark, tray, bev=0.004)
    for sx in (-1, 1):
        box3(f"bibir_nampan_x{sx}", (sx*0.144, 0, 0.016), (0.012, 0.22, 0.032), wood_dark, tray, bev=0.004)
    # ---- meja samping + teko + gelas + petromak
    tbl = bpy.data.objects.new('meja_samping', None)
    bpy.context.collection.objects.link(tbl); tbl.parent = root; tbl.location = (-1.98, 0.78, 0)
    box3('atas_meja', (0, 0, 0.72), (0.70, 0.50, 0.04), wood_m, tbl, bev=0.010)
    for sx, sy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        box3(f"kaki_meja_{sx}_{sy}", (sx*0.30, sy*0.20, 0.35), (0.055, 0.055, 0.70),
             wood_dark, tbl, bev=0.008)
    box3('apron_meja_depan', (0, -0.20, 0.665), (0.60, 0.03, 0.07), wood_g, tbl, bev=0.006)
    box3('apron_meja_belakang', (0, 0.20, 0.665), (0.60, 0.03, 0.07), wood_g, tbl, bev=0.006)
    box3('laci_meja', (0, -0.215, 0.575), (0.52, 0.03, 0.13), wood_g, tbl, bev=0.008)
    box3('panel_laci_meja', (0, -0.232, 0.575), (0.44, 0.008, 0.09),
         mat_color('panel_laci', '#6E8474', rough=0.78, var=0.05), tbl, bev=0.004)
    prim('sphere', 'knop_laci', (0, -0.252, 0.575), (0.020,)*3,
         mat_color('knop', '#8A6A34', rough=0.4, metallic=0.6), tbl, segments=14, ring_count=10)
    box3('rak_bawah_meja', (0, 0, 0.16), (0.60, 0.40, 0.025), wood_m, tbl, bev=0.006)
    box3('kain_lipat_meja', (-0.14, 0.02, 0.205), (0.26, 0.20, 0.06),
         mat_color('kain_lipat', '#D8CFB8', rough=0.95, var=0.05), tbl, bev=0.018)
    prim('cyl', 'botol_meja_bawah', (0.16, 0.04, 0.245), (0.038, 0.038, 0.072),
         mat_color('botol_meja', '#2E6B8A', rough=0.25), tbl, vertices=18)
    prim('cyl', 'tutup_botol_meja', (0.16, 0.04, 0.330), (0.018, 0.018, 0.016),
         mat_color('tutup_botol2', '#E8E4DA', rough=0.5), tbl, vertices=12)
    make_teapot(tbl, (0.02, -0.14, 0.74), rotz=math.radians(-38))
    cup2 = make_cup('gelas_meja', tbl); cup2['grp'].location = (0.27, 0.16, 0.797)
    petro = make_petromak(tbl, (0.24, -0.13, 0.74)); S['petromak'] = petro
    # ---- lemari obat kaca + botol
    cab = bpy.data.objects.new('lemari_obat_kaca', None)
    bpy.context.collection.objects.link(cab); cab.parent = root; cab.location = (-2.48, 1.15, 0)
    cab.rotation_euler = (0, 0, math.radians(90))  # pintu kaca menghadap timur/kamera
    # badan BERONGGA nyata: panel sisi/belakang/atas/bawah + plinth + cornice
    dalam_m = mat_color('dalam_lemari', '#C4CFC2', rough=0.9, var=0.04)
    label_m = mat_kanvas('label_obat_mat', _tex_label_obat(), rough=0.85, bump=0.02)
    box3('plinth_lemari', (0, 0, 0.05), (0.96, 0.36, 0.10), wood_dark, cab, bev=0.008)
    box3('cornice_lemari', (0, 0, 2.055), (0.98, 0.38, 0.07), wood_g, cab, bev=0.010)
    for s in (-1, 1):
        box3(f"sisi_lemari_{s}", (s*0.445, 0, 1.06), (0.05, 0.34, 1.92), wood_g, cab, bev=0.008)
    box3('belakang_lemari', (0, 0.15, 1.06), (0.88, 0.04, 1.92), dalam_m, cab, bev=0.005)
    box3('atas_lemari', (0, 0, 1.995), (0.94, 0.34, 0.05), wood_g, cab, bev=0.008)
    box3('bawah_lemari', (0, 0, 0.125), (0.94, 0.34, 0.05), wood_g, cab, bev=0.008)
    # papan palang merah di muka atas
    box3('papan_palang_lemari', (0, -0.182, 1.995), (0.34, 0.015, 0.11),
         mat_color('papan_palang', '#F2EEE2', rough=0.8), cab, bev=0.004)
    palang_m = mat_color('palang_merah', '#C4262E', rough=0.6)
    box3('palang_lemari_v', (0, -0.195, 1.995), (0.028, 0.008, 0.084), palang_m, cab, bev=0.002)
    box3('palang_lemari_h', (0, -0.195, 1.995), (0.084, 0.008, 0.028), palang_m, cab, bev=0.002)
    bottle_cols = ['#7A4A2E', '#2E6B8A', '#3E7A4A', '#8A2E3E', '#C8C2B2', '#2E5F8A']
    for sh in range(5):
        zbase = 0.15 + sh * 0.38
        if sh > 0:
            box3(f"rak_lemari_{sh}", (0, -0.01, zbase - 0.013), (0.84, 0.27, 0.026),
                 wood_m, cab, bev=0.005)
        for i in range(5):
            x = -0.32 + i * 0.16
            kind = (sh + i) % 5
            if kind == 4:  # toples kaca bertutup
                toples = lathe(f"toples_lemari_{sh}_{i}", profile_smooth(
                    [(0.001, 0), (0.048, 0), (0.056, 0.03), (0.056, 0.13), (0.048, 0.16)], 12),
                    mat_glass('toples_kaca', alpha=0.30, tint='#DCE9E2'), cab, sides=20)
                toples.location = (x, -0.01, zbase); no_shadow(toples)
                prim('cyl', f"isi_toples_{sh}_{i}", (x, -0.01, zbase + 0.055),
                     (0.048, 0.048, 0.055), mat_color(f'isi_toples_{sh}', '#D8C8A8', rough=0.95),
                     cab, vertices=18)
                prim('cyl', f"tutup_toples_{sh}_{i}", (x, -0.01, zbase + 0.175),
                     (0.052, 0.052, 0.016), mat_color('tutup_toples', '#8A6A34', rough=0.45, metallic=0.5),
                     cab, vertices=20)
                continue
            if kind == 3:  # kotak obat di rak
                box3(f"kotak_lemari_{sh}_{i}", (x, -0.01, zbase + 0.085), (0.12, 0.10, 0.17),
                     mat_color(f'kotak_lemari_{sh}', bottle_cols[(sh+i) % 6], rough=0.8),
                     cab, bev=0.008)
                quad_uv(f"label_kotak_lemari_{sh}_{i}", (x, -0.062, zbase + 0.085),
                        (0.085, 0.085), label_m, cab, rot=(math.radians(90), 0, 0))
                continue
            h = 0.15 + ((sh*7 + i*37) % 5) * 0.018
            bm = mat_color(f'botol_{sh}_{i}', bottle_cols[(sh + i) % 6], rough=0.22, var=0.05)
            prim('cyl', f"botol_obat_{sh}_{i}", (x, -0.01, zbase + h/2),
                 (0.040, 0.040, h/2), bm, cab, vertices=18)
            prim('cone', f"bahu_botol_{sh}_{i}", (x, -0.01, zbase + h + 0.018),
                 (0.040, 0.040, 0.018), bm, cab, vertices=18)
            prim('cyl', f"leher_botol_{sh}_{i}", (x, -0.01, zbase + h + 0.048),
                 (0.015, 0.015, 0.016), bm, cab, vertices=12)
            prim('cyl', f"tutup_botol_{sh}_{i}", (x, -0.01, zbase + h + 0.072),
                 (0.018, 0.018, 0.012), mat_color('tutup_botol', '#E8E4DA', rough=0.5), cab, vertices=12)
            quad_uv(f"label_botol_{sh}_{i}", (x, -0.0515, zbase + h/2),
                    (0.054, h*0.52), label_m, cab, rot=(math.radians(90), 0, 0))
    for s in (-1, 1):  # pintu kaca berbingkai penuh + engsel + knop
        gp = quad_uv(f"kaca_pintu_lemari_{s}", (s*0.21, -0.176, 1.06), (0.37, 1.72),
                     mat_glass('kaca_lemari', alpha=0.10), cab, rot=(math.radians(90), 0, 0))
        no_shadow(gp)
        for dx in (-0.20, 0.20):
            box3(f"tiang_pintu_lemari_{s}_{dx}", (s*0.21 + dx, -0.178, 1.06),
                 (0.038, 0.026, 1.80), wood_g, cab, bev=0.006)
        for z in (0.18, 1.06, 1.94):
            box3(f"palang_pintu_lemari_{s}_{z}", (s*0.21, -0.178, z),
                 (0.44, 0.026, 0.05), wood_g, cab, bev=0.006)
        for z in (0.45, 1.65):
            box3(f"engsel_lemari_{s}_{z}", (s*0.435, -0.185, z), (0.03, 0.014, 0.09),
                 mat_color('engsel', '#8A6A34', rough=0.4, metallic=0.6), cab, bev=0.003)
        prim('sphere', f"knop_lemari_{s}", (s*0.055, -0.205, 1.06), (0.019,)*3,
             mat_color('knop2', '#8A6A34', rough=0.4, metallic=0.6), cab, segments=14, ring_count=10)
    # ---- poster dinding belakang (utuh dalam frame S21) + jam dinding
    for name, kanvas, loc in [
            ('poster_cuci_tangan', _tex_poster_cuci, (-1.78, 1.955, 2.02)),
            ('poster_rabies', _tex_poster_rabies, (-1.16, 1.955, 2.02))]:
        box3(name + '_papan', loc, (0.58, 0.024, 0.80), wood_dark, root, bev=0.006)
        quad_uv(name, (loc[0], loc[1] - 0.015, loc[2]), (0.54, 0.76),
                mat_kanvas(name + '_mat2', kanvas(), rough=0.9, bump=0.02), root,
                rot=(math.radians(90), 0, 0))
        for dx in (-0.24, 0.24):
            for dz in (-0.34, 0.34):
                prim('sphere', f"pin_{name}_{dx}_{dz}", (loc[0]+dx, loc[1]-0.020, loc[2]+dz),
                     (0.009,)*3, mat_color('pin_poster', '#C4262E', rough=0.4), root,
                     segments=10, ring_count=8)
    clock = bpy.data.objects.new('jam_dinding', None)
    bpy.context.collection.objects.link(clock); clock.parent = root
    clock.location = (-0.64, 1.90, 2.26); S['clock'] = clock
    prim('cyl', 'badan_jam', (0, 0, 0), (0.20, 0.20, 0.032),
         mat_color('jam_hijau', '#2E6B4F', rough=0.5), clock, rot=(math.radians(90), 0, 0), vertices=40)
    prim('torus', 'rim_jam', (0, -0.034, 0), (1, 1, 1),
         mat_color('rim_jam', '#24543E', rough=0.45), clock, rot=(math.radians(90), 0, 0),
         major_radius=0.192, minor_radius=0.013, major_segments=44, minor_segments=10)
    quad_uv('muka_jam', (0, -0.034, 0), (0.372, 0.372),
            mat_kanvas('jam_mat2', _tex_jam(), rough=0.7, bump=0.01), clock,
            rot=(math.radians(90), 0, 0))
    kaca_jam = prim('cyl', 'kaca_jam', (0, -0.044, 0), (0.182, 0.182, 0.002),
                    mat_glass('kaca_jam_mat', alpha=0.08), clock,
                    rot=(math.radians(90), 0, 0), vertices=40)
    no_shadow(kaca_jam)
    S['clock_hands'] = {}
    for nm, ln, wd, col in (('jam', 0.095, 0.013, '#22262B'), ('menit', 0.145, 0.009, '#22262B'),
                            ('detik', 0.158, 0.0035, '#C4262E')):
        piv = bpy.data.objects.new(f"pivot_jarum_{nm}", None)
        bpy.context.collection.objects.link(piv); piv.parent = clock
        piv.location = (0, -0.040, 0)
        jarum = Tube(f"jarum_{nm}", mat_color(f'jarum_{nm}', col, rough=0.5), piv, outline=None)
        jarum.set([(0, 0, -0.028), (0, 0, ln*0.55), (0, 0, ln)], [wd, wd*0.85, wd*0.25])
        S['clock_hands'][nm] = piv
    prim('sphere', 'pin_jam', (0, -0.046, 0), (0.013,)*3,
         mat_color('pin_jam', '#22262B', rough=0.4), clock, segments=12, ring_count=8)
    # ---- jendela hujan dinding kiri + luar (siluet bangunan 3D + lampu jalan)
    win = bpy.data.objects.new('jendela_hujan', None)
    bpy.context.collection.objects.link(win); win.parent = root; win.location = (-2.68, 0.55, 1.68)
    # bingkai BERONGGA: jamb + palang, kaca hujan transparan di tengah
    for dy in (-0.53, 0.53):
        box3(f"jamb_jendela_{dy}", (0, dy, 0), (0.07, 0.07, 1.38), wood_g, win, bev=0.008)
    for dz in (-0.665, 0.665):
        box3(f"jamb_jendela_z{dz}", (0, 0, dz), (0.07, 1.13, 0.07), wood_g, win, bev=0.008)
    box3('palang_jendela_v', (0.005, 0, 0), (0.045, 0.045, 1.28), wood_g, win, bev=0.006)
    box3('palang_jendela_h', (0.005, 0, 0), (0.045, 1.02, 0.045), wood_g, win, bev=0.006)
    gp = quad_uv('kaca_jendela_hujan', (-0.012, 0, 0), (1.02, 1.28),
                 mat_kanvas('kaca_hujan_mat2', _tex_kaca_hujan(), rough=0.15, bump=0.02,
                            alpha=True), win, rot=(math.radians(90), 0, math.radians(90)))
    no_shadow(gp)
    box3('ambang_jendela', (0.06, 0, -0.72), (0.16, 1.22, 0.045), wood_m, win, bev=0.008)
    prim('sphere', 'knop_jendela', (0.05, 0.07, 0), (0.018,)*3,
         mat_color('knop_jendela', '#8A6A34', rough=0.4, metallic=0.6), win,
         segments=12, ring_count=8)
    # tirai samping tergulung + rel di atas jendela
    rel_win = Tube('rel_tirai_jendela', iron, win, outline=None)
    rel_win.set([(0.11, -0.62, 0.78), (0.11, 0.62, 0.78)], [0.011, 0.011])
    verts, faces, uvs = [], [], []
    for j in range(13):
        v = j / 12; z = 0.76 - v * 1.42
        for i in range(17):
            u = i / 16; y = 0.34 + u * 0.24
            x = 0.10 + 0.035 * math.sin(u * 22) * (0.4 + 0.6 * v)
            verts.append((x, y, z)); uvs.append((u * 1.5, v * 1.8))
    for j in range(12):
        for i in range(16):
            a = j * 17 + i
            faces.append((a, a + 1, a + 18, a + 17))
    tirai_win = mesh_obj('tirai_jendela', verts, faces,
                         mat_tex('tirai_mat', 'tirai_hijau.png', rough=0.95, bump=0.10), win, uvs)
    tirai_win.modifiers.new('tebal', 'SOLIDIFY').thickness = 0.005
    # luar jendela: langit malam + siluet bangunan + jendela menyala + lampu jalan
    quad_uv('langit_malam_luar', (-3.70, 0.55, 1.55), (4.2, 3.1),
            mat_emissive('langit_malam', '#1B2C3E', 0.55), root,
            rot=(math.radians(90), 0, math.radians(90)))
    for i, (y, z, w, h) in enumerate([(-0.75, 0.85, 1.0, 1.9), (0.45, 0.70, 1.15, 1.5),
                                      (1.55, 0.95, 0.9, 2.1)]):
        box3(f"siluet_bangunan_luar_{i}", (-3.38, y, z), (0.34, w, h),
             mat_color('bangunan_malam', '#1B2A38', rough=1, var=0.04), root, bev=0.01)
        for wy in range(3):
            for wz in range(4):
                if (i*3 + wy + wz*2) % 3 == 0:
                    quad_uv(f"jendela_menyala_{i}_{wy}_{wz}",
                            (-3.20, y - w/2 + 0.20 + wy*w/3, z - h/2 + 0.32 + wz*h/4.2),
                            (0.13, 0.18), mat_emissive('jendela_menyala', '#FFC978', 2.4), root,
                            rot=(math.radians(90), 0, math.radians(90)))
    prim('cyl', 'tiang_lampu_jalan', (-3.12, -0.28, 1.05), (0.028, 0.028, 1.05),
         mat_color('tiang_lampu', '#2A3238', rough=0.6, metallic=0.5), root, vertices=12)
    lengan_lampu = Tube('lengan_lampu_jalan', mat_color('tiang_lampu', '#2A3238', rough=0.6),
                        root, outline=None)
    lengan_lampu.set([(-3.12, -0.28, 2.08), (-3.04, -0.20, 2.20), (-2.96, -0.14, 2.22)],
                     [0.016, 0.014, 0.012])
    prim('sphere', 'bola_lampu_jalan', (-2.94, -0.13, 2.16), (0.085,)*3,
         mat_emissive('lampu_jalan', '#FFD9A0', 6), root, segments=20, ring_count=14)
    # hujan: garis tipis 3D di luar jendela, bergerak turun perlahan
    rain = bpy.data.objects.new('hujan_luar', None)
    bpy.context.collection.objects.link(rain); rain.parent = root; S['rain'] = rain
    import random as _r; _r.seed(7)
    rain_m = mat_emissive('hujan_mat', '#AFCBDE', 0.30)
    for i in range(80):
        prim('cyl', f"rintik_hujan_{i}", (-2.86 - _r.random()*0.42, -0.35 + _r.random()*1.9,
                                          _r.random()*3.0), (0.0016, 0.0016, 0.07), rain_m, rain,
             rot=(math.radians(9), 0, 0), vertices=5)
    # ---- tiang infus sisi kaki ranjang utara + kantong + ruang tetes
    iv = bpy.data.objects.new('tiang_infus', None)
    bpy.context.collection.objects.link(iv); iv.parent = root; iv.location = (-1.74, 1.34, 0)
    for a in range(5):
        ang = a * 2 * math.pi / 5 + 0.4
        kaki = Tube(f"kaki_infus_{a}", iron, iv, outline=None)
        kaki.set([(0, 0, 0.10), (0.20*math.cos(ang), 0.20*math.sin(ang), 0.045)],
                 [0.013, 0.011])
        prim('sphere', f"roda_infus_{a}", (0.21*math.cos(ang), 0.21*math.sin(ang), 0.032),
             (0.032,)*3, mat_color('roda_infus', '#2A2E33', rough=0.6), iv,
             segments=14, ring_count=10)
    prim('cyl', 'tiang_infus_batang', (0, 0, 0.95), (0.017, 0.017, 0.88), iron, iv, vertices=14)
    prim('cyl', 'tiang_infus_atas', (0, 0, 1.86), (0.011, 0.011, 0.24), iron, iv, vertices=12)
    prim('sphere', 'knop_infus', (0.035, 0, 1.66), (0.020,)*3,
         mat_color('knop_infus', '#2A2E33', rough=0.5), iv, segments=12, ring_count=8)
    gantung = Tube('gantungan_infus', iron, iv, outline=None)
    gantung.set([(-0.19, 0, 2.06), (-0.17, 0, 2.11), (0, 0, 2.12),
                 (0.17, 0, 2.11), (0.19, 0, 2.06)], [0.008]*5)
    bag = box3('kantong_infus', (0.16, 0, 1.90), (0.145, 0.042, 0.26),
               mat_glass('kantong_infus_mat', alpha=0.36, tint='#DCE9E2'), iv, bev=0.032)
    no_shadow(bag)
    box3('cairan_infus', (0.16, 0, 1.855), (0.128, 0.032, 0.19),
         mat_glass('cairan_infus_mat', alpha=0.55, tint='#BCD8E4'), iv, bev=0.026)
    quad_uv('label_infus', (0.16, -0.023, 1.93), (0.095, 0.115), label_m, iv,
            rot=(math.radians(90), 0, 0))
    prim('cyl', 'port_infus', (0.16, 0, 1.755), (0.011, 0.011, 0.022),
         mat_color('port_infus', '#E8E4DA', rough=0.5), iv, vertices=12)
    prim('cyl', 'ruang_tetes_infus', (0.16, 0, 1.675), (0.015, 0.015, 0.038),
         mat_glass('ruang_tetes_mat', alpha=0.30, tint='#DCE9E2'), iv, vertices=14)
    prim('cyl', 'cairan_tetes_infus', (0.16, 0, 1.655), (0.012, 0.012, 0.020),
         mat_glass('cairan_infus_mat', alpha=0.55, tint='#BCD8E4'), iv, vertices=12)
    tube_iv = Tube('selang_infus', mat_glass('selang_infus_mat', alpha=0.5, tint='#E4EEE8'), iv, outline=None)
    tube_iv.set([(0.16, 0, 1.64), (0.20, -0.03, 1.30), (0.10, -0.10, 1.00),
                 (-0.12, -0.22, 0.80), (-0.30, -0.30, 0.70)], [0.0042]*5)
    # ---- tirai privasi hijau tergulung di rel plafon sisi timur ranjang
    rail = Tube('rel_tirai', iron, root, outline=None)
    rail.set([(1.14, 1.88, 2.42), (1.14, 0.02, 2.42)], [0.014, 0.014])
    for y in (1.82, 0.10):
        gantung_rel = Tube(f"gantung_rel_tirai_{y}", iron, root, outline=None)
        gantung_rel.set([(1.14, y, 2.42), (1.14, y, 2.99)], [0.008, 0.008])
    verts, faces, uvs = [], [], []
    nu, nv = 30, 16
    for j in range(nv + 1):
        v = j / nv; z = 2.40 - v * 1.86
        for i in range(nu + 1):
            u = i / nu; y = 1.30 + u * 0.56
            x = 1.14 + 0.055 * math.sin(u * 30) * (0.45 + 0.55 * v)
            verts.append((x, y, z)); uvs.append((u * 2, v * 1.6))
    for j in range(nv):
        for i in range(nu):
            a = j * (nu + 1) + i
            faces.append((a, a + 1, a + nu + 2, a + nu + 1))
    curtain = mesh_obj('tirai_hijau_fg', verts, faces,
                       mat_tex('tirai_mat', 'tirai_hijau.png', rough=0.95, bump=0.10), root, uvs)
    sol = curtain.modifiers.new('tebal', 'SOLIDIFY'); sol.thickness = 0.006
    for i in range(9):
        prim('torus', f"cincin_tirai_{i}", (1.14, 1.32 + i*0.065, 2.42), (1, 1, 1), iron, root,
             rot=(math.radians(90), 0, 0), major_radius=0.030, minor_radius=0.006,
             major_segments=16, minor_segments=6)
    # ---- bangku panjang + ember gayung + kipas meja + rak dinding
    bench = bpy.data.objects.new('bangku_panjang', None)
    bpy.context.collection.objects.link(bench); bench.parent = root; bench.location = (0.80, 1.74, 0)
    for i, dy in enumerate((-0.13, 0.0, 0.13)):  # dudukan slat berongga
        box3(f"dudukan_bangku_{i}", (0, dy, 0.46), (1.45, 0.105, 0.04), wood_m, bench, bev=0.008)
    for sx in (-0.68, 0.68):
        box3(f"tiang_sandaran_bangku_{sx}", (sx, 0.20, 0.50), (0.05, 0.05, 1.0), wood_g, bench, bev=0.008)
        box3(f"kaki_bangku_{sx}", (sx, 0, 0.22), (0.06, 0.36, 0.44), wood_g, bench, bev=0.008)
        box3(f"sandaran_tangan_bangku_{sx}", (sx, 0.0, 0.66), (0.055, 0.44, 0.035), wood_m, bench, bev=0.008)
        box3(f"penopang_tangan_bangku_{sx}", (sx, -0.16, 0.56), (0.04, 0.04, 0.20), wood_g, bench, bev=0.006)
    for z in (0.72, 0.92):  # sandaran slat, bukan slab plywood
        box3(f"sandaran_bangku_{z}", (0, 0.205, z), (1.45, 0.04, 0.13), wood_m, bench,
             rot=(math.radians(-7), 0, 0), bev=0.008)
    box3('stretcher_bangku', (0, 0, 0.14), (1.30, 0.04, 0.05), wood_g, bench, bev=0.006)
    bucket = bpy.data.objects.new('ember_gayung', None)
    bpy.context.collection.objects.link(bucket); bucket.parent = root; bucket.location = (0.92, 0.02, 0)
    ember_m = mat_color('ember_biru', '#2E6B9E', rough=0.5, var=0.06)
    lathe('ember', profile_smooth([(0.001, 0.004), (0.125, 0.004), (0.148, 0.05),
                                   (0.178, 0.28), (0.184, 0.325)], 14),
          ember_m, bucket, sides=32)
    prim('torus', 'rim_ember', (0, 0, 0.328), (1, 1, 0.6), ember_m, bucket,
         major_radius=0.182, minor_radius=0.009, major_segments=36, minor_segments=8)
    prim('torus', 'ring_alas_ember', (0, 0, 0.018), (1, 1, 0.6),
         mat_color('ember_gelap', '#245A84', rough=0.55), bucket,
         major_radius=0.132, minor_radius=0.008, major_segments=32, minor_segments=8)
    prim('cyl', 'air_ember', (0, 0, 0.265), (0.166, 0.166, 0.007),
         mat_glass('air_ember_mat', alpha=0.62, tint='#8FB8CC'), bucket, vertices=30)
    gagang_ember = Tube('gagang_ember', mat_color('gagang_ember', '#3A4048', rough=0.45, metallic=0.5),
                        bucket, outline=None)
    gagang_ember.set([(-0.18, 0, 0.31), (-0.20, -0.06, 0.44), (-0.10, -0.14, 0.50),
                      (0.08, -0.16, 0.48), (0.18, -0.05, 0.36)], [0.006]*5)
    gayung_m = mat_color('gayung_merah', '#C0392B', rough=0.5, var=0.05)
    gayung = lathe('gayung', profile_smooth([(0.001, 0), (0.052, 0), (0.068, 0.028),
                                             (0.074, 0.088)], 10), gayung_m, bucket, sides=26)
    gayung.location = (0.055, 0.045, 0.235); gayung.rotation_euler = (math.radians(16), math.radians(-10), 0)
    prim('cyl', 'air_gayung', (0.045, 0.032, 0.305), (0.062, 0.062, 0.006),
         mat_glass('air_ember_mat', alpha=0.62, tint='#8FB8CC'), bucket,
         rot=(math.radians(16), math.radians(-10), 0), vertices=24)
    S['bucket'] = bucket
    gh = Tube('gagang_gayung', gayung_m, bucket, outline=None)
    gh.set([(0.105, 0.075, 0.30), (0.185, 0.115, 0.40), (0.235, 0.135, 0.47)], [0.0105]*3)
    prim('torus', 'lubang_gagang_gayung', (0.245, 0.140, 0.485), (1, 1, 1), gayung_m, bucket,
         rot=(0, math.radians(55), 0), major_radius=0.016, minor_radius=0.006,
         major_segments=16, minor_segments=8)
    fan = bpy.data.objects.new('kipas_meja', None)
    bpy.context.collection.objects.link(fan); fan.parent = root; fan.location = (1.54, 1.66, 0)
    kipas_m = mat_color('kipas_mat', '#D8D2C2', rough=0.5, var=0.05)
    prim('cyl', 'alas_kipas', (0, 0, 0.022), (0.175, 0.175, 0.022), kipas_m, fan, vertices=28)
    prim('cyl', 'tiang_kipas', (0, 0, 0.56), (0.024, 0.024, 0.53), kipas_m, fan, vertices=16)
    prim('sphere', 'sendi_kipas', (0, 0.02, 1.10), (0.045,)*3, kipas_m, fan,
         segments=16, ring_count=12)
    prim('cyl', 'motor_kipas', (0, 0.075, 1.18), (0.078, 0.078, 0.105), kipas_m, fan,
         rot=(math.radians(90), 0, 0), vertices=24)
    prim('cyl', 'tutup_motor_kipas', (0, 0.185, 1.18), (0.058, 0.058, 0.02), kipas_m, fan,
         rot=(math.radians(90), 0, 0), vertices=20)
    blades = bpy.data.objects.new('baling_kipas', None)
    bpy.context.collection.objects.link(blades); blades.parent = fan
    blades.location = (0, -0.055, 1.18); S['fan_blades'] = blades
    for i in range(3):
        b = prim('sphere', f"baling_{i}", (0, 0, 0), (0.078, 0.011, 0.132),
                 mat_color('baling_mat', '#9AA4AC', rough=0.38), blades, segments=20, ring_count=14)
        b.location = (0.132*math.cos(i*2.094), 0, 0.132*math.sin(i*2.094))
        b.rotation_euler = (math.radians(30), -i*2.094, 0)
    prim('sphere', 'hub_kipas', (0, -0.075, 1.18), (0.046, 0.040, 0.046), kipas_m, fan,
         segments=18, ring_count=12)
    sangkar_m = mat_color('kerangka_kipas', '#8A9299', rough=0.4, metallic=0.6)
    for r in (0.262, 0.20, 0.135, 0.07):
        prim('torus', f"kerangka_kipas_{r}", (0, -0.125, 1.18), (1, 1, 1), sangkar_m, fan,
             rot=(math.radians(90), 0, 0), major_radius=r, minor_radius=0.0035,
             major_segments=40, minor_segments=6)
    prim('torus', 'kerangka_kipas_belakang', (0, -0.015, 1.18), (1, 1, 1), sangkar_m, fan,
         rot=(math.radians(90), 0, 0), major_radius=0.262, minor_radius=0.004,
         major_segments=40, minor_segments=6)
    for i in range(10):
        a = i * math.pi / 5
        jari = Tube(f"jari_sangkar_kipas_{i}", sangkar_m, fan, outline=None)
        jari.set([(0, -0.125, 1.18), (0.262*math.cos(a), -0.125, 1.18 + 0.262*math.sin(a))],
                 [0.0028, 0.0028])
    prim('cyl', 'badge_kipas', (0, -0.132, 1.18), (0.038, 0.038, 0.008),
         mat_color('badge_kipas', '#2FA39A', rough=0.45), fan,
         rot=(math.radians(90), 0, 0), vertices=20)
    # rak dinding di bawah poster cuci + kotak obat berlabel
    rak = bpy.data.objects.new('rak_dinding', None)
    bpy.context.collection.objects.link(rak); rak.parent = root; rak.location = (-1.42, 1.87, 1.40)
    box3('papan_rak_dinding', (0, 0, 0), (1.06, 0.24, 0.035), wood_m, rak, bev=0.007)
    for sx in (-0.44, 0.44):
        box3(f"bracket_rak_{sx}", (sx, 0.055, -0.085), (0.035, 0.035, 0.20), wood_dark, rak,
             rot=(math.radians(38), 0, 0), bev=0.005)
    for i, col in enumerate(['#E8E4DA', '#2FA39A', '#C0392B', '#E3B93E']):
        bx = -0.39 + i*0.26
        box3(f"kotak_obat_{i}", (bx, 0, 0.122), (0.205, 0.175, 0.21),
             mat_color(f'kotak_{i}', col, rough=0.8, var=0.05), rak, bev=0.010)
        box3(f"flap_kotak_obat_{i}", (bx, -0.089, 0.205), (0.19, 0.006, 0.035),
             mat_color(f'flap_kotak_{i}', col, rough=0.85, var=0.12), rak, bev=0.003)
        quad_uv(f"label_kotak_{i}", (bx, -0.0905, 0.115), (0.135, 0.135), label_m, rak,
                rot=(math.radians(90), 0, 0))
    # tensimeter di atas bangku timur: kotak, dial berangka, manset, bola pompa
    tens = bpy.data.objects.new('tensimeter', None)
    bpy.context.collection.objects.link(tens); tens.parent = root; tens.location = (-2.16, 0.64, 0.74)
    tens.rotation_euler = (0, 0, math.radians(18))
    box3('kotak_tensi', (0, 0, 0.038), (0.32, 0.23, 0.075),
         mat_color('tensi_mat', '#2A2E33', rough=0.5, var=0.05), tens, bev=0.014)
    box3('tutup_tensi', (0, 0.01, 0.082), (0.30, 0.21, 0.018),
         mat_color('tutup_tensi', '#363C44', rough=0.5), tens, bev=0.008)
    prim('cyl', 'rumah_dial_tensi', (-0.075, -0.045, 0.135), (0.062, 0.062, 0.026),
         mat_color('rumah_dial', '#1E2228', rough=0.45), tens,
         rot=(math.radians(62), 0, 0), vertices=28)
    quad_uv('dial_tensi', (-0.075, -0.068, 0.148), (0.112, 0.112),
            mat_kanvas('dial_tensi_mat', _tex_dial_tensi(), rough=0.55, bump=0.01), tens,
            rot=(math.radians(62), 0, 0))
    box3('manset_tensi', (0.085, 0.015, 0.115), (0.15, 0.17, 0.045),
         mat_color('manset', '#3E5A7A', rough=0.88, var=0.06), tens,
         rot=(0, 0, math.radians(-8)), bev=0.016)
    box3('strap_manset_tensi', (0.085, -0.055, 0.132), (0.15, 0.035, 0.012),
         mat_color('strap_manset', '#2E4460', rough=0.9), tens, bev=0.004)
    prim('sphere', 'bola_pompa_tensi', (0.185, -0.085, 0.045), (0.042, 0.055, 0.038),
         mat_color('bola_pompa', '#22262B', rough=0.55), tens, segments=18, ring_count=12)
    selang_tensi = Tube('selang_tensi', mat_color('selang_tensi', '#22262B', rough=0.6),
                        tens, outline=None)
    selang_tensi.set([(-0.04, -0.03, 0.10), (0.05, -0.10, 0.06), (0.15, -0.10, 0.05)],
                     [0.006]*3)
    # ---- neon plafon + lampu nyata
    box3('rumah_neon', (-0.1, 0.55, 2.95), (1.52, 0.28, 0.07),
         mat_color('rumah_neon', '#D8D8D2', rough=0.6), root, bev=0.012)
    neon_tube = prim('cyl', 'tabung_neon', (-0.1, 0.55, 2.905), (0.026, 0.026, 0.68),
                     mat_emissive('neon_4000k', '#FFF3DC', 5.0), root,
                     rot=(0, math.radians(90), 0), vertices=18)
    no_shadow(neon_tube)
    for sx in (-0.72, 0.72):
        prim('cyl', f"ujung_neon_{sx}", (-0.1 + sx, 0.55, 2.905), (0.032, 0.032, 0.035),
             mat_color('ujung_neon', '#9AA0A4', rough=0.5), root,
             rot=(0, math.radians(90), 0), vertices=14)
        gantung_neon = Tube(f"gantung_neon_{sx}", iron, root, outline=None)
        gantung_neon.set([(-0.1 + sx*0.8, 0.55, 2.98), (-0.1 + sx*0.8, 0.55, 3.0)],
                         [0.007, 0.007])
    S['neon'] = add_light('lampu_neon_4000k', 'AREA', (-0.1, 0.55, 2.86), 150, '#FFF0D8', size=1.35)
    aim_light(S['neon'], (-0.1, 0.45, 0))
    S['petro_light'] = add_light('lampu_petromak_2700k', 'POINT', (-1.74, 0.65, 1.00), 55, '#FFB45A', size=0.09)
    S['window_light'] = add_light('lampu_jendela_hujan', 'AREA', (-2.48, 0.55, 1.85), 45, '#9DB8CC', size=1.1)
    aim_light(S['window_light'], (0.2, 0.3, 0.9))
    S['rim'] = add_light('lampu_rim_hangat', 'SPOT', (1.9, 1.75, 2.45), 180, '#FFD9A8', size=0.25)
    S['rim'].data.spot_size = math.radians(55); S['rim'].data.spot_blend = 0.65
    aim_light(S['rim'], (-0.25, 0.25, 1.15))
    S['fill'] = add_light('lampu_isi_lembut', 'POINT', (1.5, -1.7, 1.9), 34, '#FFE4C4', size=0.5, shadow=False)
    S['cab_light'] = add_light('lampu_lemari_obat', 'POINT', (-2.28, 1.15, 1.45), 7,
                               '#FFE9C9', size=0.12, shadow=False)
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
        # mundur + target ke barat: kepala Darto utuh, wajah Rani+buku terbaca kiri
        tgt = (tgt[0] - 0.10, tgt[1] - 0.04, tgt[2] - 0.16)
        pos = tuple(t + (p - t) * 3.30 for p, t in zip(pos, tgt))
        pos = (pos[0] + 0.28, pos[1], pos[2])  # paralaks: Darto geser kanan thd Rani
    else:
        # mundur: jam/poster utuh atas, meja+petromak masuk kiri, Rani bebas
        tgt = (tgt[0] + 0.02, tgt[1], tgt[2] - 0.10)
        pos = tuple(t + (p - t) * 1.62 for p, t in zip(pos, tgt))
    aim_camera(cam, pos, tgt, fov + (5 if which == 's22' else 11), roll,
               fstop=3.2 if which == 's22' else 4.0)

class Bench:
    """Keluarga B + Darto/Rani + ACT-CUP. pose(F) deterministik per frame rencana."""
    def __init__(self):
        self.set = build_set_b()
        self.darto = Character('darto')
        self.darto.root.location = (-0.34, 0.54, 0)
        self.darto.root.rotation_euler = (0, 0, math.radians(180))
        self.rani = Character('rani')
        self.rani.root.location = (-0.90, 1.42, 0)
        self.rani.root.rotation_euler = (0, 0, math.radians(167))
        self.cup = make_cup('gelas_hero', self.darto.root, scale=1.12)
        # tumpahan air di selimut kaki ranjang (lokal Darto)
        self.spill = prim('cyl', 'tumpahan_air', (-0.32, 0.04, 0.533), (0.001, 0.001, 0.004),
                          mat_glass('tumpahan_mat', alpha=0.35, tint='#B9DCEC'),
                          self.darto.root, vertices=28)
        no_shadow(self.spill)
        self.book = make_book(self.rani.root, (0.10, 0.35, 0.90),
                              rot=(math.radians(-52), 0, math.radians(-5)), scale=1.0)
        self.socket_name = 'cup.wrap_R'
    def cup_local(self, F):
        """Posisi pusat gelas lokal Darto + tilt (rad, rotasi X lokal)."""
        if F < 2094:
            return Vector((0.36, -0.02, 0.556)), 0.0
        if F <= 2180:
            pos = track(F, [(2094, (0.36, -0.02, 0.556)), (2106, (0.35, 0.04, 0.72)),
                            (2124, (0.24, 0.20, 0.90)), (2138, (0.04, 0.34, 0.98)),
                            (2144, (0.0, 0.385, 1.01)), (2170, (0.0, 0.385, 1.01)),
                            (2180, (-0.14, 0.30, 0.95))])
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
        pos = Vector((-0.14 - 0.18 * t, 0.30 - 0.26 * t, 0.95 - 0.41 * fall))
        if F > 2191: pos.z = 0.540 + 0.006 * math.sin((F - 2191) * 1.8) * math.exp(-(F - 2191) / 4)
        return pos, -0.15 - 1.25 * smoothstep(t)
    def pose(self, F):
        H = self.darto.H
        cup_pos, cup_tilt = self.cup_local(F)
        self.cup['grp'].location = cup_pos
        self.cup['grp'].rotation_euler = (cup_tilt, 0, math.radians(
            track(F, [(2180, 0), (2192, 78), (2202, 82)]) if F > 2180 else 0))
        # riak air saat kejang
        ripple = 1 + (0.05 * math.sin((F - 2146) / 30.0 * 2 * math.pi * 4) if 2146 <= F <= 2172 else 0)
        self.cup['water'].scale = (0.0375 * ripple, 0.0375 / ripple, 0.036)
        self.cup['water'].rotation_euler = (0.05 * math.sin((F - 2146) / 30.0 * 2 * math.pi * 4) if 2146 <= F <= 2172 else 0, 0, 0)
        spill_s = 0.001 + 0.13 * smoothstep((F - 2182) / 16)
        self.spill.scale = (spill_s, spill_s * 0.72, 0.004)
        # --- Darto duduk tepi ranjang
        grip_off = Vector((0.070, -0.012, 0.0))
        if F < 2084:
            wrist_r = track(F, [(2076, (0.28, 0.32, 0.575)), (2082, (0.30, 0.24, 0.585)),
                                (2084, (0.33, 0.12, 0.585))])
            gesture_r = 'rileks'
        elif F < 2094:
            wrist_r = track(F, [(2084, (0.33, 0.12, 0.585)), (2092, (0.455, -0.025, 0.565)),
                                (2094, tuple(cup_pos + grip_off))])
            gesture_r = 'terbuka'
        elif F <= 2176:
            wrist_r = tuple(cup_pos + grip_off)
            gesture_r = 'genggam' if F < 2172 else 'terbuka'
        else:
            wrist_r = track(F, [(2176, tuple(Vector((-0.14, 0.30, 0.95)) + grip_off)),
                                (2186, (0.05, 0.34, 0.97)), (2202, (0.20, 0.30, 0.91))])
            gesture_r = 'terbuka' if F < 2188 else 'kepal'
        expr = ('lelah' if F < 2084 else 'gelisah' if F < 2100 else 'serius' if F < 2146
                else 'ngeri' if F < 2186 else 'pasrah')
        if F in (2090, 2091, 2092, 2127, 2128, 2129): expr = 'kedip'
        head_shake = 1.1 * math.sin((F - 2146) / 30.0 * 2 * math.pi * 5) if 2146 <= F <= 2170 else 0
        self.darto.pose(dict(
            hip_z=0.55, seated=1.0, seat_z=0.485, seat_front_y=0.20,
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
            wrist_l=(-0.36, 0.04, 0.535), gesture_l='datar',
            finger_l=(0.05, 1, -0.18), palm_l=(0.1, 0.1, -1),
            ankle_r=(0.27*H, 0.88*H, 0.10*H), ankle_l=(-0.29*H, 0.84*H, 0.10*H),
            foot_yaw_r=6, foot_yaw_l=-8, expr=expr))
        # --- Rani berdiri sisi seberang, buku register, tanpa tangan dekat wajah
        step_back = 0.10 * smoothstep((F - 2172) / 12)
        self.rani.root.location = (-0.90 + step_back * 0.3, 1.42 + step_back, 0)
        r_expr = 'peduli' if F < 2146 else 'gelisah' if F < 2186 else 'peduli'
        if F in (2111, 2112, 2113): r_expr = 'kedip'
        wrist_r_rani = track(F, [(2076, (0.28, 0.34, 0.94)), (2146, (0.28, 0.34, 0.94)),
                                 (2158, (0.23, 0.31, 1.08)), (2202, (0.25, 0.32, 1.02))])
        self.rani.pose(dict(
            lean=4, torso_yaw=6, breath=F / 30 * 0.25,
            head_yaw=14, head_pitch=-7,
            wrist_r=wrist_r_rani, gesture_r='datar' if F < 2146 else 'terbuka',
            finger_r=(0.1, 1, 0.15), palm_r=(0, 0.25, -1) if F < 2146 else (-0.4, -0.8, 0.2),
            wrist_l=(-0.12, 0.36, 0.90), gesture_l='datar',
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
        flame.scale = (0.024 * (2 - fs) * 0.92, 0.024 * 0.92, 0.046 * fs)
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
            bands['dekat' if d < 4.3 else 'tengah' if d < 5.8 else 'jauh'] += 1  # kamera bench dilonggarkan audit benda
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
