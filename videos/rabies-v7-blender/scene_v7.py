#!/usr/bin/env python3
"""scene_v7.py — Perakitan 18 shot Rabies V7 Blender EEVEE 2D-in-3D.
Koreografi kamera/aksi persis cetak biru bagian 3. Frame global F0000-F3239.

Jalankan di Blender:
  blender -b --python scene_v7.py -- still <shot> <frame> <out.png> [samples]
  blender -b --python scene_v7.py -- frames <shot> <f0> <f1> <outdir> [samples]
Sprite sequence harus sudah digenerate gen_assets.py (assets/sprites/S<nn>/).
"""
import math
import os
import random
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import models
import sets
import timeline

R = math.radians


def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()
    for block in (bpy.data.meshes, bpy.data.curves, bpy.data.cameras,
                  bpy.data.lights):
        for item in list(block):
            if item.users == 0:
                block.remove(item)
    sets._M.clear()
    models._MATS.clear()


def setup_render(samples=48):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE_NEXT" if hasattr(
        sc, "eevee") and bpy.app.version >= (4, 2, 0) else "BLENDER_EEVEE"
    sc.render.resolution_x = 1080
    sc.render.resolution_y = 1920
    sc.render.resolution_percentage = int(os.environ.get("V7_RES_PCT", "100"))
    sc.render.fps = 30
    sc.render.image_settings.file_format = "PNG"
    ee = sc.eevee
    if bpy.app.version >= (4, 2, 0):  # EEVEE Next: raytracing + jittered shadows
        ee.taa_render_samples = samples
        ee.use_raytracing = True
        ee.shadow_ray_count = 2
        ee.shadow_step_count = 8
        ee.use_shadow_jitter_viewport = True
    else:  # Eevee klasik lokal 4.0.2
        ee.taa_render_samples = samples
        ee.use_ssr = True
        ee.use_ssr_refraction = True
        ee.use_bloom = True
        ee.bloom_threshold = 0.85
        ee.bloom_intensity = 0.18
        ee.use_gtao = True
        ee.gtao_distance = 0.6
        ee.shadow_cube_size = "1024"
        ee.shadow_cascade_size = "1024"
        ee.use_soft_shadows = True
    sc.view_settings.view_transform = "Filmic"
    sc.view_settings.look = "Medium High Contrast"
    sc.view_settings.exposure = 0.35
    world = bpy.data.worlds.new("V7World") if not sc.world else sc.world
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = sets.srgb("#0B0E14")
    bg.inputs["Strength"].default_value = 0.85
    return sc


def key(obj, frame, loc=None, rot=None, scale=None):
    if loc is not None:
        obj.location = loc
        obj.keyframe_insert("location", frame=frame)
    if rot is not None:
        obj.rotation_euler = rot
        obj.keyframe_insert("rotation_euler", frame=frame)
    if scale is not None:
        obj.scale = scale if isinstance(scale, tuple) else (scale,) * 3
        obj.keyframe_insert("scale", frame=frame)


def key_hide(obj, frame, hidden):
    obj.hide_render = hidden
    obj.hide_viewport = hidden
    obj.keyframe_insert("hide_render", frame=frame)
    obj.keyframe_insert("hide_viewport", frame=frame)


def make_camera(keys):
    """keys: [(frame, loc, lookat, fov_deg)] — FOV vertikal, TrackTo target."""
    cam_data = bpy.data.cameras.new("Cam")
    cam_data.sensor_fit = "VERTICAL"
    cam_data.sensor_height = 24.0
    cam_data.clip_start = 0.03
    cam_data.clip_end = 30.0
    cam = bpy.data.objects.new("Cam", cam_data)
    bpy.context.collection.objects.link(cam)
    bpy.ops.object.empty_add(type="PLAIN_AXES", location=keys[0][2])
    target = bpy.context.active_object
    target.name = "CamTarget"
    con = cam.constraints.new("TRACK_TO")
    con.target = target
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"
    for f, loc, look, fov in keys:
        key(cam, f, loc=loc)
        key(target, f, loc=look)
        cam_data.lens = 12.0 / math.tan(R(fov) / 2)
        cam_data.keyframe_insert("lens", frame=f)
    bpy.context.scene.camera = cam
    return cam, target


def add_character(role, shot):
    """Plane sprite sequence + keyframe loc/rot/visible dari timeline."""
    track = timeline.TRACKS[role][shot]
    f0, f1, _ = timeline.SHOTS[shot]
    path = os.path.join(HERE, "assets", "sprites", f"S{shot:02d}",
                        f"{role}_0001.png")
    if not os.path.exists(path):  # mode still: sprite hanya di frame still
        sf = timeline.STILL_FRAMES[shot]
        path = os.path.join(HERE, "assets", "sprites", f"S{shot:02d}",
                            f"{role}_{sf - f0 + 1:04d}.png")
        plane = sets.sprite_plane(role.capitalize(), path, (0, 0, 0.797))
    else:
        plane = sets.sprite_plane(role.capitalize(), path, (0, 0, 0.797),
                                  sequence=True, frames=f1 - f0 + 1)
        iu = plane.data.materials[0].node_tree.nodes[
            "Image Texture"].image_user
        iu.frame_start = f0
        iu.use_cyclic = False
    # plane dasar menghadap -Y (rot X 90 dari sets.plane); rot track tambahan
    for k in sorted(track, key=lambda x: x["f"]):
        loc = k.get("loc", (0, 0, timeline.Z_STAND))
        rot = k.get("rot", (0, 0, 0))
        key(plane, k["f"], loc=loc,
            rot=(R(90) + rot[0], rot[1], rot[2]),
            scale=k.get("scale", 1.0))
        key_hide(plane, k["f"], not k.get("visible", True))
    return plane


