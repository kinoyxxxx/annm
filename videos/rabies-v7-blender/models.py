#!/usr/bin/env python3
"""
models.py — Builder model 3D Rabies V7 (Blender bpy, Eevee, clay/PBR sederhana).

API (impor dari tahap 2 di dalam Blender):
  build_dog(pose="stand"|"leap_bite", location=(0,0,0), rotation_z=0,
            scale=1.0, name="Dog") -> bpy.types.Object (empty root,
            semua bagian ter-parent; gerakkan root untuk animasi)
  build_virus(location, rotation=(0,0,0) radian Euler, scale=1.0,
              name="Virus") -> root empty; inti magenta emissive di
              root["core_material"] (nama material) untuk animasi denyut,
              atau panggil set_virus_pulse(root, frame_start, frame_end,
              period=30) untuk keyframe emission strength berdenyut.
  build_brain(location, rotation, scale, name="Brain") -> root empty
              (dua hemisfer + serebelum + batang otak menonjol di bawah).

Konvensi: anjing menghadap +X, virus ujung peluru ke +Z (pangkal rata -Z),
otak batang otak turun ke -Z. Satuan meter-ish; skala bebas diubah root.
Material dibuat sekali dan dipakai ulang (nama V7_*).
"""
import math
import random

import bpy
from mathutils import Vector

# ---------------------------------------------------------------- material
_MATS = {}


def _srgb(hexstr):
    h = hexstr.lstrip("#")
    rgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
                 for c in rgb) + (1.0,)


def mat(name, color, roughness=0.55, metallic=0.0, emission=None,
        emission_strength=1.0, alpha=1.0):
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = _srgb(color)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if emission:
        bsdf.inputs["Emission Color"].default_value = _srgb(emission)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    if alpha < 1.0:
        bsdf.inputs["Alpha"].default_value = alpha
        if bpy.app.version >= (4, 2, 0):
            try:
                m.surface_render_method = "DITHERED"
                m.use_transparent_shadow = True
            except Exception:
                pass
        else:
            m.blend_method = "BLEND"
            m.shadow_method = "CLIP"
    _MATS[name] = m
    return m


def _finish(obj, material, parent, smooth=True):
    if material:
        obj.data.materials.append(material)
    if smooth and obj.type == "MESH":
        for p in obj.data.polygons:
            p.use_smooth = True
    if parent:
        obj.parent = parent
    return obj


def _root(name, location, rotation, scale):
    bpy.ops.object.empty_add(type="PLAIN_AXES", location=location)
    root = bpy.context.active_object
    root.name = name
    root.rotation_euler = rotation
    root.scale = (scale, scale, scale)
    root.empty_display_size = 0.1
    return root


def ellipsoid(name, loc, scale, material, parent, segments=32):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=24,
                                         radius=1.0, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    return _finish(o, material, parent)


def tube(name, p1, p2, r1, r2, material, parent, vertices=20):
    """Kerucut terpotong dari p1 (jari-jari r1) ke p2 (r2)."""
    p1, p2 = Vector(p1), Vector(p2)
    d = p2 - p1
    bpy.ops.mesh.primitive_cone_add(vertices=vertices, radius1=r1, radius2=r2,
                                    depth=d.length, location=(p1 + p2) / 2)
    o = bpy.context.active_object
    o.name = name
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    return _finish(o, material, parent)


