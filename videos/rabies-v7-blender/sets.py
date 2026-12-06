#!/usr/bin/env python3
"""sets.py — 4 set diorama 3D Rabies V7 persis cetak biru bagian 2 (bpy).
Set1 ruang 4.0x4.5x3.0m, Set2 kamar mandi ubin 20cm, Set3 lorong bata/asapal
basah, Set4 makro biologis. Semua koordinat meter, Z=0 lantai.
"""
import math
import os
import random

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "assets", "tex")
_M = {}


def srgb(hexstr):
    h = hexstr.lstrip("#")
    rgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
                 for c in rgb) + (1.0,)


def kelvin_rgb(k):
    """Aproksimasi warna lampu dari Kelvin (untuk light color)."""
    table = {2700: (1.0, 0.62, 0.34), 2900: (1.0, 0.68, 0.42),
             3200: (1.0, 0.76, 0.52), 4500: (1.0, 0.88, 0.74),
             6500: (0.82, 0.89, 1.0)}
    ks = sorted(table)
    if k <= ks[0]:
        return table[ks[0]]
    if k >= ks[-1]:
        return table[ks[-1]]
    for a, b in zip(ks, ks[1:]):
        if a <= k <= b:
            t = (k - a) / (b - a)
            return tuple(x + (y - x) * t for x, y in zip(table[a], table[b]))



def _alpha_mode(m, clip=False):
    """Eevee klasik: blend/shadow method. EEVEE Next 4.2+: surface_render_method
    + transparent shadow (tanpa ini alpha plane jadi magenta opaque)."""
    if bpy.app.version >= (4, 2, 0):
        try:
            m.surface_render_method = "DITHERED"
        except Exception:
            pass
        try:
            m.use_transparent_shadow = True
        except Exception:
            pass
    else:
        m.blend_method = "CLIP" if clip else "BLEND"
        m.shadow_method = "CLIP"