def virus_at(name, loc, scale=0.18, rot=(0, 0, 0)):
    return models.build_virus(location=loc, rotation=rot, scale=scale,
                              name=name)


# ================================================================ SHOT
def shot01():
    sets.build_set1()
    add_character("subject", 1)
    glass = sets.build_glass(loc=(0, 0, 0.758))
    # pendar merah halus di kepala subjek (refleksi/bayangan wajah)
    glow = sets.light("S01_RedGlow", (0, 0.35, 1.45), "POINT", 2.2, 3200,
                      radius=0.15)
    glow.data.color = (1.0, 0.18, 0.22)
    make_camera([(0, (0, -0.65, 0.92), (0, 0, 0.82), 38),
                 (164, (0, -0.34, 0.86), (0, 0, 0.82), 34)])


def shot02():
    sets.build_set1(chair=(0.48, 0.32))
    add_character("subject", 2)
    sets.build_glass(loc=(-0.22, -0.05, 0.758))
    make_camera([(165, (0.48, -0.08, 1.38), (0.48, 0.30, 1.36), 35),
                 (220, (0.10, -1.55, 1.22), (0.14, 0.2, 1.0), 50),
                 (299, (0.04, -1.65, 1.20), (0.12, 0.2, 0.98), 50)])


def shot03():
    sets.build_set4()
    brain = models.build_brain(location=(0, 0, 1.20), scale=0.42, name="Brain")
    key(brain, 300, rot=(0, 0, R(-14)))
    key(brain, 449, rot=(0, 0, R(16)))
    # batang otak menyala merah F0315 menjalar ke sulkus F0410
    stem_m = bpy.data.materials["V7_BrainStem"]
    b = stem_m.node_tree.nodes["Principled BSDF"]
    for f, s in ((300, 0.0), (315, 0.7), (410, 1.6), (449, 1.9)):
        b.inputs["Emission Color"].default_value = sets.srgb("#FF1E42")
        b.inputs["Emission Strength"].default_value = s
        b.inputs["Emission Strength"].keyframe_insert("default_value",
                                                      frame=f)
    clay = bpy.data.materials["V7_BrainClay"]
    cb = clay.node_tree.nodes["Principled BSDF"]
    for f, s in ((300, 0.0), (360, 0.08), (410, 0.32), (449, 0.42)):
        cb.inputs["Emission Color"].default_value = sets.srgb("#FF1E42")
        cb.inputs["Emission Strength"].default_value = s
        cb.inputs["Emission Strength"].keyframe_insert("default_value",
                                                       frame=f)
    red = sets.light("S03_Red", (0, -0.4, 0.75), "POINT", 0, 3200, radius=0.3)
    red.data.color = (1.0, 0.12, 0.26)
    for f, e in ((300, 0), (315, 4), (410, 13), (449, 15)):
        red.data.energy = e
        red.data.keyframe_insert("energy", frame=f)
    make_camera([(300, (-0.45, -1.35, 0.85), (0, 0, 1.18), 46),
                 (449, (0.45, -1.20, 1.25), (0, 0, 1.18), 46)])


def shot04():
    sets.build_set1(sofa=False)
    sets.build_monitor(loc=(0, 0.35, 0))
    # redupkan spot ruangan: fokus monitor klinik gelap
    spot = bpy.data.objects["Set1_Spot"]
    spot.data.energy = 55
    make_camera([(450, (0, -1.10, 1.25), (0, 0.35, 1.26), 46),
                 (599, (0, -0.68, 1.25), (0, 0.35, 1.26), 42)])


def shot05():
    sets.build_set3()
    add_character("subject", 5)
    dog = models.build_dog(pose="leap_bite", location=(1.55, 0.05, 0),
                           rotation_z=math.pi, scale=0.55, name="Dog")
    # anjing: masuk F0650 dari X+1.10, gigit pergelangan F0668-0682, mundur
    key(dog, 600, loc=(1.70, 0.05, 0))
    key_hide(dog, 600, True)
    key_hide(dog, 649, True)
    key_hide(dog, 650, False)
    key(dog, 650, loc=(1.10, 0.02, 0.22))
    key(dog, 660, loc=(0.72, 0.0, 0.42))
    key(dog, 668, loc=(0.38, -0.02, 0.55))   # moncong ke pergelangan kiri
    key(dog, 682, loc=(0.36, -0.02, 0.52))
    key(dog, 700, loc=(0.85, 0.10, 0.18))
    key(dog, 734, loc=(1.60, 0.25, 0))
    make_camera([(600, (-0.60, -2.10, 1.15), (-0.55, 0, 0.95), 40),
                 (668, (-0.02, -1.92, 1.14), (0.15, 0, 0.95), 40),
                 (672, (0.005, -1.90, 1.165), (0.15, 0, 0.95), 40),  # shake
                 (676, (-0.03, -1.93, 1.12), (0.15, 0, 0.95), 40),
                 (734, (0.10, -1.85, 1.12), (0.12, 0, 0.95), 40)])


