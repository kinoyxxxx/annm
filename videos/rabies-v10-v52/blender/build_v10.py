#!/usr/bin/env python3
"""CLI render V10 di Blender headless.
  blender -b --python build_v10.py -- g0 <darto|rani|dito|anjing|peluru> <outdir>
  blender -b --python build_v10.py -- bench <f0> <f1> <outdir>
  blender -b --python build_v10.py -- still <frame> <s21|s22> <out.png> [eevee|cycles]
Env: V10_RES_PCT (QC lokal), V10_SAMPLES."""
import math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from v10lib import *

RES_PCT = int(os.environ.get('V10_RES_PCT', '100'))
SAMPLES = int(os.environ.get('V10_SAMPLES', '0'))

def finish_setup(res, samples, backend='eevee'):
    setup_render(res, SAMPLES or samples, backend)
    bpy.context.scene.render.resolution_percentage = RES_PCT
    setup_post()
    return make_camera()

def delete_studio():
    for o in list(bpy.data.objects):
        if o.name.startswith(('studio', 'cyclorama', 'lantai_studio', 'petromak',
                              'meja_studio', 'tangki_petromak', 'leher_petromak',
                              'kaca_petromak', 'nyala_petromak', 'tudung_petromak',
                              'gagang_petromak')) or o.type == 'LIGHT':
            bpy.data.objects.remove(o, do_unlink=True)

EXPR5 = {'darto': ['netral', 'lelah', 'gelisah', 'ngeri', 'pasrah'],
         'rani': ['netral', 'peduli', 'serius', 'gelisah', 'ceria'],
         'dito': ['netral', 'ceria', 'kaget', 'berani', 'lega']}

