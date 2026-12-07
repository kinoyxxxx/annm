#!/usr/bin/env python3
"""scene_v9.py — Rabies V9 Blender EEVEE diorama 2D-in-3D (37 shot).
Jalankan: blender -b --python scene_v9.py -- frames <shot> <f0> <f1> <outdir> [samples]
          blender -b --python scene_v9.py -- still <shot> <frame> <out.png> [samples]
Sprite aktor dihasilkan gen_sprites.py ke sprites/Sxx_a{i}_FFFF.png
"""
import math
import os
import random
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import shots as SH  # noqa: E402

random.seed(9)
R = math.radians
OBJS = {}


def srgb(hexs):
    h = hexs.lstrip("#")
    vals = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4)
                 for v in vals) + (1.0,)


def mat(name, color, rough=0.85, metal=0.0, emit=None, emit_s=0.0,
        alpha=1.0, noise=0.0, noise_scale=6.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = srgb(color) if isinstance(color, str) else color
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Alpha"].default_value = alpha
    if emit:
        key = "Emission Color" if "Emission Color" in bsdf.inputs else "Emission"
        bsdf.inputs[key].default_value = srgb(emit)
        bsdf.inputs["Emission Strength"].default_value = emit_s
    if noise > 0 and os.environ.get("V9_NOISE", "1") == "1":
        nt = m.node_tree
        tex = nt.nodes.new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = noise_scale
        tex.inputs["Detail"].default_value = 4.0
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        base = srgb(color)
        ramp.color_ramp.elements[0].color = tuple(
            max(0, c * (1 - noise)) for c in base[:3]) + (1,)
        ramp.color_ramp.elements[1].color = tuple(
            min(1, c * (1 + noise)) for c in base[:3]) + (1,)
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.35
        nt.links.new(tex.outputs["Fac"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
        if os.environ.get("V9_BUMP", "0") == "1":
            nt.links.new(tex.outputs["Fac"], bump.inputs["Height"])
            nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    if alpha < 1:
        if hasattr(m, "surface_render_method"):
            m.surface_render_method = "BLENDED"
        if hasattr(m, "blend_method"):
            m.blend_method = "BLEND"
    return m


def _finish(o, material=None, name=None):
    if material:
        o.data.materials.append(material)
    if name:
        o.name = name
        OBJS[name] = o
    return o


def box(loc, scale, material, name=None, rot=(0, 0, 0), bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.object
    o.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        mod = o.modifiers.new("bev", "BEVEL")
        mod.width = bevel
        mod.segments = 2
    return _finish(o, material, name)


def cyl(loc, radius, depth, material, name=None, rot=(0, 0, 0), verts=20):
    bpy.ops.mesh.primitive_cylinder_add(location=loc, rotation=rot,
                                        radius=radius, depth=depth,
                                        vertices=verts)
    return _finish(bpy.context.object, material, name)


def cone(loc, r1, r2, depth, material, name=None, rot=(0, 0, 0), verts=16):
    bpy.ops.mesh.primitive_cone_add(location=loc, rotation=rot, radius1=r1,
                                    radius2=r2, depth=depth, vertices=verts)
    return _finish(bpy.context.object, material, name)


def sph(loc, scale, material, name=None, seg=24):
    bpy.ops.mesh.primitive_uv_sphere_add(location=loc, segments=seg,
                                         ring_count=max(8, seg // 2))
    o = bpy.context.object
    o.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bpy.ops.object.shade_smooth()
    return _finish(o, material, name)


def ico(loc, scale, material, name=None, subdiv=2):
    bpy.ops.mesh.primitive_ico_sphere_add(location=loc, subdivisions=subdiv)
    o = bpy.context.object
    o.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bpy.ops.object.shade_smooth()
    return _finish(o, material, name)


def plane(loc, size, material, name=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(location=loc, rotation=rot)
    o = bpy.context.object
    o.dimensions = (size[0], size[1], 0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return _finish(o, material, name)


def torus(loc, major, minor, material, name=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(location=loc, rotation=rot,
                                     major_radius=major, minor_radius=minor,
                                     major_segments=36, minor_segments=10)
    bpy.ops.object.shade_smooth()
    return _finish(bpy.context.object, material, name)


def text_obj(body, loc, size, material, name=None, rot=(R(90), 0, 0), align="CENTER"):
    bpy.ops.object.text_add(location=loc, rotation=rot)
    o = bpy.context.object
    o.data.body = body
    o.data.size = size
    o.data.align_x = align
    o.data.align_y = "CENTER"
    o.data.extrude = 0.008
    return _finish(o, material, name)


def light(kind, loc, energy, color, name=None, rot=(0, 0, 0), size=1.0):
    ld = bpy.data.lights.new(name or kind, kind)
    ld.energy = energy
    ld.color = srgb(color)[:3]
    if kind == "SUN":
        ld.angle = 0.12
    if kind == "AREA":
        ld.size = size
    if kind == "SPOT":
        ld.spot_size = R(55)
        ld.spot_blend = 0.45
    o = bpy.data.objects.new(name or kind, ld)
    o.location = loc
    o.rotation_euler = rot
    bpy.context.collection.objects.link(o)
    if name:
        OBJS[name] = o
    return o


def look_at(o, target):
    d = Vector(target) - o.location
    o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


# ---------- model 3D: virus peluru, otak, anjing ----------
def build_virus(loc=(0, 0, 1.3), scale=1.0, name="virus", ghost=False):
    grp = bpy.data.objects.new(name, None)
    grp.location = loc
    bpy.context.collection.objects.link(grp)
    body_m = mat(name + "Body", "#8E1220", rough=0.32, noise=0.25,
                 emit="#FF2A3C", emit_s=0.55, alpha=0.35 if ghost else 1.0)
    tip_m = mat(name + "Tip", "#FF5A5F", rough=0.3, emit="#FF5A5F", emit_s=2.6)
    parts = []
    b = sph((0, 0, 0), (0.16, 0.16, 0.34), body_m)
    parts.append(b)
    base = cyl((0, 0, -0.32), 0.145, 0.07, body_m)
    parts.append(base)
    for i in range(3):
        parts.append(torus((0, 0, -0.26 - i * 0.05), 0.15, 0.016, tip_m))
    tip = sph((0, 0, 0.34), (0.075, 0.075, 0.075), tip_m)
    parts.append(tip)
    spike_m = mat(name + "Spike", "#C81E2B", rough=0.45,
                  alpha=0.4 if ghost else 1.0)
    for i in range(42):
        th = i * 2.39996
        zz = -0.26 + (i % 7) * 0.095
        rr = 0.16 * math.sqrt(max(0.15, 1 - (zz / 0.36) ** 2))
        x, y = rr * math.cos(th), rr * math.sin(th)
        sp = cone((x * 1.12, y * 1.12, zz), 0.02, 0.004, 0.075, spike_m,
                  rot=(R(90) * math.sin(th) * -1, R(90) * math.cos(th), 0),
                  verts=8)
        parts.append(sp)
    for p in parts:
        p.parent = grp
    grp.scale = (scale, scale, scale)
    OBJS[name] = grp
    return grp


def build_brain(loc=(0, 0, 1.3), scale=1.0, infect=0.0):
    grp = bpy.data.objects.new("brain", None)
    grp.location = loc
    bpy.context.collection.objects.link(grp)
    m = bpy.data.materials.new("BrainMat")
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.42
    tex = nt.nodes.new("ShaderNodeTexNoise")
    tex.inputs["Scale"].default_value = 5.5
    tex.inputs["Detail"].default_value = 6.0
    tex.inputs["Roughness"].default_value = 0.85
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    healthy = srgb("#D9A0A6")
    sick = srgb("#B02030")
    dark = srgb("#3A1420")
    ramp.color_ramp.elements[0].color = dark
    ramp.color_ramp.elements[0].position = 0.32
    ramp.color_ramp.elements[1].color = tuple(
        healthy[i] * (1 - infect) + sick[i] * infect for i in range(3)) + (1,)
    ramp.color_ramp.elements[1].position = 0.62
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.9
    bump.inputs["Distance"].default_value = 0.06
    nt.links.new(tex.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tex.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    if infect > 0:
        key = "Emission Color" if "Emission Color" in bsdf.inputs else "Emission"
        bsdf.inputs[key].default_value = srgb("#FF1E42")
        bsdf.inputs["Emission Strength"].default_value = 0.35 * infect
    for s in (-1, 1):
        h = ico((s * 0.21, 0, 0.08), (0.34, 0.44, 0.36), m, subdiv=4)
        # girus: displace noise
        texd = bpy.data.textures.new("Gyrus", "CLOUDS")
        texd.noise_scale = 0.16
        mod = h.modifiers.new("gyrus", "DISPLACE")
        mod.texture = texd
        mod.strength = 0.055
        mod.mid_level = 0.5
        h.parent = grp
    stem_m = mat("StemMat", "#C98A94", rough=0.5, noise=0.3,
                 emit="#FF1E42", emit_s=0.8 * infect)
    stem = cyl((0, 0.1, -0.42), 0.11, 0.55, stem_m, rot=(R(18), 0, 0))
    stem.parent = grp
    cere = ico((0, 0.3, -0.2), (0.3, 0.18, 0.16), m, subdiv=3)
    cere.parent = grp
    grp.scale = (scale, scale, scale)
    OBJS["brain"] = grp
    OBJS["brain_mat"] = m
    return grp


def build_dog(loc=(0, 0.4, 0), scale=1.0):
    grp = bpy.data.objects.new("dog", None)
    grp.location = loc
    bpy.context.collection.objects.link(grp)
    fur = mat("DogFur", "#C99A5B", rough=0.9, noise=0.3, noise_scale=9)
    cream = mat("DogCream", "#EAD9B8", rough=0.9, noise=0.2)
    dark = mat("DogDark", "#2A2018", rough=0.7)
    parts = []
    parts.append(sph((0, 0, 0.52), (0.42, 0.2, 0.22), fur))          # tubuh
    parts.append(sph((-0.05, 0, 0.42), (0.34, 0.17, 0.16), cream))   # dada
    parts.append(sph((-0.48, 0, 0.68), (0.19, 0.16, 0.18), fur))     # kepala
    parts.append(cone((-0.68, 0, 0.6), 0.09, 0.045, 0.24, cream,
                      rot=(0, R(-90), 0)))                            # moncong
    parts.append(sph((-0.8, 0, 0.62), (0.04, 0.04, 0.04), dark))     # hidung
    for s in (-1, 1):
        parts.append(cone((-0.42, s * 0.11, 0.86), 0.07, 0.01, 0.2, fur,
                          rot=(R(s * 18), 0, 0)))                     # telinga
        eye = sph((-0.6, s * 0.09, 0.74), (0.028, 0.028, 0.028),
                  mat("DogEye", "#F6AD55", emit="#F6AD55", emit_s=1.6))
        parts.append(eye)
    for lx, ly in ((-0.3, -0.11), (-0.3, 0.11), (0.3, -0.11), (0.3, 0.11)):
        parts.append(cyl((lx, ly, 0.2), 0.045, 0.42, fur, verts=10))
        parts.append(sph((lx - 0.03, ly, 0.03), (0.07, 0.05, 0.035), cream))
    tail = cyl((0.5, 0, 0.68), 0.035, 0.42, fur, rot=(0, R(-38), 0), verts=10)
    parts.append(tail)
    OBJS["dog_tail"] = tail
    for p in parts:
        p.parent = grp
    grp.scale = (scale, scale, scale)
    OBJS["dog"] = grp
    return grp


# ---------- set diorama ----------
def room(wall="#26313D", floor="#3A2A1C", w=7.0, d=5.0, h=4.6,
         wall_noise=0.35, floor_noise=0.4):
    fm = mat("Floor", floor, rough=0.6, noise=floor_noise, noise_scale=4)
    wm = mat("Wall", wall, rough=0.9, noise=wall_noise, noise_scale=5)
    plane((0, d / 2 - 1.2, 0), (w, d), fm, rot=(0, 0, 0))
    plane((0, d - 1.2, h / 2), (w, h), wm, rot=(R(90), 0, 0))
    plane((-w / 2, d / 2 - 1.2, h / 2), (d, h), wm, rot=(R(90), 0, R(90)))
    plane((w / 2, d / 2 - 1.2, h / 2), (d, h), wm, rot=(R(90), 0, R(-90)))
    return wm, fm


def planks(wall_z=2.3):
    m = mat("Plank", "#4A3626", rough=0.85, noise=0.45, noise_scale=3)
    for i in range(15):
        box((-2.8 + i * 0.4, 2.28, wall_z), (0.37, 0.06, 4.6), m)


def table(loc=(0, 0.2, 0), top="#5A4030", r=0.55):
    m = mat("TableWood", top, rough=0.55, noise=0.4, noise_scale=5)
    cyl((loc[0], loc[1], 0.74), r, 0.05, m, verts=28)
    cyl((loc[0], loc[1], 0.37), 0.06, 0.72, m)
    cyl((loc[0], loc[1], 0.03), 0.3, 0.05, m)


def chair(loc, color="#6B4A30"):
    m = mat("Chair", color, rough=0.8, noise=0.35)
    box((loc[0], loc[1], 0.46), (0.52, 0.5, 0.06), m, bevel=0.02)
    box((loc[0], loc[1] + 0.24, 0.82), (0.52, 0.06, 0.78), m, bevel=0.02)
    for dx, dy in ((-0.22, -0.2), (0.22, -0.2), (-0.22, 0.2), (0.22, 0.2)):
        cyl((loc[0] + dx, loc[1] + dy, 0.23), 0.028, 0.46, m, verts=10)


def glass_cup(loc, name="glass", scale=1.0):
    grp = bpy.data.objects.new(name, None)
    grp.location = loc
    bpy.context.collection.objects.link(grp)
    gm = mat(name + "Glass", "#DCEEF2", rough=0.08, alpha=0.32)
    wm = mat(name + "Water", "#7FC4DE", rough=0.15, alpha=0.75,
             emit="#3E7FA8", emit_s=0.25)
    g = cyl((0, 0, 0.11), 0.085, 0.22, gm, verts=24)
    w = cyl((0, 0, 0.085), 0.076, 0.15, wm, verts=24)
    g.parent = grp; w.parent = grp
    grp.scale = (scale, scale, scale)
    OBJS[name] = grp
    return grp


def lamp_petromak(loc, name="petromak"):
    grp = bpy.data.objects.new(name, None)
    grp.location = loc
    bpy.context.collection.objects.link(grp)
    metal = mat("PetroMetal", "#7A4A28", rough=0.4, metal=0.7)
    flame_m = mat("Flame", "#FFB45A", emit="#FF9A3C", emit_s=6.0)
    parts = [cyl((0, 0, 0.05), 0.11, 0.1, metal),
             cyl((0, 0, 0.24), 0.075, 0.3, mat("PetroGlass", "#FFE2B0",
                                               alpha=0.35, rough=0.1)),
             cone((0, 0, 0.46), 0.12, 0.04, 0.14, metal)]
    flame = sph((0, 0, 0.24), (0.035, 0.035, 0.085), flame_m)
    parts.append(flame)
    for p in parts:
        p.parent = grp
    OBJS[name] = grp
    OBJS[name + "_flame"] = flame
    li = light("POINT", (loc[0], loc[1], loc[2] + 0.28), 26, "#FFB45A",
               name=name + "_light")
    li.data.shadow_soft_size = 0.18
    return grp


def calendar(loc, name="calendar"):
    m = mat("CalPaper", "#EFE6D2", rough=0.9, noise=0.12)
    red = mat("CalRed", "#C0392B", rough=0.8)
    box(loc, (0.52, 0.03, 0.68), m, name=name)
    box((loc[0], loc[1] - 0.02, loc[2] + 0.24), (0.52, 0.02, 0.18), red)
    text_obj("12", (loc[0], loc[1] - 0.045, loc[2] - 0.05), 0.3,
             mat("CalInk", "#22242C"), rot=(R(90), 0, 0))


def wall_clock(loc, name="clock"):
    m = mat("ClockBody", "#2E7D5B", rough=0.6)
    cyl(loc, 0.21, 0.05, m, rot=(R(90), 0, 0), verts=28)
    cyl((loc[0], loc[1] - 0.03, loc[2]), 0.185, 0.02,
        mat("ClockFace", "#F2EFE4", rough=0.7), rot=(R(90), 0, 0), verts=28)
    h1 = box((loc[0], loc[1] - 0.05, loc[2] + 0.05), (0.02, 0.01, 0.11),
             mat("ClockHand", "#1A1C22"), name=name + "_hour")
    h2 = box((loc[0] + 0.05, loc[1] - 0.05, loc[2]), (0.11, 0.01, 0.015),
             mat("ClockHand2", "#C0392B"), name=name + "_min")
    return h1, h2


def bed(loc, name="bed"):
    frame = mat("BedFrame", "#5A6B74", rough=0.45, metal=0.6)
    sheet = mat("Sheet", "#DCE6EA", rough=0.95, noise=0.3, noise_scale=14)
    box((loc[0], loc[1], 0.42), (2.1, 0.95, 0.1), frame)
    box((loc[0], loc[1], 0.52), (2.05, 0.9, 0.14), sheet, bevel=0.04)
    box((loc[0] - 0.78, loc[1], 0.62), (0.5, 0.62, 0.14),
        mat("Pillow", "#F0EDE2", rough=0.95, noise=0.2), bevel=0.06)
    for dx in (-1.0, 1.0):
        cyl((loc[0] + dx, loc[1] - 0.42, 0.35), 0.03, 0.7, frame, verts=10)
        cyl((loc[0] + dx, loc[1] + 0.42, 0.35), 0.03, 0.7, frame, verts=10)
    box((loc[0] - 1.06, loc[1], 0.75), (0.05, 0.9, 0.75), frame)
    box((loc[0] + 1.06, loc[1], 0.62), (0.05, 0.9, 0.5), frame)


def window_unit(loc, glow="#2B4A6B", name="window"):
    frame = mat("WinFrame", "#4A3A28", rough=0.8, noise=0.3)
    box(loc, (1.0, 0.08, 1.3), frame)
    plane((loc[0], loc[1] - 0.05, loc[2]), (0.88, 1.18),
          mat("WinGlow", glow, emit=glow, emit_s=0.7, rough=0.4),
          rot=(R(90), 0, 0), name=name + "_pane")
    box((loc[0], loc[1] - 0.06, loc[2]), (0.05, 0.03, 1.18), frame)
    box((loc[0], loc[1] - 0.06, loc[2]), (0.88, 0.03, 0.05), frame)
    # kelambu/tirai
    curt = mat("Curtain", "#C9B8A0", rough=0.95, noise=0.4, noise_scale=18,
               alpha=0.85)
    plane((loc[0] - 0.34, loc[1] - 0.12, loc[2]), (0.34, 1.24), curt,
          rot=(R(90), 0, R(4)), name=name + "_curtain")


def shelf_props(y=2.15):
    wood = mat("ShelfWood", "#5A4230", rough=0.8, noise=0.4)
    box((-1.7, y, 1.55), (1.1, 0.28, 0.05), wood)
    box((-1.7, y, 2.05), (1.1, 0.28, 0.05), wood)
    cols = ["#8E3B2F", "#2F5D8E", "#3E7D4E", "#C9A227", "#6B4A8E", "#A85B2A"]
    for i in range(9):
        box((-2.12 + i * 0.105, y, 1.72), (0.085, 0.2, 0.3),
            mat(f"Book{i}", cols[i % 6], rough=0.85, noise=0.2))
    for i in range(4):
        cyl((-1.95 + i * 0.24, y, 2.2), 0.075, 0.24,
            mat(f"Jar{i}", "#D8DEE2", rough=0.3, alpha=0.8), verts=14)


def dust(n=50, spread=(3.2, 2.6, 2.6), center=(0, 0.4, 1.3), col="#FFE8C0"):
    m = mat("Dust", col, emit=col, emit_s=0.7, alpha=0.55)
    for i in range(n):
        ico((center[0] + random.uniform(-spread[0], spread[0]) / 2,
             center[1] + random.uniform(-spread[1], spread[1]) / 2,
             center[2] + random.uniform(-spread[2], spread[2]) / 2),
            (0.012, 0.012, 0.012), m, subdiv=1)


def build_home(bed_mode=False):
    room(wall="#2A3542", floor="#43301F")
    planks()
    # tikar pandan
    plane((0, 0.7, 0.012), (2.6, 1.9),
          mat("Mat", "#B89A62", rough=0.95, noise=0.5, noise_scale=22))
    table((-0.55, 0.1, 0))
    chair((0.35, 0.95, 0))
    calendar((-1.35, 2.24, 1.95))
    wall_clock((1.15, 2.24, 2.25))
    window_unit((1.85, 2.26, 1.75))
    shelf_props()
    # teko enamel + termos + piring
    sph((-0.78, 0.02, 0.86), (0.11, 0.11, 0.1),
        mat("Enamel", "#EDF0EE", rough=0.35, noise=0.15))
    cyl((-0.32, 0.28, 0.9), 0.055, 0.28,
        mat("Thermos", "#2E7D5B", rough=0.4, metal=0.3), verts=16)
    cyl((-0.55, -0.12, 0.78), 0.13, 0.025,
        mat("Plate", "#B9C2C9", rough=0.35, metal=0.7), verts=20)
    # radio + foto
    box((1.55, 2.1, 1.0), (0.44, 0.16, 0.26),
        mat("Radio", "#7A5230", rough=0.7, noise=0.3))
    box((-0.55, 2.26, 2.3), (0.5, 0.04, 0.64),
        mat("PhotoFrame", "#3A2E20", rough=0.7))
    plane((-0.55, 2.23, 2.3), (0.42, 0.56),
          mat("Photo", "#C9B490", rough=0.9, noise=0.35), rot=(R(90), 0, 0))
    # karung beras + sandal
    sph((2.25, 1.7, 0.34), (0.34, 0.3, 0.36),
        mat("Sack", "#C9BCA0", rough=0.95, noise=0.45, noise_scale=10))
    for dx in (0, 0.16):
        box((1.15 + dx, -0.35, 0.03), (0.11, 0.3, 0.035),
            mat("Sandal", "#3E8E5A", rough=0.9))
    lamp_petromak((-1.05, -0.55, 0.0))
    light("SPOT", (-1.6, -0.6, 3.0), 420, "#FFD9A8", name="key",
          rot=(R(38), 0, R(-24)))
    light("SUN", (3.5, 3.5, 2.6), 0.55, "#5A7FA8", rot=(R(58), 0, R(135)))
    dust(36)
    if bed_mode:
        bed((0.1, 1.15, 0))
    else:
        bed((-1.55, 1.75, 0))


def build_alley(dawn=False):
    sky = "#F2C894" if dawn else "#F2A65A"
    fm = mat("Paving", "#8A5A44", rough=0.9, noise=0.55, noise_scale=9)
    plane((0, 1.0, 0), (11, 6.5), fm)
    # paving herringbone kasar: baris bata
    bm = mat("BrickPave", "#9A6A50", rough=0.92, noise=0.5, noise_scale=12)
    for i in range(13):
        for j in range(4):
            box((-3.3 + i * 0.55 + (0.27 if j % 2 else 0), -0.7 + j * 0.62, 0.012),
                (0.5, 0.56, 0.025), bm)
    # tembok belakang + rumah
    wall = mat("AlleyWall", "#C9B49A", rough=0.92, noise=0.45, noise_scale=6)
    plane((0, 2.6, 2.3), (11, 4.6), wall, rot=(R(90), 0, 0))
    for hx, hc in ((-2.9, "#A85B3F"), (0.4, "#7A8E6B"), (3.1, "#B08954")):
        box((hx, 2.35, 1.35), (2.2, 0.5, 2.7),
            mat("House" + hc, hc, rough=0.9, noise=0.4))
        cone((hx, 2.35, 3.05), 1.75, 0.05, 0.85,
             mat("Roof" + hc, "#6B3A2A", rough=0.9, noise=0.4),
             rot=(0, 0, R(45)), verts=4)
        window_unit((hx - 0.45, 2.08, 1.6),
                    glow="#FFD9A0" if dawn else "#FFE2B0")
        box((hx + 0.55, 2.08, 0.95), (0.62, 0.06, 1.9),
            mat("Door" + hc, "#4A3626", rough=0.85, noise=0.35))
    # pagar bambu foreground + celah kanan
    bam = mat("Bamboo", "#B89A5E", rough=0.85, noise=0.4, noise_scale=8)
    for i in range(17):
        x = -3.4 + i * 0.42
        if 1.15 < x < 1.75:
            continue  # celah anjing
        cyl((x, -1.15, 0.48), 0.032, 0.96, bam, verts=10)
    cyl((0, -1.15, 0.74), 0.026, 7.0, bam, rot=(0, R(90), 0), verts=10)
    cyl((0, -1.15, 0.3), 0.026, 7.0, bam, rot=(0, R(90), 0), verts=10)
    # pohon pisang
    cyl((-3.3, 1.7, 1.1), 0.09, 2.2, mat("BananaTrunk", "#5E7D46", rough=0.9,
                                         noise=0.4))
    leaf = mat("BananaLeaf", "#4E8E4A", rough=0.85, noise=0.35)
    for i in range(7):
        a = i / 7 * 2 * math.pi
        plane((-3.3 + math.cos(a) * 0.75, 1.7 + math.sin(a) * 0.4, 2.45),
              (1.7, 0.42), leaf, rot=(R(24), 0, a))
    # jemuran
    cyl((2.5, 1.85, 1.15), 0.03, 2.3, bam, verts=8)
    cyl((3.6, 1.85, 1.15), 0.03, 2.3, bam, verts=8)
    cyl((3.05, 1.85, 2.28), 0.012, 1.2, mat("Rope", "#DDD6C4"), rot=(0, R(90), 0))
    for i, c in enumerate(("#1E3A5F", "#E8E2D2", "#C0392B")):
        plane((2.72 + i * 0.34, 1.85, 1.92), (0.3, 0.72),
              mat(f"Laundry{i}", c, rough=0.95, noise=0.3), rot=(R(90), 0, R(3)))
    # sepeda ontel sederhana + tiang listrik + ayam
    metal = mat("BikeMetal", "#3A3F46", rough=0.4, metal=0.7)
    torus((-2.05, 1.95, 0.36), 0.35, 0.025, metal, rot=(0, R(90), 0))
    torus((-1.35, 1.95, 0.36), 0.35, 0.025, metal, rot=(0, R(90), 0))
    cyl((-1.7, 1.95, 0.62), 0.025, 0.85, metal, rot=(0, R(78), 0))
    cyl((3.9, 2.2, 2.2), 0.07, 4.4, mat("Pole", "#8A8D90", rough=0.8), verts=12)
    box((3.9, 2.2, 4.05), (1.1, 0.08, 0.08), metal)
    for i in range(3):
        cx = 1.9 + i * 0.35
        sph((cx, 1.25, 0.17), (0.14, 0.1, 0.11),
            mat(f"Hen{i}", "#E8E0CE", rough=0.9, noise=0.3))
        sph((cx - 0.13, 1.25, 0.28), (0.055, 0.05, 0.055),
            mat(f"HenH{i}", "#E8E0CE", rough=0.9))
        cone((cx - 0.2, 1.25, 0.27), 0.03, 0.005, 0.07,
             mat("Beak", "#E8A33C"), rot=(0, R(-90), 0))
    # pos kesehatan jauh kiri
    box((-4.1, 2.2, 1.25), (1.7, 0.6, 2.5),
        mat("PosFar", "#DCE8E2", rough=0.9, noise=0.3))
    plane((-4.1, 1.88, 1.75), (0.55, 0.55),
          mat("PosCross", "#2FA39A", emit="#2FA39A", emit_s=1.2), rot=(R(90), 0, 0))
    light("SUN", (-4.5, -1.5, 2.2), 3.4, sky, rot=(R(72), 0, R(-58)))
    light("SUN", (4.0, 3.0, 3.0), 0.5, "#7FA8C9", rot=(R(50), 0, R(140)))
    dust(44, spread=(6, 3, 2.4), center=(0, 0.6, 1.2))


def build_pos(ext=False):
    room(wall="#B9CFC2", floor="#CFC6B2")
    # keramik dinding bawah
    tile = mat("TileWall", "#E4ECE8", rough=0.35, noise=0.18, noise_scale=26)
    plane((0, 2.28, 0.6), (7, 1.2), tile, rot=(R(90), 0, 0))
    bed((0.15, 1.25, 0))
    table((1.65, 1.5, 0), top="#7A6A52", r=0.42)
    calendar((-1.6, 2.24, 2.1))
    wall_clock((0.9, 2.24, 2.5))
    window_unit((-1.85, 2.26, 1.85), glow="#33506E")
    # poster cuci tangan + poster rabies
    for px, title, col in ((1.95, "CUCI TANGAN", "#2FA39A"),
                           (2.75, "RABIES", "#C0392B")):
        plane((px, 2.26, 1.95), (0.62, 0.85),
              mat("Poster" + title, "#F2EFE2", rough=0.9), rot=(R(90), 0, 0))
        text_obj(title, (px, 2.2, 2.24), 0.11,
                 mat("PosterInk" + title, col), rot=(R(90), 0, 0))
        for i in range(3):
            sph((px - 0.16 + i * 0.16, 2.2, 1.92), (0.055, 0.02, 0.07),
                mat(f"PosterDot{title}{i}", col, rough=0.8))
    # lemari obat kaca
    box((-2.75, 1.95, 1.35), (0.85, 0.4, 1.9),
        mat("Cabinet", "#E8ECEA", rough=0.5, noise=0.15))
    plane((-2.75, 1.73, 1.45), (0.72, 1.5),
          mat("CabGlass", "#BFD8DE", alpha=0.4, rough=0.15), rot=(R(90), 0, 0))
    for r in range(3):
        for i in range(4):
            cyl((-2.98 + i * 0.16, 1.86, 0.95 + r * 0.48), 0.045, 0.16,
                mat(f"Bottle{r}{i}", ["#7FC4DE", "#E8B04B", "#9AD1A8", "#E88CA0"][(r + i) % 4],
                    rough=0.3, alpha=0.9), verts=12)
    # tiang infus + kantong
    metal = mat("IVMetal", "#9AA4AC", rough=0.35, metal=0.8)
    cyl((-1.15, 0.55, 1.0), 0.022, 2.0, metal, verts=10)
    cyl((-1.15, 0.55, 0.04), 0.26, 0.05, metal, verts=16)
    box((-1.02, 0.55, 1.78), (0.16, 0.05, 0.3),
        mat("IVBag", "#DCEEF2", alpha=0.75, rough=0.3), bevel=0.03)
    # tirai pemisah hijau foreground
    curt = mat("Divider", "#3E8E7A", rough=0.95, noise=0.4, noise_scale=16,
               alpha=0.92)
    plane((-2.3, -0.9, 1.45), (1.5, 2.5), curt, rot=(R(90), 0, R(6)),
          name="divider")
    cyl((-2.3, -0.9, 2.72), 0.02, 1.7, metal, rot=(0, R(90), 0))
    lamp_petromak((1.65, 1.5, 0.77))
    light("AREA", (0, 0.6, 3.15), 260, "#CFE8DC", name="neon",
          rot=(0, 0, 0), size=2.4)
    OBJS["neon"].rotation_euler = (0, 0, 0)
    look_at(OBJS["neon"], (0, 0.6, 0))
    light("SUN", (-3.5, 3.5, 2.4), 0.5, "#5A7FA8", rot=(R(55), 0, R(-135)))
    dust(30)


def build_pos_ext():
    fm = mat("WetGround", "#3E4650", rough=0.35, noise=0.5, noise_scale=7)
    plane((0, 1.2, 0), (11, 7), fm)
    wall = mat("PosWall", "#CFE0D6", rough=0.9, noise=0.4)
    box((0.2, 2.5, 1.6), (4.6, 0.5, 3.2), wall)
    cone((0.2, 2.5, 3.55), 3.4, 0.05, 0.9,
         mat("PosRoof", "#5E4A3A", rough=0.9, noise=0.4), rot=(0, 0, R(45)),
         verts=4)
    window_unit((0.55, 2.22, 1.85), glow="#FFE2B0")
    window_unit((-1.25, 2.22, 1.85), glow="#BFD8DE")
    box((1.75, 2.22, 1.05), (0.8, 0.08, 2.1),
        mat("PosDoor", "#2F5D54", rough=0.8, noise=0.3))
    plane((-0.35, 2.2, 2.72), (1.5, 0.42),
          mat("PosSign", "#F2EFE2", rough=0.85), rot=(R(90), 0, 0))
    text_obj("POS KESEHATAN", (-0.35, 2.14, 2.72), 0.17,
             mat("PosSignInk", "#1E5B4E"), rot=(R(90), 0, 0))
    # hujan: garis miring tipis
    rain_m = mat("Rain", "#AFCBDE", alpha=0.5, emit="#7FA8C9", emit_s=0.5)
    for i in range(90):
        cyl((random.uniform(-3.4, 3.4), random.uniform(-1.2, 2.0),
             random.uniform(0.3, 3.4)), 0.004, 0.34, rain_m,
            rot=(R(14), 0, R(6)), verts=5)
    light("SUN", (-3.0, -2.0, 3.4), 0.85, "#8FB4D8", rot=(R(48), 0, R(-40)))
    light("POINT", (0.55, 1.6, 1.9), 30, "#FFD9A8", name="pos_glow")
    dust(20, col="#AFCBDE")


def build_wash(macro=False):
    room(wall="#D8E2DC", floor="#9AA39C")
    tile = mat("WashTile", "#EDF2EE", rough=0.3, noise=0.15, noise_scale=30)
    plane((0, 2.28, 1.5), (7, 3.0), tile, rot=(R(90), 0, 0))
    # bak keramik biru + keran kuningan
    basin = mat("Basin", "#3E7FA8", rough=0.35, noise=0.2)
    box((0.15, 1.35, 0.55), (1.5, 0.75, 0.85), basin, bevel=0.05)
    box((0.15, 1.35, 1.0), (1.34, 0.6, 0.08),
        mat("BasinWater", "#8FD0E8", rough=0.12, alpha=0.85,
            emit="#4E9AC4", emit_s=0.3))
    brass = mat("Brass", "#C9A24B", rough=0.3, metal=0.85)
    cyl((0.15, 1.62, 1.32), 0.035, 0.62, brass, verts=14)
    cyl((0.15, 1.42, 1.6), 0.03, 0.44, brass, rot=(R(90), 0, 0), verts=14)
    cyl((0.15, 1.22, 1.52), 0.04, 0.16, brass, verts=14, name="tap_spout")
    torus((0.15, 1.62, 1.68), 0.11, 0.022, mat("TapWheel", "#C0392B", rough=0.5),
          name="tap_wheel", rot=(R(90), 0, 0))
    # aliran air
    water_m = mat("Stream", "#AEE2F5", alpha=0.55, rough=0.1,
                  emit="#6FB8DE", emit_s=0.7)
    cyl((0.15, 1.22, 1.05), 0.045, 0.85, water_m, verts=14, name="stream")
    # busa
    foam_m = mat("Foam", "#FFFFFF", rough=0.6, noise=0.2)
    for i in range(26):
        sph((0.15 + random.uniform(-0.4, 0.4), 1.3 + random.uniform(-0.2, 0.2),
             1.06 + random.uniform(0, 0.05)),
            (random.uniform(0.03, 0.075),) * 3, foam_m, seg=12)
    # ember kuning + gayung + sabun
    cyl((-0.95, 0.55, 0.24), 0.27, 0.48,
        mat("Bucket", "#F2C230", rough=0.6, noise=0.25), verts=20)
    sph((-0.62, 0.35, 0.42), (0.11, 0.11, 0.08),
        mat("Dipper", "#E86A92", rough=0.55))
    box((0.78, 1.18, 1.06), (0.24, 0.15, 0.05),
        mat("SoapDish", "#E8E2D2", rough=0.7), bevel=0.02)
    box((0.78, 1.18, 1.12), (0.19, 0.11, 0.055),
        mat("Soap", "#4EBE7A", rough=0.5, noise=0.2), bevel=0.02, name="soap")
    # bangku plastik + tanaman + sandal + papan
    box((-0.5, 0.85, 0.3), (0.85, 0.42, 0.08),
        mat("Bench", "#3E7FA8", rough=0.65), bevel=0.03)
    for dx in (-0.36, 0.36):
        box((-0.5 + dx, 0.85, 0.14), (0.09, 0.38, 0.28),
            mat("BenchLeg", "#356B8E", rough=0.65))
    cyl((1.55, 1.7, 0.22), 0.2, 0.44, mat("Pot", "#A85B3F", rough=0.85), verts=16)
    leaf = mat("SnakeLeaf", "#3E7D4E", rough=0.8, noise=0.35)
    for i in range(8):
        cone((1.55 + random.uniform(-0.1, 0.1), 1.7 + random.uniform(-0.1, 0.1),
              0.78), 0.045, 0.004, 0.75, leaf,
             rot=(R(random.uniform(-9, 9)), 0, R(random.uniform(-9, 9))), verts=8)
    plane((-1.5, 2.26, 1.9), (0.85, 0.6),
          mat("Board", "#F2EFE2", rough=0.9), rot=(R(90), 0, 0))
    text_obj("CUCI 15 MENIT", (-1.5, 2.2, 1.9), 0.13,
             mat("BoardInk", "#1E5B4E"), rot=(R(90), 0, 0))
    # timer dinding
    cyl((1.35, 2.26, 2.15), 0.24, 0.05, mat("TimerBody", "#E86A2A", rough=0.55),
        rot=(R(90), 0, 0), verts=24)
    text_obj("15:00", (1.35, 2.2, 2.15), 0.17,
             mat("TimerInk", "#22242C"), rot=(R(90), 0, 0), name="timer_text")
    light("SUN", (-3.6, -1.4, 2.6), 2.6, "#FFC98A", rot=(R(64), 0, R(-52)))
    light("SUN", (3.5, 3.0, 2.8), 0.45, "#8FB4D8", rot=(R(52), 0, R(138)))
    dust(26)


def build_vaccine():
    room(wall="#DDE6E4", floor="#B9C2BE")
    # kulkas vaksin 2 pintu
    fridge = mat("Fridge", "#EDF1F0", rough=0.4, noise=0.12)
    box((1.05, 1.75, 1.05), (0.95, 0.7, 2.1), fridge, bevel=0.04, name="fridge")
    door = box((0.82, 1.36, 1.42), (0.46, 0.05, 1.32),
               mat("FridgeDoor", "#E2EAE8", rough=0.35, noise=0.2),
               bevel=0.02, name="fridge_door")
    box((1.3, 1.36, 0.5), (0.44, 0.05, 0.72), fridge, bevel=0.02)
    plane((0.82, 1.33, 1.62), (0.34, 0.72),
          mat("FridgeGlass", "#BFDCE6", alpha=0.45, rough=0.15), rot=(R(90), 0, 0))
    text_obj("+4°C", (1.3, 1.32, 1.86), 0.13,
             mat("TempInk", "#1E7D8E", emit="#2FA8BE", emit_s=0.8),
             rot=(R(90), 0, 0))
    # vial di rak dalam (terlihat saat pintu buka)
    for r in range(3):
        box((0.82, 1.55, 1.02 + r * 0.42), (0.42, 0.34, 0.03),
            mat(f"FridgeShelf{r}", "#C9D4D2", rough=0.5))
        for i in range(4):
            cyl((0.68 + i * 0.1, 1.5, 1.12 + r * 0.42), 0.032, 0.13,
                mat(f"Vial{r}{i}", "#DCEEF2", rough=0.2, alpha=0.9), verts=12)
            cyl((0.68 + i * 0.1, 1.5, 1.2 + r * 0.42), 0.034, 0.035,
                mat(f"VialCap{r}{i}", "#2FA39A", rough=0.5), verts=12)
    # meja stainless + nampan + spuit + safety box
    steel = mat("Steel", "#B9C2C9", rough=0.3, metal=0.8)
    box((-0.15, 1.35, 0.86), (1.5, 0.62, 0.06), steel)
    for dx, dy in ((-0.68, -0.24), (0.68, -0.24), (-0.68, 0.24), (0.68, 0.24)):
        cyl((-0.15 + dx, 1.35 + dy, 0.43), 0.028, 0.86, steel, verts=10)
    box((-0.15, 1.3, 0.93), (0.72, 0.44, 0.035), steel, bevel=0.015)
    box((-1.25, 1.6, 0.32), (0.42, 0.42, 0.62),
        mat("SafetyBox", "#F2C230", rough=0.65, noise=0.2), bevel=0.03)
    text_obj("SAFETY", (-1.25, 1.37, 0.4), 0.1,
             mat("SafetyInk", "#8E2A1E"), rot=(R(90), 0, 0))
    # cold box biru + poster jadwal + AC
    box((1.95, 1.5, 0.3), (0.62, 0.5, 0.6),
        mat("ColdBox", "#2F6BA8", rough=0.6, noise=0.2), bevel=0.04)
    plane((-1.7, 2.26, 2.0), (0.8, 1.05),
          mat("SchedPoster", "#F2EFE2", rough=0.9), rot=(R(90), 0, 0))
    text_obj("JADWAL VAKSIN", (-1.7, 2.2, 2.36), 0.105,
             mat("SchedInk", "#1E5B4E"), rot=(R(90), 0, 0))
    for i in range(4):
        box((-1.7, 2.24, 2.08 - i * 0.18), (0.62, 0.02, 0.09),
            mat(f"SchedRow{i}", ["#9AD1C8", "#F2D492", "#A8C4E8", "#E8B4C4"][i],
                rough=0.85))
    box((0.4, 2.2, 2.85), (1.15, 0.24, 0.34),
        mat("AC", "#E8ECEA", rough=0.5, noise=0.1), bevel=0.04)
    # bangku foreground
    box((-0.95, -0.1, 0.34), (1.15, 0.44, 0.09),
        mat("BenchV", "#8A6A4A", rough=0.8, noise=0.35), bevel=0.03)
    for dx in (-0.48, 0.48):
        box((-0.95 + dx, -0.1, 0.16), (0.1, 0.4, 0.32),
            mat("BenchVLeg", "#75573C", rough=0.8))
    light("AREA", (0, 0.5, 3.15), 300, "#E4F2F0", name="led", size=2.6)
    look_at(OBJS["led"], (0, 0.6, 0))
    light("SUN", (3.5, 3.0, 2.6), 0.4, "#BFE8DC", rot=(R(52), 0, R(138)))
    dust(22, col="#DFF2EC")


def build_terrace():
    fm = mat("TerraceFloor", "#A87E5A", rough=0.85, noise=0.45, noise_scale=6)
    plane((0, 1.0, 0), (9, 6), fm)
    wall = mat("TerraceWall", "#E4D3B2", rough=0.9, noise=0.4)
    plane((0, 2.6, 1.7), (9, 3.4), wall, rot=(R(90), 0, 0))
    window_unit((1.7, 2.56, 1.8), glow="#FFE8BC")
    box((-1.5, 2.55, 1.05), (0.85, 0.08, 2.1),
        mat("TerraceDoor", "#5E7D46", rough=0.85, noise=0.3))
    # tiang teras + atap
    for px in (-2.2, 2.2):
        cyl((px, -0.7, 1.45), 0.07, 2.9, mat("Pillar", "#7A5A3E", rough=0.85,
                                             noise=0.35), verts=12)
    box((0, 0.9, 3.0), (5.6, 3.8, 0.12),
        mat("TerraceRoof", "#8E4A34", rough=0.9, noise=0.4), rot=(R(7), 0, 0))
    table((-0.55, 0.1, 0), top="#7A5A3E")
    chair((0.35, 0.95, 0))
    calendar((-0.55, 2.56, 2.05))
    # tanaman pot berderet
    for i, px in enumerate((-2.0, -1.55, 1.9, 2.35)):
        cyl((px, 0.4, 0.2), 0.17, 0.4, mat(f"PotT{i}", "#A85B3F", rough=0.85),
            verts=14)
        ico((px, 0.4, 0.62), (0.26, 0.26, 0.3),
            mat(f"BushT{i}", "#4E8E4A", rough=0.9, noise=0.5, noise_scale=8),
            subdiv=2)
    light("SUN", (-4.2, -2.2, 2.8), 3.2, "#FFD9A0", rot=(R(58), 0, R(-48)))
    light("SUN", (4.0, 3.0, 3.0), 0.5, "#FFE8C0", rot=(R(50), 0, R(140)))
    dust(40, spread=(5, 3, 2.4), center=(0, 0.6, 1.3))


def build_village():
    fm = mat("VillageGround", "#24382E", rough=0.95, noise=0.5, noise_scale=5)
    plane((0, 2.2, 0), (13, 8), fm)
    # sawah berpetak
    for i in range(4):
        plane((-3.6 + i * 0.02, -0.6 + i * 0.55, 0.015 + i * 0.004),
              (3.4, 0.5), mat(f"Paddy{i}", "#3E6B4E", rough=0.5, noise=0.4,
                              emit="#2E5B46", emit_s=0.25))
    win_m = mat("WinLit", "#FFC96B", emit="#FFB45A", emit_s=3.2)
    win_off = mat("WinOff", "#1A222C", rough=0.9)
    OBJS["village_windows"] = []
    rng = random.Random(42)
    idx = 0
    for row in range(4):
        for col in range(7):
            hx = -3.6 + col * 1.2 + rng.uniform(-0.14, 0.14)
            hy = 1.1 + row * 0.95
            hh = rng.uniform(0.55, 0.85)
            hc = ["#5E4A3E", "#4E5E52", "#6B5546", "#54606E"][idx % 4]
            box((hx, hy, hh / 2), (0.82, 0.62, hh),
                mat(f"VH{idx}", hc, rough=0.92, noise=0.4))
            cone((hx, hy, hh + 0.22), 0.68, 0.04, 0.44,
                 mat(f"VR{idx}", "#3E2E26", rough=0.92, noise=0.4),
                 rot=(0, 0, R(45)), verts=4)
            for wdx in (-0.2, 0.2):
                w = plane((hx + wdx, hy - 0.32, hh * 0.55), (0.16, 0.2),
                          win_m, rot=(R(90), 0, 0))
                OBJS["village_windows"].append(w)
            idx += 1
    # pohon + kunang-kunang
    for i in range(9):
        tx, ty = rng.uniform(-4.4, 4.4), rng.uniform(0.6, 4.4)
        cyl((tx, ty, 0.4), 0.035, 0.8, mat(f"VT{i}", "#2E241C", rough=0.95),
            verts=8)
        ico((tx, ty, 1.0), (0.3, 0.3, 0.36),
            mat(f"VC{i}", "#2E5238", rough=0.95, noise=0.5), subdiv=2)
    ff = mat("Firefly", "#D8F28A", emit="#C8E86B", emit_s=2.4)
    for i in range(36):
        ico((rng.uniform(-4, 4), rng.uniform(-0.4, 3.6), rng.uniform(0.3, 1.8)),
            (0.016, 0.016, 0.016), ff, subdiv=1)
    light("SUN", (-3.5, -2.5, 4.5), 0.7, "#8FB4D8", rot=(R(42), 0, R(-36)))
    light("POINT", (0, 0.4, 2.6), 60, "#FFD9A8", name="village_glow")


def build_book():
    room(wall="#2E2A26", floor="#3A2E22")
    table((0, 0.25, 0), top="#4E3826", r=0.85)
    page = mat("Page", "#EFE3C8", rough=0.92, noise=0.18, noise_scale=16)
    cover = mat("Cover", "#5E2A22", rough=0.75, noise=0.3)
    box((0, 0.28, 0.8), (1.25, 0.9, 0.09), cover, bevel=0.02)
    box((-0.3, 0.28, 0.86), (0.58, 0.84, 0.035), page, rot=(0, R(-4), 0))
    box((0.3, 0.28, 0.86), (0.58, 0.84, 0.035), page, rot=(0, R(4), 0),
        name="page_r")
    ink = mat("BookInk", "#3A3428", rough=0.9)
    for i in range(7):
        box((-0.3, 0.02 + i * 0.085, 0.885), (0.46, 0.028, 0.006), ink)
        box((0.3, 0.02 + i * 0.085, 0.885), (0.46, 0.028, 0.006), ink)
    text_obj("RABIES", (0.3, 0.28, 0.9), 0.21,
             mat("StampInk", "#C0392B", emit="#C0392B", emit_s=0.35),
             rot=(0, 0, R(-9)), name="stamp_text")
    # stempel fisik
    grp = bpy.data.objects.new("stamp", None)
    grp.location = (0.3, 0.28, 1.7)
    bpy.context.collection.objects.link(grp)
    wood = mat("StampWood", "#7A4A28", rough=0.7, noise=0.3)
    parts = [box((0, 0, 0), (0.52, 0.3, 0.07), wood),
             cyl((0, 0, 0.14), 0.045, 0.22, wood, verts=14),
             sph((0, 0, 0.28), (0.075, 0.075, 0.075), wood)]
    for p in parts:
        p.parent = grp
    OBJS["stamp"] = grp
    # lampu meja hijau + stetoskop + kopi + kaca pembesar
    cyl((-0.95, 0.55, 0.95), 0.035, 0.42, mat("DeskLampArm", "#2E4A3E",
                                              metal=0.6, rough=0.4), verts=10)
    cone((-0.82, 0.42, 1.2), 0.17, 0.07, 0.2,
         mat("DeskLampShade", "#2E7D5B", rough=0.45, emit="#FFD9A8",
             emit_s=0.55), rot=(R(38), 0, R(-24)))
    torus((0.85, 0.05, 0.8), 0.14, 0.018, mat("Steth", "#2A2E36", rough=0.6),
          rot=(0, 0, 0))
    cyl((0.95, 0.55, 0.84), 0.06, 0.1, mat("Coffee", "#E8E2D2", rough=0.5),
        verts=16)
    torus((-0.75, -0.05, 0.8), 0.11, 0.014, mat("MagRing", "#8A6A2A",
                                                metal=0.8, rough=0.3))
    cyl((-0.62, -0.18, 0.79), 0.018, 0.22, mat("MagHandle", "#4E3826"),
        rot=(R(90), 0, R(38)), verts=10)
    shelf_props(y=2.15)
    light("SPOT", (-0.82, 0.3, 1.35), 160, "#FFD9A8", name="desk_spot")
    look_at(OBJS["desk_spot"], (0.15, 0.3, 0.82))
    light("SUN", (3.5, 3.0, 2.6), 0.4, "#8FB4D8", rot=(R(52), 0, R(138)))
    dust(26)


def macro_base(bg="#0E1A24", floor_col="#16222E"):
    plane((0, 3.2, 2.2), (14, 8), mat("MacroBG", bg, rough=1.0, noise=0.4,
                                      noise_scale=3), rot=(R(90), 0, 0))
    plane((0, 1.0, -0.02), (12, 7), mat("MacroFloor", floor_col, rough=0.9,
                                         noise=0.5, noise_scale=5))


def build_void():
    macro_base("#0A141E", "#0E1A24")
    build_virus((0, 0.2, 1.3), scale=1.5)
    dust(70, spread=(4.5, 3, 3), center=(0, 0.3, 1.3), col="#FFD9C0")
    light("POINT", (-1.6, -1.4, 2.2), 90, "#FF8A7A", name="void_key")
    light("SUN", (3.0, 2.5, 2.6), 0.7, "#7FA8C9", rot=(R(52), 0, R(132)))


def build_organs():
    macro_base("#10202C", "#14262E")
    mint = mat("OrganMint", "#5ED8B8", rough=0.35, emit="#38D6B0", emit_s=0.85,
               noise=0.25)
    pink = mat("OrganPink", "#E88CA0", rough=0.4, emit="#D86B8A", emit_s=0.5,
               noise=0.3)
    # jantung, paru, hati, ginjal di depan siluet
    sph((-0.44, 0.25, 1.42), (0.14, 0.11, 0.17), pink, name="heart")
    cone((-0.44, 0.25, 1.21), 0.1, 0.02, 0.2, pink, rot=(R(180), 0, 0))
    sph((-0.62, 0.3, 1.66), (0.24, 0.14, 0.34), mint, name="lung_l")
    sph((0.62, 0.3, 1.66), (0.24, 0.14, 0.34), mint, name="lung_r")
    sph((0.3, 0.28, 1.18), (0.34, 0.14, 0.16),
        mat("Liver", "#A85B6B", rough=0.4, emit="#8E4A5A", emit_s=0.4, noise=0.3),
        name="liver")
    sph((-0.42, 0.3, 0.95), (0.11, 0.09, 0.17), mint, name="kidney_l")
    sph((0.42, 0.3, 0.95), (0.11, 0.09, 0.17), mint, name="kidney_r")
    build_virus((-1.7, -0.1, 1.6), scale=0.85)
    dust(50, col="#BFE8DC")
    light("POINT", (-1.8, -1.6, 2.4), 110, "#BFE8DC", name="org_key")
    light("SUN", (3.0, 2.5, 2.6), 0.6, "#7FA8C9", rot=(R(52), 0, R(132)))


def build_brain_set(infect0=0.0):
    macro_base("#101826", "#141E2A")
    build_brain((0, 0.15, 1.38), scale=1.35, infect=infect0)
    build_virus((0, -0.35, 0.55), scale=1.05)
    dust(56, col="#CFE0F2")
    light("POINT", (-1.9, -1.7, 2.5), 130, "#FFE2C8", name="brain_key")
    light("SUN", (3.2, 2.6, 2.4), 0.8, "#8FB4D8", rot=(R(54), 0, R(134)))


def build_skin():
    # penampang berlapis: epidermis, dermis, lemak, otot, saraf
    layers = [("#E8C7A6", 2.15, 0.34), ("#D88A94", 1.72, 0.52),
              ("#E8C95E", 1.28, 0.38), ("#A83A44", 0.82, 0.55),
              ("#6B3A52", 0.34, 0.42)]
    for i, (c, z, h) in enumerate(layers):
        box((0, 0.85, z), (4.6, 1.5, h),
            mat(f"SkinLayer{i}", c, rough=0.75, noise=0.55, noise_scale=7),
            bevel=0.05)
    # pori + rambut halus di permukaan
    pore = mat("Pore", "#8A6A52", rough=0.9)
    hair = mat("HairFine", "#3A2E26", rough=0.9)
    for i in range(26):
        x = random.uniform(-2.0, 2.0)
        cyl((x, 0.25, 2.34), 0.035, 0.03, pore, verts=10)
        cyl((x + 0.05, 0.25, 2.46), 0.008, 0.26, hair,
            rot=(R(random.uniform(-14, 14)), 0, R(random.uniform(-14, 14))),
            verts=6)
    # serat otot foreground
    fiber = mat("MuscleFiber", "#C44A56", rough=0.6, noise=0.4)
    for i in range(12):
        cyl((-1.9 + i * 0.34, -0.55, 0.75), 0.07, 1.15, fiber,
            rot=(R(88), 0, R(random.uniform(-8, 8))), verts=12)
    # gumpalan lemak
    fat = mat("Fat", "#F2D97A", rough=0.55, noise=0.35)
    for i in range(14):
        ico((random.uniform(-2.0, 2.0), random.uniform(-0.2, 0.5), 1.28),
            (0.17, 0.15, 0.15), fat, subdiv=2)
    build_virus((-1.5, 0.1, 1.95), scale=0.95, ghost=True)
    light("POINT", (-1.8, -1.8, 2.8), 150, "#FFE2C8", name="skin_key")
    light("SUN", (3.0, 2.5, 2.6), 0.6, "#E8A8B8", rot=(R(52), 0, R(132)))
    dust(40, col="#FFE2C8")


def build_vessel():
    macro_base("#1E1420", "#241826")
    # pembuluh darah: tabung merah transparan miring
    vessel_m = mat("Vessel", "#8E1E2E", rough=0.3, alpha=0.5,
                   emit="#6B1220", emit_s=0.5)
    cyl((-0.55, 0.55, 1.15), 0.52, 3.6, vessel_m, rot=(0, R(90), R(8)),
        verts=28, name="vessel_tube")
    rbc = mat("RBC", "#C82E3E", rough=0.45, noise=0.25)
    OBJS["rbcs"] = []
    for i in range(34):
        c = sph((-2.1 + (i % 12) * 0.37, 0.55 + random.uniform(-0.28, 0.28),
                 1.15 + random.uniform(-0.3, 0.3)),
                (0.13, 0.13, 0.05), rbc, seg=16)
        c.rotation_euler = (R(random.uniform(0, 90)), R(random.uniform(0, 90)), 0)
        OBJS["rbcs"].append(c)
    # sel ronda imun + senter
    OBJS["patrols"] = []
    for i in range(3):
        grp = bpy.data.objects.new(f"patrol{i}", None)
        grp.location = (-1.3 + i * 1.25, -0.05, 0.62)
        bpy.context.collection.objects.link(grp)
        body = ico((0, 0, 0.16), (0.17, 0.16, 0.18),
                   mat(f"Immune{i}", "#F2EFE6", rough=0.6, noise=0.3), subdiv=3)
        cap = cone((0, 0, 0.34), 0.13, 0.05, 0.12,
                   mat(f"PatrolCap{i}", "#2F5D8E", rough=0.7))
        torch = cyl((0.2, -0.08, 0.14), 0.035, 0.16,
                    mat(f"Torch{i}", "#3A3F46", metal=0.6, rough=0.4),
                    rot=(0, R(90), 0), verts=10)
        beam = cone((0.55, -0.08, 0.14), 0.3, 0.03, 0.62,
                    mat(f"Beam{i}", "#FFE8A8", alpha=0.32, emit="#FFD97A",
                        emit_s=1.8), rot=(0, R(-90), 0), verts=18)
        for p in (body, cap, torch, beam):
            p.parent = grp
        OBJS["patrols"].append(grp)
    # serat tempat bersembunyi + virus
    fiber = mat("HideFiber", "#7A4A5E", rough=0.8, noise=0.45)
    for i in range(7):
        cyl((0.75 + i * 0.16, 0.15, 0.55), 0.055, 1.0, fiber,
            rot=(R(random.uniform(-10, 10)), 0, R(random.uniform(-10, 10))),
            verts=10)
    build_virus((0.95, -0.25, 0.5), scale=0.8, ghost=True)
    light("POINT", (-1.9, -1.8, 2.6), 140, "#FFD9C8", name="ves_key")
    light("SUN", (3.0, 2.5, 2.6), 0.55, "#C98AA8", rot=(R(52), 0, R(132)))
    dust(40, col="#F2C8D8")


def build_nerve_in():
    macro_base("#14202C", "#182634")
    # ujung saraf: bulatan + terowongan bermanik ke belakang
    nerve_m = mat("Nerve", "#E8D98A", rough=0.45, noise=0.3,
                  emit="#C9B45E", emit_s=0.4)
    sph((0, 0.55, 1.25), (0.42, 0.4, 0.42), nerve_m, name="nerve_end")
    for i in range(6):
        torus((0, 0.95 + i * 0.42, 1.25), 0.34 - i * 0.012, 0.085, nerve_m,
              rot=(0, 0, 0))
    cyl((0, 1.9, 1.25), 0.26, 2.6, mat("Axon", "#8FD3FF", alpha=0.4,
                                       rough=0.25, emit="#5EA8DE", emit_s=0.8),
        rot=(R(90), 0, 0), verts=22)
    build_virus((0, -0.55, 1.25), scale=0.85)
    light("POINT", (-1.7, -1.7, 2.5), 130, "#FFE8BC", name="nerve_key")
    light("SUN", (3.0, 2.5, 2.6), 0.6, "#8FD3FF", rot=(R(52), 0, R(132)))
    dust(44, col="#CFE8F5")


def build_map():
    macro_base("#12222E", "#162A36")
    # garis saraf bercahaya betis->kepala di depan siluet aktor
    pts = [(-0.32, 0.45, 0.28), (-0.3, 0.45, 0.85), (-0.12, 0.45, 1.25),
           (0.0, 0.45, 1.65), (0.0, 0.45, 2.05)]
    nerve_m = mat("MapNerve", "#8FD3FF", emit="#5EA8DE", emit_s=1.6, rough=0.4)
    for i in range(len(pts) - 1):
        a, b = Vector(pts[i]), Vector(pts[i + 1])
        mid = (a + b) / 2
        seg = cyl(tuple(mid), 0.028, (b - a).length, nerve_m, verts=10)
        seg.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
        sph(pts[i], (0.05, 0.05, 0.05), nerve_m, seg=12)
    # penggaris 2 CM/HARI
    box((0.78, 0.5, 1.15), (0.16, 0.04, 2.1),
        mat("Ruler", "#E8D98A", rough=0.7, noise=0.2))
    for i in range(10):
        box((0.72, 0.47, 0.28 + i * 0.2), (0.09, 0.02, 0.018),
            mat(f"RulerTick{i}", "#3A3428"))
    text_obj("2 CM/HARI", (0.95, 0.42, 2.32), 0.16,
             mat("RulerInk", "#FFE8A8", emit="#FFD97A", emit_s=0.9),
             rot=(R(90), 0, 0))
    # otak kecil di kepala + virus naik
    build_brain((0, 0.45, 2.18), scale=0.52, infect=0.0)
    build_virus(pts[0], scale=0.55)
    # antibodi Y + palang (S35)
    ab_m = mat("Antibody", "#38D6B0", emit="#38D6B0", emit_s=1.1, rough=0.4)
    OBJS["antibodies"] = []
    for i in range(5):
        grp = bpy.data.objects.new(f"ab{i}", None)
        grp.location = (-0.75 + i * 0.16, 0.1, 0.62 + (i % 2) * 0.14)
        bpy.context.collection.objects.link(grp)
        stem = cyl((0, 0, -0.09), 0.03, 0.2, ab_m, verts=10)
        arm_l = cyl((-0.07, 0, 0.07), 0.028, 0.2, ab_m, rot=(0, R(38), 0),
                    verts=10)
        arm_r = cyl((0.07, 0, 0.07), 0.028, 0.2, ab_m, rot=(0, R(-38), 0),
                    verts=10)
        cap = cone((0, 0, 0.24), 0.09, 0.03, 0.09,
                   mat(f"AbCap{i}", "#2F5D8E", rough=0.7))
        for p in (stem, arm_l, arm_r, cap):
            p.parent = grp
        grp.scale=(0.01,0.01,0.01)
        OBJS["antibodies"].append(grp)
    bam = mat("Barrier", "#B89A5E", rough=0.85, noise=0.4)
    bar0 = cyl((-0.28, 0.32, 0.72), 0.035, 0.95, bam, rot=(0, R(90), 0), verts=10,
        name="barrier")
    bar0.scale = (0.01, 0.01, 0.01)
    light("POINT", (-1.9, -1.8, 2.6), 140, "#D8F2E8", name="map_key")
    light("SUN", (3.0, 2.5, 2.6), 0.6, "#8FD3FF", rot=(R(52), 0, R(132)))
    dust(40, col="#CFE8F5")


def build_micro():
    macro_base("#1A2432", "#1E2A3A")
    build_virus((0, 0.2, 1.15), scale=1.25)
    # molekul sabun: kepala bulat + ekor
    OBJS["soaps"] = []
    head_m = mat("SoapHead", "#8FD3FF", rough=0.35, emit="#5EA8DE", emit_s=0.9)
    tail_m = mat("SoapTail", "#F2D97A", rough=0.55, emit="#E8C95E", emit_s=0.5)
    for i in range(16):
        a = i / 16 * 2 * math.pi
        grp = bpy.data.objects.new(f"soap{i}", None)
        grp.location = (math.cos(a) * 1.15, 0.2 + math.sin(a) * 0.35,
                        1.15 + math.sin(a * 2) * 0.4)
        bpy.context.collection.objects.link(grp)
        hd = sph((0, 0, 0), (0.09, 0.09, 0.09), head_m, seg=16)
        tl = cyl((0.14, 0, 0), 0.028, 0.24, tail_m, rot=(0, R(90), 0), verts=8)
        hd.parent = grp; tl.parent = grp
        grp.rotation_euler = (0, 0, a + math.pi)
        OBJS["soaps"].append(grp)
    # gelembung
    bub = mat("Bubble", "#CFEAF5", alpha=0.28, rough=0.08)
    for i in range(12):
        sph((random.uniform(-1.8, 1.8), random.uniform(-0.5, 0.8),
             random.uniform(0.4, 2.1)),
            (r := random.uniform(0.1, 0.3), r, r), bub, seg=18)
    light("POINT", (-1.8, -1.8, 2.6), 150, "#D8F2FF", name="micro_key")
    light("SUN", (3.0, 2.5, 2.6), 0.6, "#8FD3FF", rot=(R(52), 0, R(132)))
    dust(44, col="#D8F2FF")


def build_calf():
    room(wall="#2A3542", floor="#43301F")
    planks()
    calendar((1.15, 2.24, 1.95))
    wall_clock((-1.35, 2.24, 2.3))
    window_unit((-1.95, 2.26, 1.8))
    lamp_petromak((-1.25, -0.5, 0.0))
    # halaman kalender melintas (di-update)
    OBJS["cal_pages"] = []
    for i in range(4):
        p = plane((2.6, -0.9, 1.0), (0.85, 1.1),
                  mat(f"CalPage{i}", "#EFE6D2", rough=0.92, noise=0.15),
                  rot=(R(90), 0, R(-6)))
        OBJS["cal_pages"].append(p)
    light("SPOT", (-1.7, -0.8, 2.9), 430, "#FFD9A8", name="calf_key",
          rot=(R(40), 0, R(-22)))
    light("SUN", (3.5, 3.5, 2.6), 0.5, "#5A7FA8", rot=(R(58), 0, R(135)))
    dust(28)


# ---------- aktor billboard ----------
def actor_plane(shot, idx, spec):
    h = spec["h"]
    w = h * 512 / 768
    bpy.ops.mesh.primitive_plane_add(location=(0, 0, h / 2),
                                     rotation=(R(90), 0, 0))
    o = bpy.context.object
    o.dimensions = (w, h, 0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    m = bpy.data.materials.new(f"Actor{shot}_{idx}")
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.85
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.interpolation = "Linear"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    if hasattr(m, "surface_render_method"):
        m.surface_render_method = "DITHERED"
    if hasattr(m, "blend_method"):
        m.blend_method = "CLIP"
    if hasattr(m, "shadow_method"):
        m.shadow_method = "CLIP"
    o.data.materials.append(m)
    o.name = f"actor{idx}"
    OBJS[f"actor{idx}"] = o
    OBJS[f"actor{idx}_tex"] = tex
    return o


def set_actor_frame(shot, idx, frame):
    path = os.path.join(HERE, "sprites", f"S{shot:02d}_a{idx}_{frame:04d}.png")
    tex = OBJS[f"actor{idx}_tex"]
    img = bpy.data.images.load(path, check_existing=False)
    old = tex.image
    tex.image = img
    if old:
        bpy.data.images.remove(old)


def setup_render(samples):
    sc = bpy.context.scene
    sc.render.engine = ("BLENDER_EEVEE_NEXT" if bpy.app.version >= (4, 2, 0)
                        else "BLENDER_EEVEE")
    sc.render.resolution_x = 1080
    sc.render.resolution_y = 1920
    sc.render.resolution_percentage = int(os.environ.get("V9_RES_PCT", "100"))
    sc.render.fps = 30
    sc.render.image_settings.file_format = "PNG"
    ee = sc.eevee
    ee.taa_render_samples = samples
    if bpy.app.version >= (4, 2, 0):
        ee.use_raytracing = False
        ee.shadow_ray_count = 1
        ee.shadow_step_count = 6
        ee.use_shadow_jitter_viewport = True
    else:
        ee.use_bloom = False
        ee.use_gtao = False
        ee.shadow_cube_size = "512"
        ee.shadow_cascade_size = "512"
        ee.use_soft_shadows = True
    sc.view_settings.view_transform = "Filmic"
    sc.view_settings.look = "Medium High Contrast"
    sc.view_settings.exposure = 0.3
    world = bpy.data.worlds.new("V9World")
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = srgb("#22344A")
    bg.inputs["Strength"].default_value = 1.05
    return sc


def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()
    for coll in (bpy.data.meshes, bpy.data.curves, bpy.data.materials,
                 bpy.data.lights, bpy.data.cameras, bpy.data.textures):
        for item in list(coll):
            if item.users == 0:
                coll.remove(item)
    OBJS.clear()


SET_BUILDERS = {
    "void": build_void, "organs": build_organs,
    "brain": lambda: build_brain_set(0.0),
    "home": lambda: build_home(False), "home_bed": lambda: build_home(True),
    "book": build_book, "alley": lambda: build_alley(False),
    "alley_dawn": lambda: build_alley(True), "calf": build_calf,
    "skin": build_skin, "vessel": build_vessel, "nerve_in": build_nerve_in,
    "map": build_map, "pos": lambda: build_pos(False),
    "pos_ext": build_pos_ext, "pos_floor": lambda: build_pos(False),
    "village": build_village, "wash": lambda: build_wash(False),
    "wash_macro": lambda: build_wash(True), "vaccine": build_vaccine,
    "terrace": build_terrace, "micro": build_micro,
}


def build_shot(shot, samples):
    clear_scene()
    sc = setup_render(samples)
    spec = SH.SHOTS[shot]
    SET_BUILDERS[spec["set"]]()
    # properti khusus per shot
    if shot in (4, 36):
        glass_cup((-0.55, -0.55, 0.77), scale=2.3)
        table((-0.55, -0.55, 0), r=0.42)
    if shot in (21, 22):
        glass_cup((-0.05, 0.55, 0.95), scale=1.0)
    if shot == 24:
        glass_cup((0.1, 0.65, 0.62), scale=1.0)
    if shot in (7, 27):
        build_dog((2.4, 0.4, 0), scale=0.92)
        # seikat kayu di bahu darto S07
        if shot == 7:
            wood = mat("Firewood", "#7A5A3E", rough=0.9, noise=0.45)
            for i in range(5):
                cyl((0, 0, 0), 0.045, 0.85, wood, rot=(0, R(90), 0),
                    verts=10, name=f"wood{i}" if i == 0 else None)
    if shot == 16:
        cyl((0.42, 0.55, 0.95), 0.018, 0.2,
            mat("Thermo", "#E8ECEA", rough=0.3), rot=(0, R(55), 0), verts=10,
            name="thermo")
        text_obj("37,8°C", (0.75, 0.4, 1.5), 0.2,
                 mat("ThermoInk", "#FF8A7A", emit="#FF6B5E", emit_s=1.0),
                 rot=(R(90), 0, 0), name="thermo_text")
    if shot == 19:
        build_virus((0.9, 1.95, 1.5), scale=3.4, name="shadow_virus")
        for o in OBJS["shadow_virus"].children:
            for ms in o.data.materials:
                bsdf = ms.node_tree.nodes["Principled BSDF"]
                bsdf.inputs["Base Color"].default_value = srgb("#14101C")
                key = ("Emission Color" if "Emission Color" in bsdf.inputs
                       else "Emission")
                bsdf.inputs[key].default_value = srgb("#3A1030")
                bsdf.inputs["Emission Strength"].default_value = 0.4
    if shot == 25:
        text_obj("59.000", (0, 0.9, 2.35), 0.42,
                 mat("Num59", "#FFD97A", emit="#FFB45A", emit_s=1.6),
                 rot=(R(90), 0, 0), name="num59")
    if shot == 26:
        torus((0, 0.85, 1.55), 0.62, 0.045,
              mat("TimerRing", "#FFD97A", emit="#FFB45A", emit_s=1.8),
              rot=(R(90), 0, 0), name="timer_ring")
        text_obj("9:00", (0, 0.8, 1.55), 0.34,
                 mat("Timer9Ink", "#FFE8BC", emit="#FFD97A", emit_s=1.2),
                 rot=(R(90), 0, 0), name="timer9")
        lamp_petromak((0, 0.85, 0.55), name="lantern26")
    if shot == 33:
        cyl((0.55, 1.25, 0.98), 0.04, 0.16,
            mat("VialTray", "#DCEEF2", rough=0.2, alpha=0.95), verts=14,
            name="vial_tray")
    if shot == 34:
        # spuit di tangan rani
        grp = bpy.data.objects.new("syringe", None)
        grp.location = (0.15, 0.55, 1.12)
        bpy.context.collection.objects.link(grp)
        barrel = cyl((0, 0, 0), 0.032, 0.3,
                     mat("SyrBarrel", "#E8F2F5", alpha=0.85, rough=0.25),
                     rot=(0, R(90), 0), verts=14)
        needle = cyl((-0.24, 0, 0), 0.006, 0.2,
                     mat("Needle", "#C9D4DA", metal=0.9, rough=0.25),
                     rot=(0, R(90), 0), verts=8)
        plunger = cyl((0.2, 0, 0), 0.02, 0.12,
                      mat("Plunger", "#2FA39A", rough=0.5), rot=(0, R(90), 0),
                      verts=10)
        for p in (barrel, needle, plunger):
            p.parent = grp
        OBJS["syringe"] = grp
        text_obj("VAKSIN + RIG", (0.35, 1.15, 0.98), 0.11,
                 mat("SyrInk", "#1E5B4E"), rot=(R(90), 0, 0))
    if shot == 37:
        glass_cup((0.0, 0.15, 0.77), scale=1.0)
        table((0.0, 0.15, 0), r=0.4)
        plane((0, 1.9, 1.5), (3.4, 1.5),
              mat("EndCard", "#12242E", rough=0.9, emit="#1E3A4A",
                  emit_s=0.5), rot=(R(90), 0, 0), name="endcard")
        text_obj("CUCI · VAKSIN", (0, 1.82, 1.62), 0.34,
                 mat("EndInk", "#FFE8BC", emit="#FFD97A", emit_s=1.4),
                 rot=(R(90), 0, 0), name="endtext")
        text_obj("bergerak lebih cepat", (0, 1.82, 1.22), 0.17,
                 mat("EndInk2", "#CFE8DC", emit="#9AD1C8", emit_s=0.9),
                 rot=(R(90), 0, 0), name="endtext2")
        build_virus((1.5, 0.7, 0.65), scale=0.75, ghost=True)
    for i, a in enumerate(spec["actors"]):
        actor_plane(shot, i, a)
    # kamera
    cam_data = bpy.data.cameras.new("Cam")
    cam_data.sensor_fit = "VERTICAL"
    cam_data.sensor_height = 24.0
    cam = bpy.data.objects.new("Cam", cam_data)
    bpy.context.collection.objects.link(cam)
    sc.camera = cam
    OBJS["cam"] = cam
    return sc


def ease(t):
    return SH.E(t)


def update_shot(shot, t):
    spec = SH.SHOTS[shot]
    for i, a in enumerate(spec["actors"]):
        o = OBJS[f"actor{i}"]
        x, y, z = a["pos"](t)
        o.location = (x, y, z + a["h"] / 2)
        o.scale.x = -1 if a.get("flip") else 1
    pos, target, fov = spec["cam"](t)
    # 9:16 sempit horizontal: mundur kamera + lebarkan fov
    pos = tuple(target[i] + (pos[i] - target[i]) * 1.55 for i in range(3))
    fov = min(62, fov + 13)
    cam = OBJS["cam"]
    cam.location = pos
    look_at(cam, target)
    cam.data.lens = 12.0 / math.tan(math.radians(fov) / 2)
    v = OBJS.get("virus")
    # --- animasi khusus ---
    if shot == 1 and v:
        v.location = (math.sin(t * 5) * 0.12, 0.2 - t * 0.15, 1.3 + math.sin(t * 7) * 0.06)
        v.rotation_euler = (R(18) * math.sin(t * 3), R(t * 55), R(-12 + t * 24))
        s = 1.15 + t * 0.55
        v.scale = (s, s, s)
    elif shot == 2 and v:
        x = SH.L(-1.7, 1.8, ease(t))
        v.location = (x, -0.1, 1.55 + math.sin(t * 18) * 0.14)
        v.rotation_euler = (0, R(90), R(90))
        pulse = 1 + math.sin(t * 40) * 0.05
        for n in ("heart", "lung_l", "lung_r"):
            if n in OBJS:
                OBJS[n].scale = (pulse, pulse, pulse)
    elif shot in (3, 15):
        br = OBJS.get("brain")
        if br:
            br.rotation_euler = (0, 0, R(-14 + t * 30))
        if v:
            hit = 0.62 if shot == 15 else 0.45
            u = SH.seg(t, 0, hit)
            v.location = (SH.L(0.7, 0.0, u), SH.L(-0.7, 0.05, u),
                          SH.L(0.35, 0.72, u))
            v.rotation_euler = (R(-38), 0, R(18 * (1 - u)))
        m = OBJS.get("brain_mat")
        if m:
            bsdf = m.node_tree.nodes["Principled BSDF"]
            key = ("Emission Color" if "Emission Color" in bsdf.inputs
                   else "Emission")
            bsdf.inputs[key].default_value = srgb("#FF1E42")
            bsdf.inputs["Emission Strength"].default_value = \
                0.75 * SH.seg(t, 0.45, 1.0)
    elif shot in (4, 36):
        g = OBJS.get("glass")
        if g:
            g.rotation_euler = (0, 0, R(math.sin(t * 30) * (1.6 if shot == 4 else 0.5)))
    elif shot == 5:
        fl = OBJS.get("petromak_flame")
        li = OBJS.get("petromak_light")
        shrink = 1 - SH.seg(t, 0.25, 1.0) * 0.82
        if fl:
            fl.scale = (shrink, shrink, shrink * (1 + math.sin(t * 55) * 0.14))
        if li:
            li.data.energy = 26 * (0.35 + 0.65 * shrink)
    elif shot == 6:
        st = OBJS.get("stamp")
        txt = OBJS.get("stamp_text")
        u = SH.seg(t, 0.1, 0.24)
        if st:
            st.location.z = SH.L(1.75, 0.94, u) + (SH.seg(t, 0.3, 0.55) * 0.85)
            st.rotation_euler = (0, 0, R(-9))
        if txt:
            txt.scale = (1, 1, 1) if t > 0.24 else (0.01, 0.01, 0.01)
        pg = OBJS.get("page_r")
        if pg:
            pg.rotation_euler = (0, R(4) - SH.seg(t, 0.6, 0.95) * R(38), 0)
    elif shot in (7, 27):
        dog = OBJS.get("dog")
        bite_t = 0.62
        if dog:
            if t < 0.42:
                dog.location = (2.4, 0.4, 0)
            elif t < bite_t:
                u = SH.seg(t, 0.42, bite_t)
                tx = -0.55 if shot == 27 else -0.35
                dog.location = (SH.L(1.7, tx + 0.62, u), 0.4,
                                math.sin(u * math.pi) * 0.34)
            elif t < 0.78:
                dog.location = ((-0.55 if shot == 27 else -0.35) + 0.62, 0.4, 0.12)
                dog.rotation_euler = (0, R(-14), 0)
            else:
                u = SH.seg(t, 0.78, 1.0)
                dog.location = (SH.L(0.3, 2.6, u), 0.55,
                                abs(math.sin(u * 22)) * 0.09)
                dog.rotation_euler = (0, R(180), 0)
            tail = OBJS.get("dog_tail")
            if tail:
                tail.rotation_euler = (0, R(-38), R(math.sin(t * 46) * 22))
        if shot == 7:
            ax, ay, az = spec["actors"][0]["pos"](t)
            for i in range(5):
                w = OBJS.get(f"wood{i}")
                if w:
                    w.location = (ax + 0.3, ay + 0.12, az + 1.52 + (i % 2) * 0.09)
                    w.rotation_euler = (0, R(90), R(i * 4 - 8))
    elif shot in (8, 17):
        pages = OBJS.get("cal_pages", [])
        for i, p in enumerate(pages):
            a = 0.12 + i * 0.21
            u = SH.seg(t, a, a + 0.17)
            p.location = (SH.L(2.6, -2.6, u), -0.9, 1.0 + math.sin(u * math.pi) * 0.35)
            p.rotation_euler = (R(90), R(u * 130), R(-6))
    elif shot == 9 and v:
        u = ease(t)
        v.location = (SH.L(-1.5, 0.85, u), SH.L(0.1, -0.15, u),
                      SH.L(1.95, 0.82, u) + math.sin(t * 26) * 0.05)
        v.rotation_euler = (R(72), 0, R(-64))
    elif shot == 10:
        if v:
            dodge = SH.seg(t, 0.3, 0.5) - SH.seg(t, 0.72, 0.92)
            v.location = (SH.L(0.2, 1.35, ease(t)), -0.25 - dodge * 0.22,
                          0.5 + math.sin(t * 30) * 0.03)
            v.rotation_euler = (0, R(90), R(90))
        for i, p in enumerate(OBJS.get("patrols", [])):
            p.location.x = -1.3 + i * 1.25 + math.sin(t * 9 + i * 2.1) * 0.34
            p.rotation_euler = (0, 0, R(math.sin(t * 13 + i) * 9))
        for i, c in enumerate(OBJS.get("rbcs", [])):
            c.location.x += 0.0
            c.location.x = -2.1 + ((i % 12) * 0.37 + t * 1.5) % 4.4
    elif shot == 11 and v:
        u = ease(t)
        v.location = (0, SH.L(-0.85, 0.35, u), 1.25)
        v.rotation_euler = (R(62), 0, R(24))
        s = 0.85 - u * 0.25
        v.scale = (s, s, s)
    elif shot in (12, 35):
        pts = [(-0.32, 0.45, 0.28), (-0.3, 0.45, 0.85), (-0.12, 0.45, 1.25),
               (0.0, 0.45, 1.65), (0.0, 0.45, 2.0)]
        if shot == 12:
            u = ease(t) * (len(pts) - 1)
        else:
            u = min(1.15, ease(t) * 1.5)
        i = min(len(pts) - 2, int(u))
        f = u - i
        if v:
            v.location = tuple(SH.L(pts[i][k], pts[i + 1][k], f) for k in range(3))
            v.rotation_euler = (R(-24), 0, 0)
        if shot == 35:
            for j, ab in enumerate(OBJS.get("antibodies", [])):
                ab.scale = (1, 1, 1)
                au = SH.seg(t, 0.15 + j * 0.07, 0.55 + j * 0.07)
                ab.location = (SH.L(-0.75 + j * 0.16, -0.52 + j * 0.13, au),
                               SH.L(0.1, 0.3, au), 0.62 + (j % 2) * 0.14)
                ab.rotation_euler = (0, 0, R(math.sin(t * 20 + j) * 7))
            bar = OBJS.get("barrier")
            if bar:
                bar.scale = (1, 1, 1)
                bar.location.z = SH.L(1.55, 0.98, SH.seg(t, 0.45, 0.75))
    elif shot == 13:
        pass  # papan bulan di scene statis; cahaya berubah via key
        key = OBJS.get("key")
    elif shot == 14:
        h2 = OBJS.get("clock_min")
        if h2:
            h2.rotation_euler = (0, 0, -t * R(300) * (1 - SH.seg(t, 0.8, 1)))
    elif shot == 18:
        h2 = OBJS.get("clock_min")
        if h2:
            h2.rotation_euler = (0, 0, -t * R(720))
        sun = None
    elif shot == 19:
        sv = OBJS.get("shadow_virus")
        if sv:
            u = ease(t)
            sv.location = (SH.L(1.15, -0.15, u), 1.95, SH.L(1.15, 1.72, u))
            s = 2.4 + u * 1.7
            sv.scale = (s, s * 0.35, s)
            sv.rotation_euler = (0, 0, R(-16 + t * 20))
    elif shot in (21, 22):
        g = OBJS.get("glass")
        if g:
            if shot == 21:
                u = SH.seg(t, 0.45, 1.0)
                g.location = (SH.L(-0.05, -0.28, u), 0.55, SH.L(0.95, 1.52, u))
            else:
                if t < 0.55:
                    g.location = (-0.28, 0.55, 1.56 + math.sin(t * 60) * 0.012)
                    g.rotation_euler = (0, 0, R(math.sin(t * 66) * 7))
                else:
                    u = SH.seg(t, 0.55, 0.92)
                    g.location = (SH.L(-0.28, -0.05, u), SH.L(0.55, 0.75, u),
                                  SH.L(1.56, 0.66, u * u))
                    g.rotation_euler = (R(u * 78), 0, R(u * 40))
    elif shot == 23:
        curt = OBJS.get("window_curtain")
        if curt:
            curt.rotation_euler = (R(90), R(math.sin(t * 22) * 16 - t * 12), R(4))
            curt.location.y = 2.14 - SH.seg(t, 0.1, 0.5) * 0.3
    elif shot == 24:
        g = OBJS.get("glass")
        if g:
            u = SH.seg(t, 0.08, 0.72)
            g.location = (SH.L(0.1, -0.25, u), SH.L(0.65, -0.75, u),
                          SH.L(0.62, 0.12, u * u) + abs(math.sin(u * 9)) * 0.05 * (1 - u))
            g.rotation_euler = (R(u * 260), 0, R(u * 90))
        h2 = OBJS.get("clock_min")
        if h2 and t < 0.55:
            h2.rotation_euler = (0, 0, -t * R(160))
    elif shot == 25:
        wins = OBJS.get("village_windows", [])
        off = mat("WinOffDyn", "#1A222C", rough=0.9)
        n_off = int(ease(t) * len(wins) * 0.92)
        for i, w in enumerate(wins):
            if i < n_off and w.data.materials:
                w.data.materials[0] = off
        num = OBJS.get("num59")
        if num:
            s = 0.4 + SH.seg(t, 0.25, 0.55) * 0.6
            num.scale = (s, s, s)
    elif shot == 26:
        ring = OBJS.get("timer_ring")
        if ring:
            ring.scale = (1, 1, 1)
            ring.rotation_euler = (R(90), 0, -t * R(360))
        txt = OBJS.get("timer9")
        if txt:
            secs = max(0, int(540 * (1 - t)))
            txt.data.body = f"{secs // 60}:{secs % 60:02d}"
        fl = OBJS.get("lantern26_flame")
        if fl and t > 0.9:
            s = max(0.05, 1 - (t - 0.9) * 9)
            fl.scale = (s, s, s)
    elif shot == 27:
        pass  # anjing ditangani cabang 7/27 di atas
    elif shot == 29:
        wheel = OBJS.get("tap_wheel")
        if wheel:
            wheel.rotation_euler = (R(90), 0, SH.seg(t, 0.72, 0.92) * R(300))
        stream = OBJS.get("stream")
        if stream:
            stream.scale = (1, 1, SH.seg(t, 0.86, 1.0))
    elif shot == 30:
        soap = OBJS.get("soap")
        if soap:
            soap.location = (SH.L(0.78, 0.32, SH.seg(t, 0.08, 0.3)), 1.18,
                             1.12 + math.sin(t * 34) * 0.02)
    elif shot == 31:
        txt = OBJS.get("timer_text")
        if txt:
            secs = max(0, int(900 * (1 - SH.seg(t, 0.12, 0.96))))
            txt.data.body = f"{secs // 60:02d}:{secs % 60:02d}"
    elif shot == 32:
        if v:
            shake = SH.seg(t, 0.45, 0.8)
            v.location = (math.sin(t * 70) * 0.03 * shake, 0.2,
                          1.15 + math.cos(t * 64) * 0.03 * shake)
            s = 1.25 * (1 - SH.seg(t, 0.62, 1.0) * 0.45)
            v.scale = (s, s, s * (1 - SH.seg(t, 0.62, 1.0) * 0.3))
            v.rotation_euler = (R(t * 40), R(t * 65), 0)
        for i, sp in enumerate(OBJS.get("soaps", [])):
            a = i / 16 * 2 * math.pi
            rr = SH.L(1.15, 0.34, SH.seg(t, 0.05, 0.62))
            sp.location = (math.cos(a) * rr, 0.2 + math.sin(a) * rr * 0.32,
                           1.15 + math.sin(a * 2) * rr * 0.36)
    elif shot == 33:
        door = OBJS.get("fridge_door")
        if door:
            ang = SH.seg(t, 0.12, 0.42) * R(-72)
            door.rotation_euler = (0, 0, ang)
            door.location.x = 0.82 - math.sin(-ang) * 0.2
            door.location.y = 1.36 - (1 - math.cos(ang)) * 0.2
        vial = OBJS.get("vial_tray")
        if vial:
            u = SH.seg(t, 0.55, 0.9)
            vial.location = (SH.L(0.82, 0.1, u), SH.L(1.45, 1.28, u),
                             SH.L(1.45, 0.99, u))
    elif shot == 34:
        syr = OBJS.get("syringe")
        if syr:
            u = SH.seg(t, 0.35, 0.62)
            syr.location = (SH.L(0.32, 0.02, u), 0.55, 1.14)
            syr.rotation_euler = (0, 0, R(-6))
            if t > 0.82:
                syr.location.x += SH.seg(t, 0.82, 1.0) * 0.3
    elif shot == 37:
        if v:
            u = SH.seg(t, 0.3, 0.78)
            v.location = (SH.L(1.5, -1.6, u), 0.7, SH.L(0.65, 0.4, u))
            s = 0.75 * (1 - u * 0.75)
            v.scale = (s, s, s)
            v.rotation_euler = (0, R(90), R(90))
        for n in ("endcard", "endtext", "endtext2"):
            o = OBJS.get(n)
            if o:
                s = SH.seg(t, 0.8, 0.92)
                o.scale = (max(0.01, s), max(0.01, s), max(0.01, s))


def render_frames(shot, f0, f1, outdir, samples):
    sc = build_shot(shot, samples)
    os.makedirs(outdir, exist_ok=True)
    start, count = SH.STARTS[shot - 1], SH.FRAMES[shot - 1]
    for f in range(f0, f1 + 1):
        t = (f - start) / max(1, count - 1)
        for i in range(len(SH.SHOTS[shot]["actors"])):
            set_actor_frame(shot, i, f)
        update_shot(shot, t)
        sc.render.filepath = os.path.join(outdir, f"F{f:04d}.png")
        bpy.ops.render.render(write_still=True)
        print(f"FRAME {f} done", flush=True)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    mode = argv[0]
    if mode == "frames":
        shot, f0, f1 = int(argv[1]), int(argv[2]), int(argv[3])
        samples = int(argv[5]) if len(argv) > 5 else 8
        render_frames(shot, f0, f1, argv[4], samples)
    elif mode == "still":
        shot, frame = int(argv[1]), int(argv[2])
        samples = int(argv[4]) if len(argv) > 4 else 8
        outdir = os.path.dirname(os.path.abspath(argv[3]))
        render_frames(shot, frame, frame, outdir, samples)
        os.rename(os.path.join(outdir, f"F{frame:04d}.png"),
                  os.path.abspath(argv[3]))


if __name__ == "__main__":
    main()