def shot06():
    objs = sets.build_set1()
    add_character("subject", 6)
    # dua titik merah gigitan 4mm di pergelangan kiri, menutup perlahan
    bite_m = sets.mat("V7_Bite", "#B02A32", 0.4, emission="#7A1622",
                      emission_strength=0.8)
    for i, dx in enumerate((-0.012, 0.012)):
        dot = sets.sphere(f"BiteDot{i}", (0.07 + dx, 0.33, 1.23),
                          (0.007, 0.007, 0.007), bite_m, segments=12)
        key(dot, 735, scale=(0.007,) * 3)
        key(dot, 800, scale=(0.0048,) * 3)
        key(dot, 839, scale=(0.0012,) * 3)
    # cahaya jendela siang-malam 3 kali
    moon = objs["moon"]
    for f, e, k in ((735, 45, 6500), (770, 130, 4500), (800, 30, 6500),
                    (820, 130, 4500), (839, 45, 6500)):
        moon.data.energy = e
        moon.data.color = sets.kelvin_rgb(k)
        moon.data.keyframe_insert("energy", frame=f)
        moon.data.keyframe_insert("color", frame=f)
    make_camera([(735, (0.07, -0.38, 1.18), (0.07, 0.33, 1.22), 42),
                 (839, (0.07, -0.18, 1.18), (0.07, 0.33, 1.23), 42)])


def shot07():
    sets.build_set4()
    # serat kolagen: tabung melengkung menyilang ruang makro
    col_m = sets.mat("V7_Collagen", "#6E4A5E", 0.6, emission="#3A2432",
                     emission_strength=0.4)
    rng = random.Random(3)
    for i in range(16):
        y0 = rng.uniform(-0.5, 1.1)
        x0, z0 = rng.uniform(-0.7, 0.7), rng.uniform(-0.1, 1.1)
        sets.tube(f"Collagen{i}", (x0, y0, z0),
                  (x0 + rng.uniform(-0.5, 0.5), y0 + rng.uniform(0.3, 0.8),
                   z0 + rng.uniform(-0.3, 0.3)), 0.016, 0.012, col_m)
    # pori kulit: cincin gelap di latar
    pore = sets.cyl("SkinPore", (0, 1.25, 0.5), 0.55, 0.08,
                    sets.mat("V7_SkinWall", "#4A2E38", 0.75),
                    rot=(R(90), 0, 0), vertices=36)
    viruses = []
    for i, off in enumerate(((0, 0, 0), (-0.22, -0.25, 0.14),
                             (0.20, -0.38, -0.12))):
        v = virus_at(f"Virus{i}", (off[0], -0.35 + off[1], 0.48 + off[2]),
                     scale=0.24, rot=(R(90), 0, 0))
        models.set_virus_pulse(v, 840, 989, period=36, low=2.2, high=4.5)
        key(v, 840, loc=(off[0], -0.35 + off[1], 0.48 + off[2]))
        key(v, 989, loc=(off[0] * 0.7, 0.85 + off[1], 0.58 + off[2]))
        viruses.append(v)
    make_camera([(840, (0.30, -0.75, 0.42), (0, -0.2, 0.48), 45),
                 (989, (0.28, 0.45, 0.60), (0, 0.85, 0.58), 45)])


def shot08():
    sets.build_set4()
    vessel, cells = sets.blood_vessel(loc=(-0.35, 0.15, 0.95), length=2.0)
    for i, c in enumerate(cells):  # patroli naik-turun
        z0 = c.location.z
        key(c, 990, loc=(c.location.x, c.location.y, z0))
        key(c, 1140, loc=(c.location.x, c.location.y, z0 + 0.16))
        key(c, 1289, loc=(c.location.x, c.location.y, z0 - 0.05))
    tunnel = sets.nerve_tunnel(loc=(0.25, 0.15, 1.05), length=2.1, radius=0.14)
    sets.text_plane("Diegetic2CM", "txt_2cm.png", (0.16, -0.06, 1.05), 0.42)
    v = virus_at("VirusMain", (-0.05, 0.05, 0.18), scale=0.26, rot=(0, 0, 0))
    models.set_virus_pulse(v, 990, 1289, period=30)
    key(v, 990, loc=(-0.05, 0.05, 0.18))
    key(v, 1060, loc=(0.25, 0.12, 0.30))    # belok masuk terowongan
    key(v, 1289, loc=(0.25, 0.12, 1.72))    # merambat naik stabil
    make_camera([(990, (0.0, -1.50, 0.30), (0.0, 0.1, 0.42), 50),
                 (1289, (0.0, -1.40, 1.85), (0.02, 0.1, 1.72), 50)])