def job_g0(key, outdir):
    os.makedirs(outdir, exist_ok=True)
    clear_scene(); setup_world('#20242B', 0.5)
    cam = finish_setup((720, 1280), 32)
    build_studio(dark=False)
    if key in CHARS:
        char = Character(key); root = char.root; H = char.H
        dist = 3.05 if key != 'dito' else 2.55
        tz = 0.84 if key != 'dito' else 0.68
        head_z = char.spec['hip_z'] + char.spec['torso_h'] * H + 0.40 * H
        def pose_std(expr='netral', walk=0.0, phase=0.0):
            p = standing_pose(char, phase, walk); p['expr'] = expr
            if key == 'rani': p['ponytail_sway'] = 0.03 * math.sin(phase * 6.28)
            char.pose(p)
        def shot(name, rotz, cpos, ctgt, fov=34, fstop=4.0):
            root.rotation_euler = (0, 0, math.radians(rotz))
            aim_camera(cam, cpos, ctgt, fov, 0, fstop=fstop)
            t0 = time.time(); render_to(os.path.join(outdir, name + '.png'))
            print(f"RENDER {name} {time.time()-t0:.1f}s", flush=True)
        pose_std()
        shot('sudut_depan', 180, (0, -dist, tz + 0.12), (0, 0, tz))
        shot('sudut_34', 142, (0, -dist, tz + 0.12), (0, 0, tz))
        shot('sudut_samping', 262, (0, -dist, tz + 0.12), (0, 0, tz))
        for e in EXPR5[key]:
            pose_std(e)
            shot(f'ekspresi_{e}', 180, (0.16, -1.85, head_z + 0.04), (0, 0, head_z - 0.03), fov=27, fstop=3.2)
        for g in GESTURE_ORDER:
            p = standing_pose(char); p['expr'] = 'netral'
            p['wrist_r'] = (0.55*H, 0.58*H, 1.04 if key != 'dito' else 0.88)
            p['finger_r'] = (0.08, 0.18, 1); p['palm_r'] = (0, 1, 0.12)
            p['gesture_r'] = g
            if g == 'genggam': p['finger_r'] = (0, 1, 0.25); p['palm_r'] = (-1, 0.15, 0)
            if g == 'datar': p['finger_r'] = (0, 1, 0.05); p['palm_r'] = (0, 0.1, 1)
            if g == 'gosok': p['finger_r'] = (0.2, 0.8, -0.5); p['palm_r'] = (0, 0.3, -1)
            if g == 'lambai': p['finger_r'] = (0.55, 0.15, 1); p['palm_r'] = (0.2, 1, 0)
            if g == 'kepal': p['finger_r'] = (0, 0.4, 1); p['palm_r'] = (0, 1, -0.3)
            if g == 'jempol': p['finger_r'] = (0, 0.2, 1); p['palm_r'] = (-0.6, 0.8, 0)
            char.pose(p)
            hw = (-0.55*H, -0.58*H, p['wrist_r'][2] + 0.07)
            shot(f'gestur_{g}', 180, (hw[0] + 0.10, hw[1] - 1.05, hw[2] + 0.05), hw, fov=25, fstop=3.5)
        pose_std(walk=0.0); shot('pose_diam', 168, (0, -dist, tz + 0.1), (0, 0, tz))
        pose_std(walk=1.0, phase=0.22); shot('pose_jalan', 196, (0, -dist, tz + 0.1), (0, 0, tz))
        pose_std()
        for i in range(8):
            shot(f'turntable_{i}', 180 + i * 45, (0, -dist, tz + 0.12), (0, 0, tz))
        # siluet: film transparan
        for o in bpy.data.objects:
            if o.name in ('cyclorama_studio', 'lantai_studio'): o.hide_render = True
        bpy.context.scene.render.film_transparent = True
        shot('siluet_alpha', 180, (0, -dist, tz + 0.12), (0, 0, tz))
        bpy.context.scene.render.film_transparent = False
        for o in bpy.data.objects:
            if o.name in ('cyclorama_studio', 'lantai_studio'): o.hide_render = False
        pose_std('gelisah' if key == 'darto' else 'peduli' if key == 'rani' else 'ceria')
        lint = scene_lint(cam, f'g0_{key}', depth_check=False)
    elif key == 'anjing':
        dog = Dog(); root = dog.root
        def shot(name, rotz, cpos=(0, -3.55, 0.72), ctgt=(0, 0, 0.44), fov=34):
            root.rotation_euler = (0, 0, math.radians(rotz))
            aim_camera(cam, cpos, ctgt, fov, 0, fstop=4.0)
            t0 = time.time(); render_to(os.path.join(outdir, name + '.png'))
            print(f"RENDER {name} {time.time()-t0:.1f}s", flush=True)
        dog.pose(); shot('sudut_depan', 180); shot('sudut_34', 140); shot('sudut_samping', 262)
        for i, (nm, kw) in enumerate([('netral', {}), ('mengendus', dict(head_pitch=-32)),
                ('waspada', dict(head_pitch=10, crouch=0.5)), ('ceria', dict(wag=0.3)),
                ('merunduk', dict(crouch=1.0, head_pitch=-14))]):
            dog.pose(**kw); shot(f'ekspresi_{nm}', 168, (0.42, -2.65, 0.82), (0, 0.10, 0.48), fov=30)
        for i in range(10):
            dog.pose(phase=i / 10, walk=1.0, wag=i / 5, head_pitch=-8 + 10 * math.sin(i))
            shot(f'gestur_{i+1:02d}', 196)
        dog.pose(); shot('pose_diam', 168)
        dog.pose(phase=0.3, walk=1.0, wag=0.4); shot('pose_jalan', 196)
        dog.pose()
        for i in range(8): shot(f'turntable_{i}', 180 + i * 45)
        for o in bpy.data.objects:
            if o.name in ('cyclorama_studio', 'lantai_studio'): o.hide_render = True
        bpy.context.scene.render.film_transparent = True
        shot('siluet_alpha', 180)
        bpy.context.scene.render.film_transparent = False
        for o in bpy.data.objects:
            if o.name in ('cyclorama_studio', 'lantai_studio'): o.hide_render = False
        lint = scene_lint(cam, 'g0_anjing', depth_check=False)
    else:  # peluru
        pel = Peluru(0.52); root = pel.root; root.location = (0, 0, 0.72)
        def shot(name, rotz, rotx=-16, cpos=(0, -1.65, 0.85), ctgt=(0, 0, 0.72), fov=32):
            root.rotation_euler = (math.radians(rotx), 0, math.radians(rotz))
            aim_camera(cam, cpos, ctgt, fov, 0, fstop=3.5)
            t0 = time.time(); render_to(os.path.join(outdir, name + '.png'))
            print(f"RENDER {name} {time.time()-t0:.1f}s", flush=True)
        shot('sudut_depan', 0); shot('sudut_34', 40); shot('sudut_samping', 90, rotx=0)
        for i, (nm, stealth, rx) in enumerate([('netral', False, -16), ('siluman', True, -16),
                ('menukik', False, 38), ('melayang', False, -42), ('tegak', False, 0)]):
            pel.set_stealth(stealth); shot(f'ekspresi_{nm}', i * 24, rotx=rx)
        pel.set_stealth(False)
        for i in range(10):
            pel.set_stealth(i in (3, 7))
            shot(f'gestur_{i+1:02d}', i * 36, rotx=-16 + 22 * math.sin(i * 1.3))
        pel.set_stealth(False)
        shot('pose_diam', 0); shot('pose_jalan', 55, rotx=24)
        for i in range(8): shot(f'turntable_{i}', i * 45)
        for o in bpy.data.objects:
            if o.name in ('cyclorama_studio', 'lantai_studio'): o.hide_render = True
        bpy.context.scene.render.film_transparent = True
        shot('siluet_alpha', 0)
        bpy.context.scene.render.film_transparent = False
        for o in bpy.data.objects:
            if o.name in ('cyclorama_studio', 'lantai_studio'): o.hide_render = False
        lint = scene_lint(cam, 'g0_peluru', depth_check=False)
    # lampu set contoh (studio gelap petromak + rim bulan)
    delete_studio(); build_studio(dark=True)
    setup_world('#10141C', 0.35)
    if key in CHARS:
        aim_camera(cam, (0.35, -3.0 if key != 'dito' else -2.5, 1.0),
                   (0, 0, 0.84 if key != 'dito' else 0.68), 34, 0, fstop=3.2)
        root.rotation_euler = (0, 0, math.radians(166))
    elif key == 'anjing':
        aim_camera(cam, (0.2, -3.5, 0.72), (0, 0, 0.44), 34, 0, fstop=3.2)
        root.rotation_euler = (0, 0, math.radians(166))
    else:
        aim_camera(cam, (0.25, -1.6, 0.9), (0, 0, 0.72), 32, 0, fstop=3.0)
        root.rotation_euler = (math.radians(-16), 0, math.radians(24))
    t0 = time.time(); render_to(os.path.join(outdir, 'lampu_set.png'))
    print(f"RENDER lampu_set {time.time()-t0:.1f}s", flush=True)
    print("G0_DONE", key, "lint_ok", lint['ok'], lint['problems'])