def mat(name, color, roughness=0.7, metallic=0.0, emission=None,
        emission_strength=1.0, alpha=1.0):
    if name in _M:
        return _M[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = srgb(color)
    b.inputs["Roughness"].default_value = roughness
    b.inputs["Metallic"].default_value = metallic
    if emission:
        b.inputs["Emission Color"].default_value = srgb(emission)
        b.inputs["Emission Strength"].default_value = emission_strength
    if alpha < 1.0:
        b.inputs["Alpha"].default_value = alpha
        _alpha_mode(m)
    _M[name] = m
    return m


def _node_mat(name):
    if name in _M:
        return _M[name], None
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    _M[name] = m
    return m, m.node_tree


def wood_floor_mat():
    """Lantai papan kayu ek gelap #2B1E16, plank bump, roughness 0.45."""
    m, nt = _node_mat("V7_WoodFloor")
    if nt is None:
        return m
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.45
    tex = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.inputs["Color1"].default_value = srgb("#2B1E16")
    brick.inputs["Color2"].default_value = srgb("#38271B")
    brick.inputs["Mortar"].default_value = srgb("#17100B")
    brick.inputs["Scale"].default_value = 1.0
    brick.inputs["Mortar Size"].default_value = 0.006
    brick.inputs["Brick Width"].default_value = 0.9
    brick.inputs["Row Height"].default_value = 0.11
    brick.offset = 0.5
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.inputs["Scale"].default_value = 22.0
    wave.inputs["Distortion"].default_value = 3.0
    wave.inputs["Detail"].default_value = 3.0
    mix = nt.nodes.new("ShaderNodeMixRGB")
    mix.blend_type = "MULTIPLY"
    mix.inputs["Fac"].default_value = 0.35
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.45
    bump.inputs["Distance"].default_value = 0.012
    nt.links.new(tex.outputs["Object"], brick.inputs["Vector"])
    nt.links.new(tex.outputs["Object"], wave.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], mix.inputs["Color1"])
    nt.links.new(wave.outputs["Color"], mix.inputs["Color2"])
    nt.links.new(mix.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def plaster_mat():
    m, nt = _node_mat("V7_PlasterWall")
    if nt is None:
        return m
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = srgb("#1D2630")
    b.inputs["Roughness"].default_value = 0.75
    tex = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 14.0
    noise.inputs["Detail"].default_value = 3.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.25
    bump.inputs["Distance"].default_value = 0.008
    nt.links.new(tex.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def wood_mat(name="V7_WoodTable", base="#33241A"):
    m, nt = _node_mat(name)
    if nt is None:
        return m
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.5
    tex = nt.nodes.new("ShaderNodeTexCoord")
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "X"
    wave.inputs["Scale"].default_value = 3.5
    wave.inputs["Distortion"].default_value = 6.0
    wave.inputs["Detail"].default_value = 4.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = srgb(base)
    ramp.color_ramp.elements[1].color = srgb("#3E2C1E")
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.35
    bump.inputs["Distance"].default_value = 0.006
    nt.links.new(tex.outputs["Object"], wave.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(wave.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def tile_mat():
    """Ubin keramik 20x20cm #2E4745 nat #182625 roughness 0.25."""
    m, nt = _node_mat("V7_BathTile")
    if nt is None:
        return m
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.25
    tex = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.inputs["Color1"].default_value = srgb("#2E4745")
    brick.inputs["Color2"].default_value = srgb("#33504D")
    brick.inputs["Mortar"].default_value = srgb("#182625")
    brick.inputs["Mortar Size"].default_value = 0.008
    brick.inputs["Brick Width"].default_value = 0.20
    brick.inputs["Row Height"].default_value = 0.20
    brick.offset = 0.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.5
    bump.inputs["Distance"].default_value = 0.01
    nt.links.new(tex.outputs["Object"], brick.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def brick_mat():
    m, nt = _node_mat("V7_AlleyBrick")
    if nt is None:
        return m
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.82
    tex = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.inputs["Color1"].default_value = srgb("#382623")
    brick.inputs["Color2"].default_value = srgb("#46302A")
    brick.inputs["Mortar"].default_value = srgb("#241A17")
    brick.inputs["Mortar Size"].default_value = 0.012
    brick.inputs["Brick Width"].default_value = 0.22
    brick.inputs["Row Height"].default_value = 0.07
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 3.0
    noise.inputs["Detail"].default_value = 4.0
    mix = nt.nodes.new("ShaderNodeMixRGB")
    mix.blend_type = "MULTIPLY"
    mix.inputs["Fac"].default_value = 0.45
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.7
    bump.inputs["Distance"].default_value = 0.02
    nt.links.new(tex.outputs["Object"], brick.inputs["Vector"])
    nt.links.new(tex.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], mix.inputs["Color1"])
    nt.links.new(noise.outputs["Color"], mix.inputs["Color2"])
    nt.links.new(mix.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def asphalt_mat():
    """Aspal basah #141920, roughness genangan 0.06 vs kering 0.65."""
    m, nt = _node_mat("V7_WetAsphalt")
    if nt is None:
        return m
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = srgb("#141920")
    tex = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 1.6
    noise.inputs["Detail"].default_value = 3.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.42
    ramp.color_ramp.elements[0].color = (0.06, 0.06, 0.06, 1)   # genangan
    ramp.color_ramp.elements[1].position = 0.62
    ramp.color_ramp.elements[1].color = (0.65, 0.65, 0.65, 1)   # kering
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.3
    bump.inputs["Distance"].default_value = 0.01
    nt.links.new(tex.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Roughness"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def glass_mat(name="V7_Glass", ior=1.51, roughness=0.03, tint="#FFFFFF"):
    if name in _M:
        return _M[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    glass = nt.nodes.new("ShaderNodeBsdfGlass")
    glass.inputs["Color"].default_value = srgb(tint)
    glass.inputs["Roughness"].default_value = roughness
    glass.inputs["IOR"].default_value = ior
    # Eevee klasik: Glass BSDF murni menghitam; campur Transparent via
    # Fresnel agar jernih tembus pandang, tepi tetap reflektif kaca.
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp.inputs["Color"].default_value = srgb(tint)
    fres = nt.nodes.new("ShaderNodeFresnel")
    fres.inputs["IOR"].default_value = ior
    mix = nt.nodes.new("ShaderNodeMixShader")
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 0.38
    nt.links.new(fres.outputs["Fac"], mul.inputs[0])
    nt.links.new(mul.outputs["Value"], mix.inputs["Fac"])
    nt.links.new(transp.outputs["BSDF"], mix.inputs[1])
    nt.links.new(glass.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    _alpha_mode(m)
    try:
        m.use_screen_refraction = True
    except Exception:
        pass
    _M[name] = m
    return m


def image_mat(name, path, emission_strength=0.0, alpha_clip=False,
              sequence=False, frame_offset=0, frames=1):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.85
    if hasattr(b.inputs, "get") and "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = 0.1
    tex = nt.nodes.new("ShaderNodeTexImage")
    img = bpy.data.images.load(path)
    if sequence:
        img.source = "SEQUENCE"
        tex.image_user.frame_duration = frames
        tex.image_user.frame_offset = frame_offset
        tex.image_user.use_auto_refresh = True
    tex.image = img
    nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    if emission_strength:
        b.inputs["Emission Strength"].default_value = emission_strength
        nt.links.new(tex.outputs["Color"], b.inputs["Emission Color"])
    nt.links.new(tex.outputs["Alpha"], b.inputs["Alpha"])
    if alpha_clip:
        _alpha_mode(m, clip=True)
        if bpy.app.version < (4, 2, 0):
            m.alpha_threshold = 0.5
    else:
        _alpha_mode(m)
    return m


# ---------------------------------------------------------------- geometri
def box(name, loc, dims, material, rot=(0, 0, 0), bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o = bpy.context.active_object
    o.name = name
    o.dimensions = dims
    o.rotation_euler = rot
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        mod = o.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 3
    if material:
        o.data.materials.append(material)
    return o


def cyl(name, loc, radius, depth, material, rot=(0, 0, 0), vertices=32,
        radius2=None):
    if radius2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius,
                                            depth=depth, location=loc)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=vertices, radius1=radius,
                                        radius2=radius2, depth=depth,
                                        location=loc)
    o = bpy.context.active_object
    o.name = name
    o.rotation_euler = rot
    if material:
        o.data.materials.append(material)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def sphere(name, loc, scale, material, segments=32):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=24,
                                        radius=1.0, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    if material:
        o.data.materials.append(material)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def tube(name, p1, p2, r1, r2, material, vertices=20):
    p1, p2 = Vector(p1), Vector(p2)
    d = p2 - p1
    o = cyl(name, (p1 + p2) / 2, r1, d.length, material, vertices=vertices,
            radius2=r2)
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    return o


def plane(name, loc, size, material, rot=(math.radians(90), 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.dimensions = (size[0], size[1], 0)
    o.rotation_euler = rot
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if material:
        o.data.materials.append(material)
    return o


def text_plane(name, texfile, loc, width, rot=(math.radians(90), 0, 0),
               emission=1.6):
    path = os.path.join(TEX, texfile)
    img = bpy.data.images.load(path)
    aspect = img.size[1] / img.size[0]
    m = image_mat(name + "Mat", path, emission_strength=emission)
    o = plane(name, loc, (width, width * aspect), m, rot=rot)
    o.visible_shadow = False
    return o


def light(name, loc, ltype, energy, kelvin, rot=(0, 0, 0), spot_deg=None,
          radius=0.1):
    data = bpy.data.lights.new(name, ltype)
    data.energy = energy
    data.color = kelvin_rgb(kelvin)
    if ltype == "SPOT":
        data.spot_size = math.radians(spot_deg or 52)
        data.spot_blend = 0.45
        data.shadow_soft_size = radius
    elif ltype == "POINT":
        data.shadow_soft_size = radius
    elif ltype == "AREA":
        data.shape = "RECTANGLE"
        data.size = 1.2
        data.size_y = 1.6
    o = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = rot
    return o


def sprite_plane(name, path, loc, sequence=False, frame_offset=0, frames=1):
    """Plane karakter 2.0m Alpha Clip cast shadow nyata (cetak biru 1.2)."""
    m = image_mat(name + "Mat", path, alpha_clip=True, emission_strength=0.06, sequence=sequence,
                  frame_offset=frame_offset, frames=frames)
    o = plane(name, loc, (2.0, 2.0), m)
    return o


# ---------------------------------------------------------------- Set 1
def build_set1(sofa=False, clinic=False, chair=(0.35, 0.32)):
    """Ruang 4.0x4.5x3.0m: lantai kayu, dinding #1D2630, meja h0.75,
    lampu gantung spot 2900K 180W 52° z2.15, jendela venetian 6500K 45W
    di Y+1.80, rak 14 buku, sofa #2A3644."""
    objs = {}
    floor = plane("Set1_Floor", (0, 0.25, 0), (4.0, 4.5), wood_floor_mat(),
                  rot=(0, 0, 0))
    wall_m = plaster_mat()
    box("Set1_WallBack", (0, 2.05, 1.5), (4.0, 0.1, 3.0), wall_m)
    box("Set1_WallL", (-2.0, 0.25, 1.5), (0.1, 4.5, 3.0), wall_m)
    box("Set1_WallR", (2.0, 0.25, 1.5), (0.1, 4.5, 3.0), wall_m)
    box("Set1_Ceiling", (0, 0.25, 3.02), (4.0, 4.5, 0.08),
        mat("V7_Ceiling", "#141B23", 0.9))
    # meja tengah h0.75
    wm = wood_mat()
    box("Set1_TableTop", (0, 0, 0.735), (0.95, 0.62, 0.045), wm, bevel=0.008)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f"Set1_TableLeg{sx}{sy}", (sx * 0.41, sy * 0.25, 0.36),
                (0.055, 0.055, 0.72), wm)
    # kursi kayu di (0.35,0.25)
    box("Set1_ChairSeat", (chair[0], chair[1], 0.45), (0.44, 0.42, 0.04), wm,
        bevel=0.01)
    box("Set1_ChairBack", (chair[0], chair[1] + 0.20, 0.78), (0.44, 0.04, 0.62), wm,
        bevel=0.01)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f"Set1_ChairLeg{sx}{sy}", (chair[0] + sx * 0.19, chair[1] + sy * 0.18,
                                           0.225), (0.04, 0.04, 0.45), wm)
    # lampu gantung industri (0,0,2.15) spot 2900K 180W 52°
    cyl("Set1_LampCord", (0, 0, 2.62), 0.008, 0.76,
        mat("V7_BlackMetal", "#15181D", 0.5, metallic=0.6))
    cyl("Set1_LampShade", (0, 0, 2.18), 0.20, 0.17,
        mat("V7_LampShade", "#232A33", 0.4, metallic=0.7), radius2=0.07)
    sphere("Set1_LampBulb", (0, 0, 2.10), (0.045, 0.045, 0.055),
           mat("V7_Bulb", "#FFD9A0", 0.3, emission="#FFBE78",
               emission_strength=6.0))
    objs["spot"] = light("Set1_Spot", (0, 0, 2.15), "SPOT", 180, 2900,
                         rot=(0, 0, 0), spot_deg=52, radius=0.15)
    # jendela venetian Y+1.80 sisi kiri + cahaya bulan 6500K 45W
    win_x = -1.05
    box("Set1_WindowFrame", (win_x, 1.97, 1.62), (1.0, 0.06, 1.55),
        mat("V7_WindowFrame", "#2A333E", 0.6))
    plane("Set1_WindowGlow", (win_x, 1.99, 1.62), (0.88, 1.42),
          mat("V7_MoonGlow", "#9FB8D8", 0.9, emission="#7E9CC4",
              emission_strength=1.1))
    slat_m = mat("V7_Venetian", "#39434F", 0.55)
    for i in range(15):
        box(f"Set1_Slat{i}", (win_x, 1.94, 0.98 + i * 0.092),
            (0.88, 0.012, 0.055), slat_m, rot=(math.radians(38), 0, 0))
    objs["moon"] = light("Set1_Moon", (win_x, 1.80, 1.62), "AREA", 45, 6500,
                         rot=(math.radians(-90), 0, 0))
    objs["moon"].data.size, objs["moon"].data.size_y = 0.9, 1.4
    # rak buku 14 buku di dinding belakang kanan
    shelf_x = 1.15
    for lvl, z in enumerate((0.55, 1.05, 1.55)):
        box(f"Set1_Shelf{lvl}", (shelf_x, 1.88, z), (1.1, 0.24, 0.035), wm)
    box("Set1_ShelfSideL", (shelf_x - 0.56, 1.88, 1.05), (0.035, 0.24, 1.45), wm)
    box("Set1_ShelfSideR", (shelf_x + 0.56, 1.88, 1.05), (0.035, 0.24, 1.45), wm)
    rng = random.Random(14)
    book_cols = ["#5A3B3B", "#33505E", "#6B5A33", "#3E5A44", "#54456B",
                 "#7A4A2E", "#2E4A5A"]
    bx = shelf_x - 0.48
    for i in range(14):
        lvl = i // 5
        if i % 5 == 0:
            bx = shelf_x - 0.48
        bw, bh = rng.uniform(0.035, 0.055), rng.uniform(0.24, 0.34)
        box(f"Set1_Book{i}", (bx + bw / 2, 1.88, (0.55, 1.05, 1.55)[lvl]
                              + 0.02 + bh / 2), (bw, 0.17, bh),
            mat(f"V7_Book{i % 7}", book_cols[i % 7], 0.8),
            rot=(0, rng.uniform(-0.03, 0.03), 0))
        bx += bw + 0.012
    # bingkai foto miring
    box("Set1_PhotoFrame", (0.28, 1.98, 1.95), (0.42, 0.03, 0.52),
        mat("V7_FrameWood", "#3A2C1E", 0.6), rot=(0, 0, math.radians(-4)))
    plane("Set1_Photo", (0.28, 1.96, 1.95), (0.34, 0.44),
          mat("V7_PhotoPaper", "#46545F", 0.85), rot=(math.radians(90), 0,
                                                       math.radians(-4)))
    if sofa:
        sm = mat("V7_Sofa", "#2A3644", 0.92)
        box("Set1_SofaBase", (0.30, 0.75, 0.32), (1.9, 0.85, 0.42), sm,
            bevel=0.06)
        box("Set1_SofaBack", (0.30, 1.12, 0.72), (1.9, 0.22, 0.85), sm,
            bevel=0.06)
        box("Set1_SofaArmL", (-0.59, 0.75, 0.58), (0.22, 0.85, 0.62), sm,
            bevel=0.05)
        box("Set1_SofaArmR", (1.19, 0.75, 0.58), (0.22, 0.85, 0.62), sm,
            bevel=0.05)
        box("Set1_SofaCushion", (0.05, 0.72, 0.56), (0.8, 0.7, 0.14),
            mat("V7_SofaCushion", "#33465A", 0.95), bevel=0.05)
        box("Set1_Pillow", (-0.42, 0.80, 0.62), (0.5, 0.42, 0.16),
            mat("V7_Pillow", "#C9CFD6", 0.95), bevel=0.06)
    # fill lembut agar bayangan terbaca, bukan hitam total
    light("Set1_Fill", (-1.4, -1.6, 2.2), "POINT", 90, 4500, radius=0.4)
    light("Set1_Bounce", (0.4, -0.6, 2.45), "POINT", 140, 4500, radius=0.6)
    return objs


def build_glass(name="Glass", loc=(0, 0, 0.75)):
    """Gelas kaca h0.14 r0.042 Glass IOR1.51 + air IOR1.333 wave amp0.0015.
    TANPA otak. Root empty di dasar gelas."""
    bpy.ops.object.empty_add(type="PLAIN_AXES", location=loc)
    root = bpy.context.active_object
    root.name = name
    root.empty_display_size = 0.05
    # dinding gelas: lathe profil terbuka
    profile = [(0.0, 0.0), (0.036, 0.0), (0.040, 0.006), (0.042, 0.05),
               (0.042, 0.14), (0.039, 0.14), (0.039, 0.05), (0.037, 0.012),
               (0.0, 0.010)]
    seg = 40
    verts, faces = [], []
    for r, z in profile:
        for i in range(seg):
            a = 2 * math.pi * i / seg
            verts.append((r * math.cos(a), r * math.sin(a), z))
    for j in range(len(profile) - 1):
        for i in range(seg):
            a, b = j * seg + i, j * seg + (i + 1) % seg
            faces.append((a, b, b + seg, a + seg))
    mesh = bpy.data.meshes.new(name + "Mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    g = bpy.data.objects.new(name + "_Wall", mesh)
    bpy.context.collection.objects.link(g)
    g.data.materials.append(glass_mat())
    for p in mesh.polygons:
        p.use_smooth = True
    g.parent = root
    # air bening + wave halus amp 0.0015
    water = cyl(name + "_Water", (0, 0, 0.062), 0.0375, 0.105,
                glass_mat("V7_Water", ior=1.333, roughness=0.05,
                          tint="#EAF6F8"), vertices=40)
    water.parent = root
    wave = water.modifiers.new("Wave", "WAVE")
    wave.height = 0.0015
    wave.width = 0.05
    wave.speed = 1.2
    wave.use_x = wave.use_y = True
    return root


def build_monitor(loc=(0, 0.35, 0)):
    """Monitor ECG VITAL SIGNS di stand (layar sequence F0450-0599)."""
    dark = mat("V7_MonitorBody", "#10151C", 0.45, metallic=0.3)
    cyl("Monitor_Stand", (loc[0], loc[1], 0.55), 0.035, 1.1, dark)
    cyl("Monitor_Base", (loc[0], loc[1], 0.03), 0.30, 0.05, dark)
    box("Monitor_Body", (loc[0], loc[1], 1.28), (0.64, 0.07, 0.46), dark,
        bevel=0.02)
    screen_m = image_mat("ECGScreenMat",
                         os.path.join(TEX, "ecg", "ecg_0001.png"),
                         emission_strength=1.35, sequence=True,
                         frame_offset=0, frames=150)
    # sequence mulai di frame scene 450 -> offset -449 (image frame 1 = F0450)
    screen_m.node_tree.nodes["Image Texture"].image_user.frame_start = 450
    plane("Monitor_Screen", (loc[0], loc[1] - 0.037, 1.28), (0.58, 0.40),
          screen_m)
    light("Monitor_Glow", (loc[0], loc[1] - 0.35, 1.28), "POINT", 3.5, 4500,
          radius=0.2).data.color = (0.35, 1.0, 0.6)
    return screen_m


# ---------------------------------------------------------------- Set 2
def build_set2():
    """Kamar mandi: ubin 20cm #2E4745, wastafel (0,0.45,0.85), keran krom,
    cermin (0,0.78,1.45) planar reflection + embun tepi."""
    objs = {}
    tm = tile_mat()
    plane("Set2_Floor", (0, 0, 0), (3.0, 3.0),
          mat("V7_BathFloor", "#22332F", 0.35), rot=(0, 0, 0))
    box("Set2_WallBack", (0, 0.85, 1.4), (3.0, 0.1, 2.8), tm)
    box("Set2_WallL", (-1.5, 0, 1.4), (0.1, 3.0, 2.8), tm)
    box("Set2_WallR", (1.5, 0, 1.4), (0.1, 3.0, 2.8), tm)
    porc = mat("V7_Porcelain", "#E2E8F0", 0.18)
    chrome = mat("V7_Chrome", "#C8D2DA", 0.15, metallic=0.95)
    # wastafel pedestal di (0,0.45,0.85)
    cyl("Set2_Pedestal", (0, 0.55, 0.40), 0.11, 0.80, porc, radius2=0.16)
    basin = sphere("Set2_Basin", (0, 0.45, 0.85), (0.34, 0.26, 0.11), porc)
    cyl("Set2_BasinInner", (0, 0.45, 0.905), 0.26, 0.02,
        mat("V7_BasinIn", "#CBD5DE", 0.12))
    cyl("Set2_Drain", (0, 0.45, 0.918), 0.028, 0.008, chrome)
    # keran krom melengkung
    tube("Set2_FaucetUp", (0, 0.66, 0.88), (0, 0.66, 1.06), 0.021, 0.021,
         chrome)
    tube("Set2_FaucetArm", (0, 0.66, 1.06), (0, 0.50, 1.08), 0.018, 0.016,
         chrome)
    tube("Set2_FaucetTip", (0, 0.50, 1.08), (0, 0.50, 1.02), 0.016, 0.018,
         chrome)
    for sx in (-1, 1):
        cyl(f"Set2_Knob{sx}", (sx * 0.14, 0.66, 0.93), 0.032, 0.035, chrome)
    # botol sabun + gelas sikat gigi
    cyl("Set2_SoapBottle", (-0.26, 0.58, 0.99), 0.035, 0.17,
        mat("V7_Soap", "#3E7A8C", 0.35))
    cyl("Set2_SoapPump", (-0.26, 0.58, 1.10), 0.012, 0.06, chrome)
    cyl("Set2_ToothCup", (0.27, 0.58, 0.96), 0.04, 0.11,
        mat("V7_Cup", "#D8DEE4", 0.3))
    tube("Set2_Toothbrush", (0.27, 0.58, 1.0), (0.31, 0.55, 1.17), 0.008,
         0.008, mat("V7_Brush", "#C44A5A", 0.5))
    # cermin (0,0.78,1.45): bingkai + permukaan reflektif + wajah pantulan
    box("Set2_MirrorFrame", (0, 0.80, 1.45), (0.86, 0.05, 1.16),
        mat("V7_MirrorFrame", "#1A2129", 0.4, metallic=0.5), bevel=0.015)
    mirror_m = mat("V7_Mirror", "#AFC4CC", 0.05, metallic=1.0)
    plane("Set2_Mirror", (0, 0.772, 1.45), (0.78, 1.08), mirror_m)
    # planar reflection probe (Eevee)
    bpy.ops.object.lightprobe_add(type="PLANAR", location=(0, 0.77, 1.45))
    probe = bpy.context.active_object
    probe.name = "Set2_PlanarProbe"
    probe.rotation_euler = (math.radians(90), 0, 0)
    probe.data.influence_distance = 3.0
    # pantulan wajah gelisah: sprite depan di permukaan cermin, embun tepi
    face_m = image_mat("MirrorFaceMat", os.path.join(TEX, "mirror_face.png"),
                       emission_strength=0.42)
    face = plane("Set2_MirrorFace", (0, 0.768, 0.86), (1.15, 1.15), face_m)
    face.visible_shadow = False
    # embun: bingkai plane semi-transparan kasar di tepi cermin
    fog_m = mat("V7_MirrorFog", "#DCE8EC", 0.9, alpha=0.34)
    for nm, loc, size in (
            ("Top", (0, 0.764, 1.93), (0.78, 0.13)),
            ("Bot", (0, 0.764, 0.97), (0.78, 0.13)),
            ("L", (-0.345, 0.764, 1.45), (0.09, 1.08)),
            ("R", (0.345, 0.764, 1.45), (0.09, 1.08))):
        fog = plane("Set2_Fog" + nm, loc, size, fog_m)
        fog.visible_shadow = False
    light("Set2_Ceil", (0, -0.2, 2.55), "POINT", 26, 4500, radius=0.3)
    light("Set2_MirrorLight", (0, 0.35, 2.15), "POINT", 12, 3200, radius=0.2)
    return objs


# ---------------------------------------------------------------- Set 3
def build_set3(clinic_door=False, sink=False):
    """Lorong lebar 3.2m dinding bata #382623, aspal basah #141920,
    lampu jalan 2700K, pipa+keran merah+bak (-0.65,0.30,0.90),
    pintu kaca klinik (0,1.20,0) geser 1.2m."""
    objs = {}
    plane("Set3_Asphalt", (0, 0.4, 0), (3.2, 7.0), asphalt_mat(), rot=(0, 0, 0))
    bm = brick_mat()
    box("Set3_WallL", (-1.65, 0.4, 1.9), (0.12, 7.0, 3.8), bm)
    box("Set3_WallR", (1.65, 0.4, 1.9), (0.12, 7.0, 3.8), bm)
    box("Set3_WallBack", (0, 3.2, 1.9), (3.4, 0.12, 3.8), bm)
    # genangan reflektif eksplisit
    pud = cyl("Set3_Puddle", (0.35, -0.55, 0.004), 0.55, 0.006,
              mat("V7_Puddle", "#1A2430", 0.06, metallic=0.1))
    pud.scale = (1.0, 0.62, 1.0)
    # lampu jalan 2700K dinding kiri atas
    tube("Set3_LampArm", (-1.58, 0.6, 2.85), (-1.18, 0.6, 2.95), 0.025, 0.025,
         mat("V7_BlackMetal", "#15181D", 0.5, metallic=0.6))
    cyl("Set3_LampShade", (-1.15, 0.6, 2.92), 0.16, 0.13,
        mat("V7_LampShade", "#232A33", 0.4, metallic=0.7), radius2=0.05)
    sphere("Set3_LampBulb", (-1.15, 0.6, 2.86), (0.05, 0.05, 0.06),
           mat("V7_StreetBulb", "#FFC98A", 0.3, emission="#FFAA55",
               emission_strength=7.0))
    objs["street"] = light("Set3_Street", (-1.15, 0.6, 2.82), "SPOT", 650,
                           2700, rot=(0, math.radians(-38), 0), spot_deg=68,
                           radius=0.12)
    light("Set3_MoonFill", (1.2, -1.8, 3.2), "POINT", 90, 6500, radius=0.5)
    # pipa tembaga di dinding kiri
    copper = mat("V7_Copper", "#8C5A3A", 0.38, metallic=0.85)
    tube("Set3_PipeV", (-1.52, 0.30, 0.2), (-1.52, 0.30, 2.4), 0.035, 0.035,
         copper)
    tube("Set3_PipeH", (-1.52, 0.30, 2.4), (-1.52, 2.2, 2.4), 0.035, 0.035,
         copper)
    if sink:
        # bak luar + keran merah di (-0.65,0.30,0.90)
        porc = mat("V7_Porcelain", "#E2E8F0", 0.18)
        box("Set3_SinkBasin", (-0.65, 0.30, 0.86), (0.62, 0.48, 0.16), porc,
            bevel=0.03)
        box("Set3_SinkInner", (-0.65, 0.30, 0.93), (0.52, 0.38, 0.05),
            mat("V7_BasinIn", "#CBD5DE", 0.12))
        for sx in (-1, 1):
            box(f"Set3_SinkLeg{sx}", (-0.65 + sx * 0.26, 0.30, 0.40),
                (0.05, 0.40, 0.80), mat("V7_BlackMetal", "#15181D", 0.5,
                                        metallic=0.6))
        tube("Set3_FaucetPipe", (-0.65, 0.52, 0.90), (-0.65, 0.52, 1.22),
             0.024, 0.024, copper)
        tube("Set3_FaucetArm", (-0.65, 0.52, 1.22), (-0.65, 0.34, 1.24),
             0.020, 0.018, copper)
        tube("Set3_FaucetTip", (-0.65, 0.34, 1.24), (-0.65, 0.34, 1.17),
             0.018, 0.020, copper)
        # roda keran merah
        red = mat("V7_RedValve", "#B02A2A", 0.45, metallic=0.4)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.055, minor_radius=0.013,
                                         location=(-0.65, 0.44, 1.28))
        wheel = bpy.context.active_object
        wheel.name = "Set3_RedValve"
        wheel.rotation_euler = (math.radians(90), 0, 0)
        wheel.data.materials.append(red)
        for a in (0, 60, 120):
            tube(f"Set3_ValveSpoke{a}",
                 (-0.65 - 0.05 * math.cos(math.radians(a)), 0.44,
                  1.28 - 0.05 * math.sin(math.radians(a))),
                 (-0.65 + 0.05 * math.cos(math.radians(a)), 0.44,
                  1.28 + 0.05 * math.sin(math.radians(a))),
                 0.008, 0.008, red)
    if clinic_door:
        # dinding klinik + pintu kaca geser (0,1.20,0) membuka 1.2m
        wall_m = mat("V7_ClinicWall", "#26313C", 0.7)
        box("Set3_ClinicWallL", (-1.15, 1.20, 1.5), (1.1, 0.12, 3.0), wall_m)
        box("Set3_ClinicWallR", (1.15, 1.20, 1.5), (1.1, 0.12, 3.0), wall_m)
        box("Set3_ClinicLintel", (0, 1.20, 2.62), (1.3, 0.12, 0.76), wall_m)
        frame_m = mat("V7_DoorFrame", "#39434F", 0.35, metallic=0.8)
        door_glass = glass_mat("V7_DoorGlass", ior=1.51, roughness=0.06,
                               tint="#CFE4EA")
        doors = []
        for sgn, nm in ((-1, "L"), (1, "R")):
            bpy.ops.object.empty_add(type="PLAIN_AXES",
                                     location=(sgn * 0.30, 1.20, 0))
            root = bpy.context.active_object
            root.name = "ClinicDoor" + nm
            root.empty_display_size = 0.05
            panel = box(f"ClinicDoor{nm}_Glass", (0, 0, 1.12),
                        (0.58, 0.03, 2.24), door_glass)
            panel.parent = root
            for zz in (0.04, 2.20):
                rail = box(f"ClinicDoor{nm}_Rail{zz}", (0, 0, zz),
                           (0.60, 0.05, 0.08), frame_m)
                rail.parent = root
            handle = cyl(f"ClinicDoor{nm}_Handle", (-sgn * 0.22, -0.05, 1.05),
                         0.014, 0.5, frame_m)
            handle.parent = root
            doors.append(root)
        objs["doors"] = doors
        text_plane("Set3_KlinikSign", "txt_klinik.png", (0, 1.12, 2.62), 0.85)
        # interior klinik terang di balik pintu
        plane("Set3_ClinicGlow", (0, 2.6, 1.3), (3.0, 2.6),
              mat("V7_ClinicGlow", "#FFE8C4", 0.9, emission="#FFD9A0",
                  emission_strength=0.8))
        light("Set3_ClinicLight", (0, 1.9, 2.0), "POINT", 60, 3200, radius=0.4)
        objs["sun"] = light("Set3_Sunrise", (0.6, 2.2, 2.4), "SPOT", 500, 3200,
                            rot=(math.radians(55), 0, math.radians(180)),
                            spot_deg=60, radius=0.3)
    return objs


# ---------------------------------------------------------------- Set 4
def build_set4():
    """Ruang makro #090714 + partikel bokeh mengambang."""
    objs = {}
    world = bpy.context.scene.world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = srgb("#090714")
    bg.inputs["Strength"].default_value = 1.0
    # backdrop melengkung gelap
    # partikel debu mikro bokeh
    rng = random.Random(7)
    dust_m = mat("V7_Dust", "#8A7AC8", 0.9, emission="#6A55B8",
                 emission_strength=0.7, alpha=0.55)
    for i in range(46):
        s = sphere(f"Set4_Dust{i}",
                   (rng.uniform(-1.3, 1.3), rng.uniform(-0.6, 1.0),
                    rng.uniform(0.0, 2.1)),
                   (rng.uniform(0.006, 0.02),) * 3, dust_m, segments=12)
        s.visible_shadow = False
    light("Set4_Key", (-1.1, -1.4, 2.0), "POINT", 30, 6500, radius=0.4)
    light("Set4_Rim", (1.2, 0.8, 1.6), "POINT", 22, 3200, radius=0.4)
    return objs


def nerve_tunnel(name="NerveTunnel", loc=(0, 0, 0), length=1.9, radius=0.16,
                 rot=(0, 0, 0)):
    """Terowongan saraf cyan transmission 0.75 emisi 0.8 + serat mielin."""
    if "V7_Nerve" not in _M:
        m = bpy.data.materials.new("V7_Nerve")
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = srgb("#00F5D4")
        b.inputs["Transmission Weight" if "Transmission Weight" in b.inputs
                 else "Transmission"].default_value = 0.75
        b.inputs["Roughness"].default_value = 0.18
        b.inputs["Emission Color"].default_value = srgb("#00F5D4")
        b.inputs["Emission Strength"].default_value = 0.45
        b.inputs["Alpha"].default_value = 0.38
        _alpha_mode(m)
        try:
            m.use_screen_refraction = True
        except Exception:
            pass
        _M["V7_Nerve"] = m
    bpy.ops.object.empty_add(type="PLAIN_AXES", location=loc)
    root = bpy.context.active_object
    root.name = name
    root.rotation_euler = rot
    root.empty_display_size = 0.05
    wall = cyl(name + "_Wall", (0, 0, 0), radius, length, _M["V7_Nerve"],
               vertices=36)
    wall.parent = root
    # cincin mielin bercahaya di sepanjang tabung
    ring_m = mat("V7_Myelin", "#7FFFE8", 0.4, emission="#00F5D4",
                 emission_strength=1.6)
    n = max(4, int(length / 0.22))
    for i in range(n):
        z = -length / 2 + (i + 0.5) * length / n
        bpy.ops.mesh.primitive_torus_add(major_radius=radius * 1.01,
                                         minor_radius=0.012, location=(0, 0, z))
        ring = bpy.context.active_object
        ring.name = f"{name}_Ring{i}"
        ring.data.materials.append(ring_m)
        ring.parent = root
    # serat inti
    core = cyl(name + "_Axon", (0, 0, 0), radius * 0.22, length,
               mat("V7_Axon", "#B8FFF2", 0.5, emission="#5FE8D4",
                   emission_strength=0.9), vertices=16)
    core.parent = root
    return root


def blood_vessel(name="BloodVessel", loc=(-0.35, 0, 0.9), length=1.9):
    """Pembuluh darah merah vertikal + 5 sel imun putih berpatroli."""
    vessel_m = mat("V7_Vessel", "#7A1622", 0.35, alpha=0.72,
                   emission="#4A0A12", emission_strength=0.5)
    tube_o = cyl(name, loc, 0.13, length, vessel_m, vertices=32)
    cells = []
    cell_m = mat("V7_ImmuneCell", "#E8E4DA", 0.55)
    rng = random.Random(11)
    for i in range(5):
        c = sphere(f"{name}_Cell{i}",
                   (loc[0] + rng.uniform(-0.05, 0.05),
                    loc[1] + rng.uniform(-0.05, 0.05),
                    loc[2] - length / 2 + 0.25 + i * 0.36),
                   (0.045, 0.045, 0.045), cell_m, segments=20)
        # tonjolan sel imun
        for j in range(6):
            a = j * math.pi / 3
            bump = sphere(f"{name}_Cell{i}B{j}",
                          (c.location.x + 0.04 * math.cos(a),
                           c.location.y + 0.04 * math.sin(a),
                           c.location.z + rng.uniform(-0.03, 0.03)),
                          (0.018,) * 3, cell_m, segments=10)
            bump.parent = c
            bump.matrix_parent_inverse = c.matrix_world.inverted()
        cells.append(c)
    # sel darah merah kecil mengalir
    rbc_m = mat("V7_RBC", "#B02A32", 0.5)
    for i in range(14):
        r = sphere(f"{name}_RBC{i}",
                   (loc[0] + rng.uniform(-0.07, 0.07),
                    loc[1] + rng.uniform(-0.07, 0.07),
                    loc[2] - length / 2 + rng.uniform(0.05, length - 0.05)),
                   (0.028, 0.028, 0.012), rbc_m, segments=14)
        r.rotation_euler = (rng.uniform(0, 3), rng.uniform(0, 3), 0)
    return tube_o, cells


def build_syringe(name="Syringe", loc=(0, 0, 1.0), rot=(0, math.radians(90), 0)):
    """Spuit vaksin proporsional 14 cm total."""
    bpy.ops.object.empty_add(type="PLAIN_AXES", location=loc)
    root = bpy.context.active_object
    root.name = name
    root.rotation_euler = rot
    root.empty_display_size = 0.03
    barrel = cyl(name + "_Barrel", (0, 0, 0.01), 0.0095, 0.07,
                 glass_mat("V7_SyringeGlass", ior=1.51, roughness=0.08,
                           tint="#E8F2F4"), vertices=20)
    barrel.parent = root
    liquid = cyl(name + "_Liquid", (0, 0, 0.0), 0.0078, 0.045,
                 mat("V7_Vaccine", "#9AD8E8", 0.2, alpha=0.85,
                     emission="#3E8CA8", emission_strength=0.35), vertices=16)
    liquid.parent = root
    needle = cyl(name + "_Needle", (0, 0, 0.062), 0.0011, 0.032,
                 mat("V7_Chrome", "#C8D2DA", 0.15, metallic=0.95), vertices=8)
    needle.parent = root
    hub = cyl(name + "_Hub", (0, 0, 0.048), 0.004, 0.012,
              mat("V7_HubBlue", "#2E6EA8", 0.4), vertices=12)
    hub.parent = root
    plunger = cyl(name + "_Plunger", (0, 0, -0.045), 0.0035, 0.04,
                  mat("V7_Plunger", "#D8DEE4", 0.4), vertices=10)
    plunger.parent = root
    thumb = cyl(name + "_Thumb", (0, 0, -0.066), 0.011, 0.004,
                mat("V7_Plunger", "#D8DEE4", 0.4), vertices=16)
    thumb.parent = root
    flange = box(name + "_Flange", (0, 0, -0.026), (0.032, 0.012, 0.003),
                 mat("V7_Plunger", "#D8DEE4", 0.4))
    flange.parent = root
    return root