def shot09():
    sets.build_set1()
    add_character("subject", 9)
    # laptop di meja
    sets.box("S09_LaptopBase", (0.28, 0.02, 0.77), (0.34, 0.24, 0.018),
             sets.mat("V7_Laptop", "#2A3138", 0.4, metallic=0.6))
    sets.box("S09_LaptopScreen", (0.28, 0.13, 0.90), (0.34, 0.015, 0.24),
             sets.mat("V7_LaptopScr", "#5E7E96", 0.3, emission="#4A6E8C",
                      emission_strength=0.35), rot=(R(-12), 0, 0))
    # x-ray: terowongan saraf + virus muncul menembus bahu setelah F1350
    tunnel = sets.nerve_tunnel(loc=(-0.30, 0.30, 0.95), length=1.5,
                               radius=0.10)
    v = virus_at("VirusXray", (-0.30, 0.26, 0.42), scale=0.20)
    for obj in (tunnel, v):
        key_hide(obj, 1290, True)
        key_hide(obj, 1349, True)
        key_hide(obj, 1350, False)
    key(v, 1350, loc=(-0.30, 0.26, 0.42))
    key(v, 1499, loc=(-0.30, 0.26, 1.38))
    for i in (1, 2, 3):
        t = sets.text_plane(f"DiegeticBulan{i}", f"txt_bulan{i}.png",
                            (-0.14, 0.10, 0.55 + i * 0.34), 0.30)
        f_on = 1350 + i * 45
        key_hide(t, 1290, True)
        key_hide(t, f_on - 1, True)
        key_hide(t, f_on, False)
    make_camera([(1290, (0.22, -1.75, 1.25), (0.10, 0.3, 1.02), 42),
                 (1499, (0.06, -1.05, 1.32), (0.0, 0.3, 1.05), 46)])


def shot10():
    sets.build_set4()
    brain = models.build_brain(location=(0, 0.1, 1.28), scale=0.44,
                               name="Brain")
    tunnel = sets.nerve_tunnel(loc=(0, 0.05, 0.30), length=0.85, radius=0.14)
    v = virus_at("VirusMain", (0, 0.02, 0.05), scale=0.24)
    key(v, 1500, loc=(0, 0.02, 0.05))
    key(v, 1535, loc=(0, 0.05, 0.72))       # menembus batang otak
    key(v, 1560, loc=(0, 0.08, 0.95))
    key_hide(v, 1560, False)
    key_hide(v, 1561, True)
    # gelombang kejut merah-magenta emisi 8.0 menyebar
    clay = bpy.data.materials["V7_BrainClay"]
    cb = clay.node_tree.nodes["Principled BSDF"]
    stem = bpy.data.materials["V7_BrainStem"].node_tree.nodes["Principled BSDF"]
    for bsdf, keys in ((stem, ((1500, 0.3), (1535, 3.2), (1619, 2.0))),
                       (cb, ((1500, 0.0), (1535, 0.3), (1565, 1.1),
                             (1619, 1.3)))):
        for f, s in keys:
            bsdf.inputs["Emission Color"].default_value = sets.srgb("#FF1E42")
            bsdf.inputs["Emission Strength"].default_value = s
            bsdf.inputs["Emission Strength"].keyframe_insert(
                "default_value", frame=f)
    shock = sets.sphere("Shockwave", (0, 0.05, 0.78), (0.05,) * 3,
                        sets.mat("V7_Shock", "#FF2A6D", 0.6,
                                 emission="#FF2A6D", emission_strength=1.4,
                                 alpha=0.07), segments=24)
    key(shock, 1534, scale=(0.02,) * 3)
    key_hide(shock, 1534, True)
    key_hide(shock, 1535, False)
    key(shock, 1565, scale=(0.26,) * 3)
    key_hide(shock, 1575, True)
    make_camera([(1500, (0, -1.25, 0.75), (0, 0.05, 0.88), 44),
                 (1619, (0, -0.78, 0.95), (0, 0.08, 1.02), 40)])


def shot11():
    sets.build_set2()
    add_character("subject", 11)
    # kilat listrik ungu halus di pergelangan bekas luka
    spark = sets.light("S11_Spark", (-0.28, -0.05, 0.95), "POINT", 0, 6500,
                       radius=0.08)
    spark.data.color = (0.62, 0.35, 1.0)
    for f, e in ((1620, 0), (1700, 3.5), (1725, 6.0), (1750, 1.5),
                 (1829, 4.0)):
        spark.data.energy = e
        spark.data.keyframe_insert("energy", frame=f)
    make_camera([(1620, (0.45, -0.85, 1.38), (0, 0.78, 1.40), 48),
                 (1829, (0.36, -0.58, 1.40), (0, 0.78, 1.40), 48)])