def job_bench(f0, f1, outdir, backend='eevee'):
    os.makedirs(outdir, exist_ok=True)
    clear_scene(); setup_world('#1A222C', 0.85)
    cam = finish_setup((1080, 1920), 16, backend)
    bench = Bench()
    bench.pose(2120); bench_camera(cam, 2120, 's21')
    bpy.context.view_layer.update()
    lint = scene_lint(cam, 'bench_s21')
    if not lint['ok']:
        print("LINT_GAGAL", lint['problems']); sys.exit(3)
    bench.pose(2094)
    print(f"KONTAK_F2094 jarak_wrist_socket={bench.contact_dist:.4f}m "
          f"({bench.contact_dist/bench.darto.H:.3f}H)", flush=True)
    times = []
    for F in range(f0, f1 + 1):
        bench.pose(F)
        for which in ('s21', 's22'):
            bench_camera(cam, F, which)
            t0 = time.time()
            render_to(os.path.join(outdir, f'{which}_F{F:04d}.png'))
            dt = time.time() - t0; times.append(dt)
            print(f"FRAME {which} F{F} {dt:.1f}s", flush=True)
    if times:
        print(f"BENCH_DONE frames={len(times)} rata2={sum(times)/len(times):.1f}s "
              f"max={max(times):.1f}s backend={backend}")

def job_still(F, which, out, backend='eevee'):
    clear_scene(); setup_world('#1A222C', 0.85)
    cam = finish_setup((1080, 1920), 16 if backend == 'eevee' else 32, backend)
    bench = Bench(); bench.pose(F); bench_camera(cam, F, which)
    bpy.context.view_layer.update()
    lint = scene_lint(cam, f'still_{which}_F{F}')
    print(f"KONTAK jarak={bench.contact_dist:.4f}m")
    t0 = time.time(); render_to(out)
    print(f"STILL_DONE {out} {time.time()-t0:.1f}s backend={backend} lint_ok={lint['ok']}")

