#!/usr/bin/env python3
"""scene_lint §11.2 standalone di Blender:
  blender -b --python scene_lint.py -- bench
  blender -b --python scene_lint.py -- g0 darto"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from v10lib import *

args = sys.argv[sys.argv.index('--') + 1:]
clear_scene(); setup_world('#141A20', 0.5)
setup_render((1080, 1920), 64)
cam = make_camera(); setup_post()
if args[0] == 'bench':
    bench = Bench(); bench.pose(2120); bench_camera(cam, 2120, 's21')
    bpy.context.view_layer.update()
    r1 = scene_lint(cam, 'bench_s21_F2120')
    bench.pose(2160); bench_camera(cam, 2160, 's22')
    bpy.context.view_layer.update()
    r2 = scene_lint(cam, 'bench_s22_F2160')
    bench.pose(2094)
    print(f"KONTAK_F2094 jarak={bench.contact_dist:.4f}m ({bench.contact_dist/bench.darto.H:.3f}H) "
          f"{'LULUS' if bench.contact_dist <= 0.02*bench.darto.H + 0.01 else 'PERIKSA'}")
    sys.exit(0 if r1['ok'] and r2['ok'] else 3)
else:
    build_studio()
    key = args[1]
    if key in CHARS:
        c = Character(key); c.pose(standing_pose(c)); c.root.rotation_euler = (0, 0, 3.14159)
    elif key == 'anjing':
        Dog()
    else:
        Peluru(0.52)
    aim_camera(cam, (0, -3.0, 1.0), (0, 0, 0.85), 34)
    bpy.context.view_layer.update()
    r = scene_lint(cam, f'g0_{key}', depth_check=False)
    sys.exit(0 if r['ok'] else 3)