def shot12():
    sets.build_set1(sofa=True)
    add_character("subject", 12)
    # selimut berlipat menutupi perut-kaki (badan utuh tetap terlihat di atas)
    blanket_m = sets.mat("V7_Blanket", "#4A5E73", 0.95)
    bl = sets.box("S12_Blanket", (0.28, 0.62, 0.66), (1.05, 0.72, 0.16),
                  blanket_m, bevel=0.07)
    for i in range(4):  # lipatan kain
        sets.cyl(f"S12_Fold{i}", (-0.06 + i * 0.24, 0.62, 0.745), 0.035, 0.68,
                 blanket_m, rot=(R(90), 0, 0), vertices=16)
    # meja samping: obat flu + termometer
    sets.box("S12_SideTable", (-0.55, 0.35, 0.28), (0.42, 0.36, 0.55),
             sets.wood_mat())
    sets.cyl("S12_Medicine", (-0.62, 0.30, 0.62), 0.035, 0.12,
             sets.mat("V7_MedBottle", "#C46A2E", 0.35))
    sets.cyl("S12_MedCap", (-0.62, 0.30, 0.70), 0.030, 0.035,
             sets.mat("V7_Porcelain", "#E2E8F0", 0.3))
    sets.box("S12_MedBox", (-0.45, 0.38, 0.60), (0.13, 0.05, 0.09),
             sets.mat("V7_MedBox", "#3E7A8C", 0.7), rot=(0, 0, R(18)))
    sets.tube("S12_Thermometer", (-0.50, 0.24, 0.575), (-0.36, 0.20, 0.575),
              0.008, 0.005, sets.glass_mat("V7_Thermo", roughness=0.08))
    # otak menyala merah di dalam kepala semi-transparan setelah F1910
    brain = models.build_brain(location=(-0.58, 0.82, 1.04), scale=0.20,
                               name="BrainGlow")
    clay = bpy.data.materials["V7_BrainClay"]
    cb = clay.node_tree.nodes["Principled BSDF"]
    for f, s in ((1830, 0.0), (1910, 2.6), (2009, 3.2)):
        cb.inputs["Emission Color"].default_value = sets.srgb("#FF1E42")
        cb.inputs["Emission Strength"].default_value = s
        cb.inputs["Emission Strength"].keyframe_insert("default_value",
                                                       frame=f)
    key_hide(brain, 1830, True)
    key_hide(brain, 1909, True)
    key_hide(brain, 1910, False)
    make_camera([(1830, (-0.30, -1.95, 1.35), (0.05, 0.6, 0.68), 44),
                 (2009, (-0.15, -1.35, 1.50), (-0.10, 0.6, 0.72), 44)])


def shot13():
    objs = sets.build_set1()
    add_character("subject", 13)
    glass = sets.build_glass(loc=(0.05, -0.02, 0.82))
    # F2010-2085 digenggam diangkat ke mulut; lepas F2086 di (0.15,-0.10,1.15)
    key(glass, 2010, loc=(0.05, -0.02, 0.82), rot=(0, 0, 0))
    key(glass, 2050, loc=(0.10, -0.06, 1.02), rot=(R(-8), 0, R(4)))
    key(glass, 2085, loc=(0.15, -0.10, 1.15), rot=(R(-16), 0, R(6)))
    # jatuh dipercepat kuadratik (gravitasi) menghantam lantai tepat F2119
    for f in range(2086, 2120, 3):
        t = (f - 2086) / 33.0
        z = 1.15 - (1.15 - 0.02) * t * t
        key(glass, f, loc=(0.15 + 0.03 * t, -0.10 - 0.02 * t, z),
            rot=(R(-16 - 130 * t), R(40 * t), R(6 + 60 * t)))
    key(glass, 2119, loc=(0.18, -0.12, 0.02), rot=(R(-146), R(40), R(66)))
    key_hide(glass, 2119, False)
    key_hide(glass, 2120, True)
    # 12 serpihan kaca menyebar HANYA setelah pecah F2119
    rng = random.Random(12)
    shard_m = sets.glass_mat("V7_Shard", roughness=0.05)
    for i in range(12):
        a = i / 12 * 2 * math.pi + rng.uniform(-0.2, 0.2)
        dist = rng.uniform(0.10, 0.34)
        sx, sy = 0.18 + dist * math.cos(a), -0.12 + dist * math.sin(a) * 0.7
        shard = sets.cyl(f"Shard{i}", (0.18, -0.12, 0.02),
                         rng.uniform(0.03, 0.062), 0.005, shard_m, vertices=3)
        key(shard, 2119, loc=(0.18, -0.12, 0.03),
            rot=(rng.uniform(0, 3), rng.uniform(0, 3), rng.uniform(0, 3)))
        key_hide(shard, 2010, True)
        key_hide(shard, 2118, True)
        key_hide(shard, 2119, False)
        key(shard, 2121, loc=(0.18 + (sx - 0.18) * 0.55,
                              -0.12 + (sy + 0.12) * 0.55, 0.02),
            rot=(rng.uniform(0, 0.4), rng.uniform(0, 0.4), a))
        key(shard, 2145, loc=(sx, sy, 0.012),
            rot=(rng.uniform(0, 0.4), rng.uniform(0, 0.4), a))
        key(shard, 2279, loc=(sx, sy, 0.012))
    # genangan air HANYA setelah pecah
    puddle = sets.cyl("S13_Puddle", (0.18, -0.12, 0.004), 0.30, 0.006,
                      sets.mat("V7_Spill", "#22303C", 0.06, metallic=0.15))
    puddle.scale = (1.0, 0.72, 1.0)
    key(puddle, 2119, scale=(0.30, 0.22, 1.0))
    key_hide(puddle, 2010, True)
    key_hide(puddle, 2118, True)
    key_hide(puddle, 2119, False)
    key(puddle, 2140, scale=(0.85, 0.61, 1.0))
    key(puddle, 2180, scale=(1.0, 0.72, 1.0))
    key(puddle, 2279, scale=(1.05, 0.75, 1.0))
    # lampu ruangan padam perlahan F2181-2279
    spot = objs["spot"]
    for f, e in ((2010, 180), (2180, 150), (2279, 18)):
        spot.data.energy = e
        spot.data.keyframe_insert("energy", frame=f)
    make_camera([(2010, (0.42, -0.65, 1.35), (0.22, 0.05, 1.12), 42),
                 (2085, (0.42, -0.65, 1.35), (0.20, 0.0, 1.10), 42),
                 (2119, (0.35, -0.85, 0.45), (0.24, -0.02, 0.12), 46),
                 (2279, (0.35, -0.85, 0.45), (0.26, 0.05, 0.30), 46)])