def cone(name, loc, radius, depth, material, parent, rotation=(0, 0, 0),
         scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=radius, radius2=0.0,
                                    depth=depth, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.rotation_euler = rotation
    o.scale = scale
    return _finish(o, material, parent)


# ---------------------------------------------------------------- anjing
def build_dog(pose="stand", location=(0, 0, 0), rotation_z=0.0, scale=1.0,
              name="Dog"):
    """Anjing stylized clay #4A3B32, mata kuning redup menyala, 4 kaki jelas.
    pose 'stand' berdiri; 'leap_bite' melompat menggigit (mulut terbuka,
    gigi terlihat, kaki depan meraih, kaki belakang menendang)."""
    fur = mat("V7_DogFur", "#4A3B32", roughness=0.72)
    fur_dark = mat("V7_DogDark", "#33271F", roughness=0.78)
    fur_light = mat("V7_DogBelly", "#6B5648", roughness=0.75)
    nose_m = mat("V7_DogNose", "#17110E", roughness=0.35)
    eye_m = mat("V7_DogEye", "#3A2A10", roughness=0.25,
                emission="#FFC93C", emission_strength=0.55)
    tooth_m = mat("V7_Tooth", "#F2EDE2", roughness=0.3)
    mouth_m = mat("V7_Mouth", "#5E2430", roughness=0.6)

    root = _root(name, location, (0, 0, rotation_z), scale)
    leap = pose == "leap_bite"
    # kemiringan badan saat melompat: semua titik dirotasi di sumbu Y lokal
    pitch = math.radians(-16) if leap else 0.0
    lift = 0.30 if leap else 0.0

    def P(x, y, z):
        c, s = math.cos(pitch), math.sin(pitch)
        return (x * c - (z - 0.42) * s, y, 0.42 + x * s + (z - 0.42) * c + lift)

    # tubuh ramping + dada + leher
    body = ellipsoid(name + "_Body", P(0, 0, 0.44), (0.40, 0.155, 0.165), fur, root)
    body.rotation_euler = (0, -pitch, 0)
    chest = ellipsoid(name + "_Chest", P(0.27, 0, 0.45), (0.20, 0.16, 0.175), fur, root)
    chest.rotation_euler = (0, -pitch, 0)
    belly = ellipsoid(name + "_Belly", P(-0.02, 0, 0.37), (0.34, 0.14, 0.125), fur, root)
    belly.rotation_euler = (0, -pitch, 0)
    tube(name + "_Neck", P(0.36, 0, 0.50), P(0.52, 0, 0.60), 0.115, 0.095, fur, root)

    # kepala bermoncong
    head = ellipsoid(name + "_Head", P(0.58, 0, 0.63), (0.17, 0.135, 0.14), fur, root)
    head.rotation_euler = (0, -pitch, 0)
    tube(name + "_Muzzle", P(0.66, 0, 0.60), P(0.845, 0, 0.578), 0.088, 0.058, fur_dark, root)
    ellipsoid(name + "_Nose", P(0.86, 0, 0.588), (0.035, 0.042, 0.032), nose_m, root)
    jaw_drop = 0.075 if leap else 0.012
    tube(name + "_Jaw", P(0.64, 0, 0.545), P(0.84, 0, 0.545 - jaw_drop),
         0.055, 0.034, fur_dark, root)
    if leap:
        ellipsoid(name + "_MouthIn", P(0.76, 0, 0.545), (0.10, 0.045, 0.030), mouth_m, root)
        for i, tx in enumerate((0.80, 0.845)):
            for sgn in (-1, 1):
                cone(name + f"_FangU{i}{sgn}", P(tx, sgn * 0.032, 0.525),
                     0.011, 0.045, tooth_m, root, rotation=(math.pi, 0, 0))
                cone(name + f"_FangL{i}{sgn}", P(tx - 0.02, sgn * 0.028, 0.50),
                     0.009, 0.034, tooth_m, root)
    # telinga runcing
    for sgn in (-1, 1):
        ear = cone(name + f"_Ear{sgn}", P(0.52, sgn * 0.085, 0.79), 0.056, 0.175,
                   fur_dark, root,
                   rotation=(sgn * math.radians(14), math.radians(-10) - pitch, 0),
                   scale=(1.0, 0.45, 1.0))
    # mata kuning menyala redup
    for sgn in (-1, 1):
        ellipsoid(name + f"_Eye{sgn}", P(0.685, sgn * 0.082, 0.665),
                  (0.026, 0.020, 0.026), eye_m, root, segments=20)

    # 4 kaki: paha/betis dua segmen + paw oval
    if leap:
        legs = {  # (pangkal, lutut, pergelangan) kaki depan meraih, belakang menendang
            "FL": ((0.30, 0.10, 0.40), (0.48, 0.11, 0.30), (0.66, 0.11, 0.34)),
            "FR": ((0.30, -0.10, 0.40), (0.44, -0.11, 0.24), (0.60, -0.11, 0.24)),
            "BL": ((-0.30, 0.10, 0.42), (-0.50, 0.11, 0.30), (-0.70, 0.11, 0.38)),
            "BR": ((-0.30, -0.10, 0.42), (-0.46, -0.11, 0.24), (-0.64, -0.11, 0.26)),
        }
    else:
        legs = {
            "FL": ((0.29, 0.10, 0.40), (0.30, 0.105, 0.20), (0.30, 0.105, 0.045)),
            "FR": ((0.29, -0.10, 0.40), (0.27, -0.105, 0.20), (0.26, -0.105, 0.045)),
            "BL": ((-0.30, 0.10, 0.42), (-0.36, 0.11, 0.22), (-0.31, 0.11, 0.045)),
            "BR": ((-0.30, -0.10, 0.42), (-0.33, -0.11, 0.22), (-0.28, -0.11, 0.045)),
        }
    for lname, (hip, knee, ankle) in legs.items():
        hind = lname.startswith("B")
        tube(name + f"_Leg{lname}U", P(*hip), P(*knee),
             0.062 if hind else 0.048, 0.034, fur, root)
        tube(name + f"_Leg{lname}L", P(*knee), P(*ankle), 0.032, 0.024, fur, root)
        paw = ellipsoid(name + f"_Paw{lname}",
                        P(ankle[0] + 0.035, ankle[1], ankle[2] - 0.012),
                        (0.062, 0.034, 0.026), fur_dark, root, segments=20)
        paw.rotation_euler = (0, -pitch, 0)

    # ekor melengkung ke atas (kurva bezier ber-bevel)
    bpy.ops.curve.primitive_bezier_curve_add(location=(0, 0, 0))
    tail = bpy.context.active_object
    tail.name = name + "_Tail"
    sp = tail.data.splines[0]
    sp.bezier_points[0].co = P(-0.38, 0, 0.52)
    sp.bezier_points[0].handle_right = P(-0.52, 0, 0.58)
    sp.bezier_points[1].co = P(-0.60, 0, 0.78) if not leap else P(-0.66, 0, 0.66)
    sp.bezier_points[1].handle_left = P(-0.58, 0, 0.62)
    tail.data.bevel_depth = 0.028
    tail.data.bevel_resolution = 3
    tail.data.materials.append(fur_dark)
    tail.parent = root
    return root


# ---------------------------------------------------------------- virus
# profil peluru: (jari-jari, z) pangkal rata di -0.5, ujung membulat +0.5
# rasio cetak biru: panjang 0.18 m diameter 0.075 m (2.4:1); model dibangun
# panjang ~1.01 unit -> scale=0.18 memberi ukuran nyata 0.18x0.075 m
_VIRUS_PROFILE = [(0.0, -0.50), (0.16, -0.50), (0.196, -0.475), (0.208, -0.42),
                  (0.208, -0.10), (0.204, 0.08), (0.188, 0.24), (0.156, 0.36),
                  (0.108, 0.45), (0.048, 0.495), (0.0, 0.51)]


def _profile_radius(z):
    prof = _VIRUS_PROFILE
    for (r1, z1), (r2, z2) in zip(prof, prof[1:]):
        if z1 <= z <= z2 and z2 > z1:
            return r1 + (r2 - r1) * (z - z1) / (z2 - z1)
    return 0.0


def build_virus(location=(0, 0, 0), rotation=(0, 0, 0), scale=1.0,
                name="Virus", spikes=48):
    """Virus rabies bullet-shaped: selubung ungu gelap #3B185F semi-transparan,
    48 paku glikoprotein (cone+knob), inti magenta #FF2A6D emisi 4.5.
    Ukuran nyata cetak biru 0.18x0.075 m = scale 0.18."""
    shell_m = mat("V7_VirusShell", "#3B185F", roughness=0.32, alpha=0.93,
                  emission="#2A0E45", emission_strength=0.35)
    spike_m = mat("V7_VirusSpike", "#7A3FA3", roughness=0.4,
                  emission="#4A1E70", emission_strength=0.5)
    core_m = bpy.data.materials.new(name + "_CoreMat")
    core_m.use_nodes = True
    bsdf = core_m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = _srgb("#FF2A6D")
    bsdf.inputs["Emission Color"].default_value = _srgb("#FF2A6D")
    bsdf.inputs["Emission Strength"].default_value = 4.5  # cetak biru
    bsdf.inputs["Roughness"].default_value = 0.4

    root = _root(name, location, rotation, scale)
    root["core_material"] = core_m.name

    # selubung: lathe manual profil peluru
    seg = 48
    verts, faces = [], []
    for r, z in _VIRUS_PROFILE:
        for i in range(seg):
            a = 2 * math.pi * i / seg
            verts.append((r * math.cos(a), r * math.sin(a), z))
    rows = len(_VIRUS_PROFILE)
    for j in range(rows - 1):
        for i in range(seg):
            a = j * seg + i
            b = j * seg + (i + 1) % seg
            faces.append((a, b, b + seg, a + seg))
    mesh = bpy.data.meshes.new(name + "_ShellMesh")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    shell = bpy.data.objects.new(name + "_Shell", mesh)
    bpy.context.collection.objects.link(shell)
    _finish(shell, shell_m, root)

    # inti magenta: kapsul di dalam selubung
    core = ellipsoid(name + "_Core", (0, 0, -0.02), (0.105, 0.105, 0.34),
                     core_m, root)
    # paku glikoprotein tersebar (golden angle), tidak di pangkal rata
    rng = random.Random(42)
    for i in range(spikes):
        t = (i + 0.5) / spikes
        z = -0.44 + t * 0.90
        r = _profile_radius(z)
        if r < 0.03:
            continue
        a = i * 2.39996 + rng.uniform(-0.15, 0.15)
        base = Vector((r * math.cos(a), r * math.sin(a), z))
        # normal pendekatan: radial + kemiringan profil
        dr = (_profile_radius(z + 0.02) - _profile_radius(z - 0.02)) / 0.04
        n = Vector((math.cos(a), math.sin(a), -dr)).normalized()
        tip = base + n * 0.075
        tube(name + f"_Spike{i}", base, tip, 0.016, 0.007, spike_m, root,
             vertices=8)
        ellipsoid(name + f"_Knob{i}", tip + n * 0.012, (0.017, 0.017, 0.017),
                  spike_m, root, segments=12)
    return root


def set_virus_pulse(root, frame_start=1, frame_end=90, period=30,
                    low=3.2, high=5.8):  # berdenyut mengelilingi 4.5
    """Keyframe denyut emission inti magenta (siap animasi tahap 2)."""
    m = bpy.data.materials[root["core_material"]]
    sock = m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    f = frame_start
    up = True
    while f <= frame_end:
        sock.default_value = high if up else low
        sock.keyframe_insert("default_value", frame=f)
        up = not up
        f += period // 2
    return m


# ---------------------------------------------------------------- otak
def _brain_material():
    if "V7_BrainClay" in _MATS:
        return _MATS["V7_BrainClay"]
    m = bpy.data.materials.new("V7_BrainClay")
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.5
    tex = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 2.2
    noise.inputs["Detail"].default_value = 4.0
    noise.inputs["Roughness"].default_value = 0.7
    # sulkus #281629 dari AO: gelap hanya di cekungan nyata, selaras geometri
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = 0.42
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.45
    ramp.color_ramp.elements[0].color = _srgb("#281629")   # sulkus cekung (cetak biru)
    ramp.color_ramp.elements[1].position = 0.88
    ramp.color_ramp.elements[1].color = _srgb("#D89A84")   # girus clay
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.5
    bump.inputs["Distance"].default_value = 0.025
    nt.links.new(tex.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(ao.outputs["AO"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    _MATS["V7_BrainClay"] = m
    return m


def _sulci_displacement(obj, strength=0.035, scale=0.55):
    """Displacement noise prosedural -> alur sulkus cekung nyata di geometri."""
    sub = obj.modifiers.new("Subdiv", "SUBSURF")
    sub.levels = 2
    sub.render_levels = 3
    tex = bpy.data.textures.new(obj.name + "_SulciTex", type="MUSGRAVE")
    tex.musgrave_type = "RIDGED_MULTIFRACTAL"
    tex.noise_scale = scale
    tex.noise_intensity = 1.0
    tex.octaves = 3.0
    disp = obj.modifiers.new("Sulci", "DISPLACE")
    disp.texture = tex
    disp.strength = strength
    disp.mid_level = 0.5


def build_brain(location=(0, 0, 0), rotation=(0, 0, 0), scale=1.0,
                name="Brain"):
    """Otak clay: dua hemisfer menyatu, sulkus cekung (displacement+bump,
    bukan coretan), serebelum, batang otak menonjol jelas di bawah."""
    clay = _brain_material()
    stem_m = mat("V7_BrainStem", "#B96A5E", roughness=0.52)
    root = _root(name, location, rotation, scale)

    for sgn in (-1, 1):
        hemi = ellipsoid(name + f"_Hemi{sgn}", (0, sgn * 0.19, 0.10),
                         (0.56, 0.30, 0.37), clay, root, segments=40)
        _sulci_displacement(hemi, strength=0.032, scale=0.16)
    # serebelum belakang-bawah
    cere = ellipsoid(name + "_Cerebellum", (-0.42, 0, -0.16),
                     (0.21, 0.31, 0.17), clay, root, segments=40)
    _sulci_displacement(cere, strength=0.02, scale=0.16)
    # batang otak: pons membulat + medula turun menonjol
    ellipsoid(name + "_Pons", (0.02, 0, -0.32), (0.19, 0.21, 0.16), stem_m, root)
    tube(name + "_StemUpper", (0.0, 0, -0.28), (-0.03, 0, -0.55),
         0.145, 0.115, stem_m, root, vertices=24)
    tube(name + "_StemLower", (-0.03, 0, -0.53), (-0.08, 0, -0.80),
         0.115, 0.088, stem_m, root, vertices=24)
    ellipsoid(name + "_StemTip", (-0.08, 0, -0.81), (0.088, 0.088, 0.07),
              stem_m, root, segments=20)
    return root