def job_audit(outdir):
    """Audit pose kontak permukaan semua karakter: duduk/berbaring/berdiri/
    jalan, sudut samping (profil kontak) + depan untuk duduk. Bangku kayu
    permukaan 0,38 m + matras 0,06 m + bayangan kontak."""
    os.makedirs(outdir, exist_ok=True)
    wood = mat_tex('kayu_mat', 'kayu.png', rough=0.72)
    for key in ('darto', 'rani', 'dito'):
        clear_scene(); setup_world('#20242B', 0.5)
        cam = finish_setup((720, 1280), 24)
        build_studio(dark=False)
        # bangku: permukaan duduk z=0,38, tepi depan lokal y=+0,20 dari root
        bench = bpy.data.objects.new('bangku_audit', None)
        bpy.context.collection.objects.link(bench)
        box3('dudukan_bangku_audit', (0, -0.06, 0.355), (0.95, 0.52, 0.05), wood, bench, bev=0.010)
        for sx, sy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            box3(f'kaki_bangku_audit_{sx}_{sy}', (sx*0.40, -0.06 + sy*0.19, 0.165),
                 (0.06, 0.06, 0.33), wood, bench, bev=0.008)
        contact_blob('bayangan_duduk_audit', (0, -0.02, 0.384), (0.30, 0.24, 0.006), bench, alpha=0.36)
        contact_blob('bayangan_kaki_audit_r', (0.13, 0.40, 0.004), (0.11, 0.17, 0.005), bench, alpha=0.34)
        contact_blob('bayangan_kaki_audit_l', (-0.14, 0.38, 0.004), (0.11, 0.17, 0.005), bench, alpha=0.34)
        char = Character(key); root = char.root
        def shot(name, rotz, cpos=(0.18, -3.70, 0.82), ctgt=(0.18, 0.02, 0.60)):
            root.rotation_euler = (0, 0, math.radians(rotz))
            aim_camera(cam, cpos, ctgt, 36, 0, fstop=4.0)
            t0 = time.time(); render_to(os.path.join(outdir, f'{key}_{name}.png'))
            print(f"RENDER {key}_{name} {time.time()-t0:.1f}s", flush=True)
        char.pose(seated_pose(char, 0.38)); shot('duduk_samping', 262)
        shot('duduk_depan', 180)
        bench.hide_render = True
        for o in bench.children: o.hide_render = True
        mat = box3('matras_audit', (0, -0.25, 0.03), (0.85, 1.90, 0.06),
                   mat_color('matras_audit_mat', '#B9C4C9', rough=0.95, var=0.05), None, bev=0.02)
        contact_blob('bayangan_bareng_audit', (0, -0.20, 0.064), (0.34, 0.75, 0.006), None, alpha=0.30)
        char.pose(lying_pose(char, 0.06)); shot('berbaring_samping', 262, (-0.05, -5.30, 0.70), (-0.05, 0.02, 0.30))
        mat.hide_render = True
        char.pose(standing_pose(char)); shot('berdiri_samping', 262)
        char.pose(standing_pose(char, phase=0.22, walk=1.0)); shot('jalan_samping', 262)
    # anjing: duduk/berbaring/berdiri/jalan
    clear_scene(); setup_world('#20242B', 0.5)
    cam = finish_setup((720, 1280), 24); build_studio(dark=False)
    contact_blob('bayangan_anjing_audit', (0, 0, 0.004), (0.34, 0.55, 0.005), None, alpha=0.32)
    dog = Dog(); root = dog.root
    def dshot(name):
        root.rotation_euler = (0, 0, math.radians(262))
        aim_camera(cam, (0.10, -4.05, 0.70), (0.10, 0.02, 0.42), 36, 0, fstop=4.0)
        t0 = time.time(); render_to(os.path.join(outdir, f'anjing_{name}.png'))
        print(f"RENDER anjing_{name} {time.time()-t0:.1f}s", flush=True)
    dog.pose(sit=1.0); dshot('duduk_samping')
    dog.pose(lie=1.0); dshot('berbaring_samping')
    dog.pose(); dshot('berdiri_samping')
    dog.pose(phase=0.3, walk=1.0, wag=0.4); dshot('jalan_samping')
    print("AUDIT_DONE")

if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--') + 1:]
    if args[0] == 'g0': job_g0(args[1], args[2])
    elif args[0] == 'bench': job_bench(int(args[1]), int(args[2]), args[3])
    elif args[0] == 'audit': job_audit(args[1])
    elif args[0] == 'still':
        job_still(int(args[1]), args[2], args[3], args[4] if len(args) > 4 else 'eevee')