def shot14():
    sets.build_set4()
    globe_m = sets.image_mat("GlobeMat", os.path.join(sets.TEX, "globe.png"),
                             emission_strength=0.55)
    globe_m.node_tree.nodes["Principled BSDF"].inputs[
        "Roughness"].default_value = 0.55
    globe = sets.sphere("Globe", (0, 0.25, 1.28), (0.56,) * 3, globe_m,
                        segments=48)
    key(globe, 2280, rot=(R(8), 0, R(-50)))
    key(globe, 2459, rot=(R(8), 0, R(22)))   # 12°/detik x 6 detik
    # titik cahaya merah menyala beruntun di permukaan
    rng = random.Random(59)
    dot_m = sets.mat("V7_DeathDot", "#FF3040", 0.5, emission="#FF1E42",
                     emission_strength=5.0)
    for i in range(42):
        th, ph = rng.uniform(0, 2 * math.pi), rng.uniform(-1.0, 1.0)
        r = 0.565
        loc = (r * math.cos(ph) * math.sin(th), 0.25 - r * math.cos(ph) *
               math.cos(th) * 0.55, 1.28 + r * math.sin(ph))
        if loc[1] > 0.55:
            continue
        dot = sets.sphere(f"DeathDot{i}", loc, (0.021,) * 3, dot_m,
                          segments=10)
        f_on = 2300 + i * 3
        key_hide(dot, 2280, True)
        key_hide(dot, f_on - 1, True)
        key_hide(dot, f_on, False)
    sets.text_plane("Diegetic59000", "txt_59000.png", (0, -0.62, 0.70), 0.52)
    sets.text_plane("Diegetic9Menit", "txt_9menit.png", (0, -0.62, 0.57), 0.42)
    make_camera([(2280, (0, -2.40, 1.20), (0, 0.25, 1.12), 36),
                 (2459, (0.45, -2.20, 1.35), (0, 0.25, 1.12), 36)])


def shot15():
    sets.build_set3()
    add_character("subject", 15)
    # kilas rewind cyan 15 frame
    flash = sets.light("S15_Rewind", (0, -0.8, 1.4), "POINT", 90, 6500,
                       radius=0.5)
    flash.data.color = (0.1, 0.95, 0.9)
    for f, e in ((2460, 90), (2475, 0), (2609, 0)):
        flash.data.energy = e
        flash.data.keyframe_insert("energy", frame=f)
    make_camera([(2460, (-0.95, -1.90, 1.15), (-0.80, 0, 0.98), 42),
                 (2535, (0.02, -1.80, 1.15), (0.48, 0.05, 0.98), 42),
                 (2609, (0.45, -1.65, 1.15), (0.90, 0.1, 0.95), 42)])


def shot16():
    sets.build_set3(sink=True)
    add_character("subject", 16)
    # kucuran air keran + busa sabun melimpah (F2610-2725)
    stream_m = sets.glass_mat("V7_Stream", ior=1.333, roughness=0.08,
                              tint="#DCEEF2")
    stream = sets.cyl("S16_Stream", (-0.65, 0.34, 1.02), 0.016, 0.30, stream_m,
                      vertices=16)
    key_hide(stream, 2610, False)
    key_hide(stream, 2725, False)
    key_hide(stream, 2726, True)
    foam_m = sets.mat("V7_Foam", "#F2F6F8", 0.65)
    rng = random.Random(16)
    for i in range(26):
        s = sets.sphere(f"S16_Foam{i}",
                        (-0.65 + rng.uniform(-0.20, 0.20),
                         0.32 + rng.uniform(-0.14, 0.14),
                         0.97 + rng.uniform(0, 0.05)),
                        (rng.uniform(0.02, 0.05),) * 3, foam_m, segments=14)
        key_hide(s, 2610, False)
        key_hide(s, 2725, False)
        key_hide(s, 2726, True)
    timer = sets.text_plane("DiegeticTimer", "txt_timer.png",
                            (-1.52, 0.30, 1.75), 0.62,
                            rot=(R(90), 0, R(90)))
    key_hide(timer, 2610, False)
    key_hide(timer, 2725, False)
    key_hide(timer, 2726, True)
    # makro: molekul sabun amphiphilic memecah selubung virus (F2726-2849)
    sets.build_set4()
    bd = sets.plane("S16_MacroBg", (0, 0.85, 0.55), (3.2, 2.4),
                    sets.mat("V7_MacroBg", "#090714", 1.0))
    key_hide(bd, 2610, True); key_hide(bd, 2725, True); key_hide(bd, 2726, False)
    v = virus_at("VirusMacro", (0, 0.15, 0.55), scale=0.55, rot=(R(70), 0, R(20)))
    key_hide(v, 2610, True)
    key_hide(v, 2725, True)
    key_hide(v, 2726, False)
    key(v, 2726, loc=(0, 0.15, 0.55), rot=(R(70), 0, R(20)))
    key(v, 2849, loc=(0, 0.15, 0.55), rot=(R(85), 0, R(55)))
    soap_head = sets.mat("V7_SoapHead", "#9AD8FF", 0.35,
                         emission="#3E8CA8", emission_strength=1.2)
    soap_tail = sets.mat("V7_SoapTail", "#FFE2A8", 0.5,
                         emission="#A87A3E", emission_strength=0.7)
    for i in range(22):
        a = i / 22 * 2 * math.pi
        r0, r1 = 0.62, 0.30
        cx, cz = math.cos(a), 0.55 + math.sin(a)
        head = sets.sphere(f"SoapMol{i}",
                           (r0 * math.cos(a), 0.15, 0.55 + r0 * math.sin(a)),
                           (0.035,) * 3, soap_head, segments=14)
        tail = sets.tube(f"SoapTail{i}",
                         (r0 * math.cos(a), 0.15, 0.55 + r0 * math.sin(a)),
                         ((r0 + 0.09) * math.cos(a), 0.15,
                          0.55 + (r0 + 0.09) * math.sin(a)),
                         0.010, 0.006, soap_tail)
        for obj, rr in ((head, r1),):
            key(obj, 2726, loc=(r0 * math.cos(a), 0.15, 0.55 + r0 * math.sin(a)))
            key(obj, 2780, loc=(rr * math.cos(a), 0.15, 0.55 + rr * math.sin(a)))
            key(obj, 2849, loc=((rr - 0.05) * math.cos(a), 0.15,
                                0.55 + (rr - 0.05) * math.sin(a)))
            key_hide(obj, 2610, True)
            key_hide(obj, 2725, True)
            key_hide(obj, 2726, False)
        key_hide(tail, 2610, True)
        key_hide(tail, 2725, True)
        key_hide(tail, 2726, False)
    # selubung virus hancur: inti meredup + serpihan lipid
    core_m = bpy.data.materials[v["core_material"]]
    cb = core_m.node_tree.nodes["Principled BSDF"]
    for f, s in ((2726, 4.5), (2780, 2.4), (2849, 0.4)):
        cb.inputs["Emission Strength"].default_value = s
        cb.inputs["Emission Strength"].keyframe_insert("default_value",
                                                       frame=f)
    make_camera([(2610, (-0.25, -0.95, 1.12), (-0.45, 0.25, 1.0), 42),
                 (2725, (-0.30, -0.80, 1.10), (-0.55, 0.30, 0.98), 42),
                 (2726, (0, -0.95, 0.62), (0, 0.15, 0.55), 45),
                 (2849, (0, -0.35, 0.50), (0, 0.15, 0.55), 45)])


def shot17():
    sets.build_set1(sofa=False)
    add_character("subject", 17)
    add_character("medic", 17)
    # spuit 14cm digenggam medis, jarum ke lengan atas subjek
    syringe = sets.build_syringe(loc=(-0.02, -0.06, 1.22),
                                 rot=(0, R(78), R(-12)))
    key(syringe, 2850, loc=(-0.06, -0.06, 1.26), rot=(0, R(78), R(-12)))
    key(syringe, 2900, loc=(0.02, -0.06, 1.22), rot=(0, R(82), R(-8)))
    key(syringe, 2940, loc=(0.04, -0.06, 1.21), rot=(0, R(84), R(-6)))
    key_hide(syringe, 2850, False)
    key_hide(syringe, 2940, False)
    key_hide(syringe, 2941, True)
    # terowongan saraf: perisai cyan-emas menghancurkan virus sebelum otak
    sets.build_set4()
    bd = sets.plane("S17_MacroBg", (0.55, 1.05, 1.05), (3.4, 2.4),
                    sets.mat("V7_MacroBg", "#090714", 1.0))
    key_hide(bd, 2850, True); key_hide(bd, 2940, True); key_hide(bd, 2941, False)
    tunnel = sets.nerve_tunnel(loc=(0.55, 0.55, 1.05), length=1.7, radius=0.17,
                               rot=(0, R(90), 0))
    brain = models.build_brain(location=(1.55, 0.55, 1.28), scale=0.42,
                               name="BrainGate")
    viruses = []
    for i, x in enumerate((0.95, 1.08, 0.82)):
        v = virus_at(f"VirusShield{i}", (x, 0.52, 1.05 + (i - 1) * 0.07),
                     scale=0.20, rot=(0, R(90), 0))
        viruses.append(v)
    shield = sets.cyl("ShieldWave", (-0.15, 0.55, 1.05), 0.20, 0.03,
                      sets.mat("V7_Shield", "#7FFFE8", 0.4,
                               emission="#FFD76A", emission_strength=3.2,
                               alpha=0.55), rot=(0, R(90), 0), vertices=32)
    for obj in [tunnel, brain, shield] + viruses:
        key_hide(obj, 2850, True)
        key_hide(obj, 2940, True)
        key_hide(obj, 2941, False)
    key(shield, 2941, loc=(-0.15, 0.55, 1.05))
    key(shield, 2990, loc=(0.78, 0.55, 1.05))
    key(shield, 3059, loc=(1.02, 0.55, 1.05))
    for v in viruses:  # hancur saat perisai tiba (~F2995-3010)
        key(v, 2990, scale=0.20)
        key(v, 3012, scale=0.02)
        key_hide(v, 3012, False)
        key_hide(v, 3013, True)
    make_camera([(2850, (0.20, -1.35, 1.25), (0.05, 0.05, 1.15), 40),
                 (2940, (0.12, -0.95, 1.22), (0.08, 0.0, 1.18), 40),
                 (2941, (0.0, -0.80, 1.18), (0.55, 0.55, 1.06), 42),
                 (3059, (0.25, -0.75, 1.20), (0.75, 0.55, 1.08), 42)])


def shot18():
    objs = sets.build_set3(clinic_door=True)
    add_character("subject", 18)
    # plester rapi di pergelangan tangan
    band = sets.box("S18_Bandage", (0.24, 0.95, 0.92), (0.09, 0.02, 0.045),
                    sets.mat("V7_Bandage", "#E8DCC8", 0.8), rot=(0, 0, R(24)))
    key(band, 3060, loc=(0.24, 1.02, 0.92))
    key(band, 3165, loc=(0.22, -0.08, 0.92))
    key(band, 3239, loc=(0.24, -0.88, 0.92))
    # pintu geser membuka total 1.2m F3065-3105 (tiap daun 0.6m)
    for door, sgn in zip(objs["doors"], (-1, 1)):
        key(door, 3060, loc=(sgn * 0.30, 1.20, 0))
        key(door, 3065, loc=(sgn * 0.30, 1.20, 0))
        key(door, 3105, loc=(sgn * 0.90, 1.20, 0))
        key(door, 3239, loc=(sgn * 0.90, 1.20, 0))
    # matahari pagi menghangatkan lantai + fade to black F3225-3239
    sun = objs["sun"]
    for f, e in ((3060, 220), (3165, 430), (3225, 430), (3239, 40)):
        sun.data.energy = e
        sun.data.keyframe_insert("energy", frame=f)
    vs = bpy.context.scene.view_settings
    for f, ex in ((3060, 0.15), (3225, 0.15), (3239, -3.2)):
        vs.exposure = ex
        vs.keyframe_insert("exposure", frame=f)
    make_camera([(3060, (0, -1.20, 1.15), (0, 1.0, 1.05), 38),
                 (3239, (0, -2.50, 1.45), (0, -0.2, 0.95), 35)])


BUILDERS = {i: globals()[f"shot{i:02d}"] for i in range(1, 19)}


def build_shot(shot, samples=48):
    clear_scene()
    setup_render(samples)
    BUILDERS[shot]()
    sc = bpy.context.scene
    f0, f1, _ = timeline.SHOTS[shot]
    sc.frame_start, sc.frame_end = f0, f1
    return sc


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    mode = argv[0]
    shot = int(argv[1])
    if mode == "still":
        frame, out = int(argv[2]), argv[3]
        samples = int(argv[4]) if len(argv) > 4 else 48
        sc = build_shot(shot, samples)
        sc.frame_set(frame)
        sc.render.filepath = os.path.abspath(out)
        bpy.ops.render.render(write_still=True)
        print(f"STILL OK S{shot:02d} F{frame:04d} -> {out}")
    elif mode == "frames":
        f0, f1, outdir = int(argv[2]), int(argv[3]), argv[4]
        samples = int(argv[5]) if len(argv) > 5 else 48
        sc = build_shot(shot, samples)
        os.makedirs(outdir, exist_ok=True)
        sc.render.filepath = os.path.join(os.path.abspath(outdir), "F")
        sc.frame_start, sc.frame_end = f0, f1
        sc.frame_set(f0)
        for ob in bpy.data.objects:
            if ob.data and hasattr(ob.data, "materials") and ob.data.materials:
                m = ob.data.materials[0]
                if m and "subject" in m.name.lower() or (m and "Subject" in m.name):
                    tex = m.node_tree.nodes.get("Image Texture")
                    print("DEBUGMAT", ob.name, m.name,
                          getattr(m, "surface_render_method", "NOATTR"),
                          getattr(m, "blend_method", "NOATTR"),
                          tex.image.filepath if tex and tex.image else None,
                          tex.image.size[:] if tex and tex.image else None,
                          tex.image.has_data if tex and tex.image else None)
        bpy.ops.render.render(animation=True)
        print(f"FRAMES OK S{shot:02d} F{f0:04d}-F{f1:04d} -> {outdir}")
    elif mode == "blend":
        sc = build_shot(shot, 48)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(argv[2]))
        print(f"BLEND OK S{shot:02d} -> {argv[2]}")
    else:
        raise SystemExit(f"mode tak dikenal: {mode}")


if __name__ == "__main__":
    main()
