#!/usr/bin/env python3
"""timeline.py — Koreografi karakter per shot Rabies V7 (cetak biru bagian 3).
Dipakai gen_sprites.py (pose per frame -> PNG sequence) dan scene_v7.py
(posisi/rotasi plane per frame). Frame global F0000-F3239 @30fps.

Track karakter = daftar keyframe dict:
  f: frame, pose: nama preset POSES atau dict pose character.py,
  expr, view, loc:(x,y,z) posisi plane (pusat plane; z=0.797 berdiri di lantai),
  rot:(rx,ry,rz) radian, scale, shake: amplitudo getar px (sprite bob),
  visible: bool
Interpolasi: pose numerik + loc/rot/scale linear antar key; expr/view/visible
step (key terakhir). Pose preset di-merge dengan dict override di key yang sama
lewat field 'pose_over'.
"""
import math

SHOTS = {  # shot: (frame_awal, frame_akhir inklusif, set)
    1: (0, 164, 1), 2: (165, 299, 1), 3: (300, 449, 4), 4: (450, 599, 1),
    5: (600, 734, 3), 6: (735, 839, 1), 7: (840, 989, 4), 8: (990, 1289, 4),
    9: (1290, 1499, 1), 10: (1500, 1619, 4), 11: (1620, 1829, 2),
    12: (1830, 2009, 1), 13: (2010, 2279, 1), 14: (2280, 2459, 4),
    15: (2460, 2609, 3), 16: (2610, 2849, 3), 17: (2850, 3059, 1),
    18: (3060, 3239, 3),
}
STILL_FRAMES = {1: 80, 2: 240, 3: 390, 4: 540, 5: 675, 6: 790, 7: 915,
                8: 1140, 9: 1395, 10: 1550, 11: 1725, 12: 1930, 13: 2120,
                14: 2370, 15: 2535, 16: 2780, 17: 2990, 18: 3165}

Z_STAND = 0.797   # pusat plane, sol sepatu di Z=0 (512px=1m)
Z_SIT = 0.797      # duduk kursi: crouch sprite 150px, sol tetap dekat lantai


def K(f, **kw):
    d = dict(f=f)
    d.update(kw)
    return d


# ---------------------------------------------------------- track subjek
SUBJECT = {
    # S01: duduk di balik meja, wajah takut terpantul/terlihat di balik gelas
    1: [K(0, pose="sit_chair", expr="fear", view="front",
          loc=(-0.22, 1.02, Z_SIT), scale=0.82, pose_over=dict(head_tilt=10, gaze=(0, 0.7))),
        K(164, pose="sit_chair", expr="fear", view="front",
          loc=(-0.22, 1.02, Z_SIT), scale=0.82, pose_over=dict(head_tilt=13, gaze=(0, 0.8)),
          shake=1.2)],
    # S02: duduk (0.35,0.25) menoleh ke gelas di kiri, tangan cengkeram lutut
    2: [K(165, pose="sit_chair", expr="fear", view="front",
          loc=(0.48, 0.30, Z_SIT),
          pose_over=dict(arm_l=(-24, 38), arm_r=(24, -38), head_turn=-0.2,
                         gaze=(-0.4, 0.3))),
        K(220, pose="sit_chair", expr="fear", view="three_quarter",
          loc=(0.48, 0.30, Z_SIT), shake=2.0,
          pose_over=dict(arm_l=(-26, 42), arm_r=(26, -42), head_turn=-0.85,
                         head_tilt=6, gaze=(-1, 0.45), torso_lean=-7)),
        K(299, pose="sit_chair", expr="fear", view="three_quarter",
          loc=(0.48, 0.30, Z_SIT), shake=2.4,
          pose_over=dict(arm_l=(-26, 42), arm_r=(26, -42), head_turn=-0.9,
                         head_tilt=8, gaze=(-1, 0.5), torso_lean=-8))],
    # S05: jalan kiri->kanan, digigit F0668-0682, pegang pergelangan
    5: [K(600, pose="walk_a", expr="neutral", view="side",
          loc=(-0.80, 0.0, Z_STAND)),
        K(618, pose="walk_b", expr="neutral", view="side",
          loc=(-0.55, 0.0, Z_STAND)),
        K(636, pose="walk_a", expr="neutral", view="side",
          loc=(-0.28, 0.0, Z_STAND)),
        K(650, pose="walk_b", expr="anxious", view="side",
          loc=(-0.05, 0.0, Z_STAND), pose_over=dict(head_turn=0.6, gaze=(1, 0))),
        K(668, pose="recoil_fear", expr="fear", view="three_quarter",
          loc=(0.10, 0.0, Z_STAND), shake=3.0),
        K(682, pose="recoil_fear", expr="fear", view="three_quarter",
          loc=(0.08, 0.0, Z_STAND), shake=3.0),
        K(710, pose="stand", expr="fear", view="three_quarter",
          loc=(0.10, 0.0, Z_STAND),
          pose_over=dict(arm_l=(-38, -55), arm_r=(30, 62), head_tilt=12,
                         gaze=(0.4, 0.8))),
        K(734, pose="stand", expr="anxious", view="three_quarter",
          loc=(0.10, 0.0, Z_STAND),
          pose_over=dict(arm_l=(-38, -55), arm_r=(30, 62), head_tilt=12,
                         gaze=(0.4, 0.8)))],
    # S06: close-up pergelangan kiri terangkat (kamera makro ke tangan)
    6: [K(735, pose="stand", expr="anxious", view="front",
          loc=(0.75, 0.35, Z_STAND),
          pose_over=dict(arm_l=(-100, -20), arm_r=(14, 8), head_turn=-0.5,
                         gaze=(-0.8, 0.5), head_tilt=8)),
        K(839, pose="stand", expr="neutral", view="front",
          loc=(0.75, 0.35, Z_STAND),
          pose_over=dict(arm_l=(-100, -20), arm_r=(14, 8), head_turn=-0.5,
                         gaze=(-0.8, 0.5), head_tilt=8))],
    # S09: duduk kerja tenang di meja
    9: [K(1290, pose="sit_chair", expr="neutral", view="three_quarter",
          loc=(0.24, 0.35, Z_SIT),
          pose_over=dict(arm_l=(38, 30), arm_r=(44, 34), head_tilt=9,
                         gaze=(0.2, 0.6), torso_lean=5)),
        K(1400, pose="sit_chair", expr="smile", view="three_quarter",
          loc=(0.24, 0.35, Z_SIT),
          pose_over=dict(arm_l=(38, 30), arm_r=(44, 34), head_tilt=9,
                         gaze=(0.2, 0.6), torso_lean=5)),
        K(1499, pose="sit_chair", expr="neutral", view="three_quarter",
          loc=(0.24, 0.35, Z_SIT),
          pose_over=dict(arm_l=(38, 30), arm_r=(44, 34), head_tilt=7,
                         gaze=(0.2, 0.5), torso_lean=5))],
    # S11: tampak belakang di depan cermin, tangan kanan ke dahi
    11: [K(1620, pose="stand", expr="anxious", view="back",
           loc=(-0.20, 0.18, Z_STAND),
           pose_over=dict(arm_r=(148, -58), arm_l=(-30, -62),
                          head_tilt=7, torso_lean=4)),
         K(1829, pose="stand", expr="anxious", view="back",
           loc=(-0.20, 0.18, Z_STAND), shake=1.0,
           pose_over=dict(arm_r=(150, -60), arm_l=(-32, -64),
                          head_tilt=9, torso_lean=5))],
    # S12: berbaring utuh di sofa (plane direbahkan, kepala di kiri)
    12: [K(1830, pose="stand", expr="sad", view="front",
           loc=(0.05, 0.58, 0.74), rot=(math.radians(-54), math.radians(-48), math.radians(48)), scale=0.92,
           pose_over=dict(arm_l=(-8, -14), arm_r=(10, 16), gaze=(0, -0.4))),
         K(2009, pose="stand", expr="sad", view="front",
           loc=(0.05, 0.58, 0.74), rot=(math.radians(-54), math.radians(-48), math.radians(48)), scale=0.92,
           pose_over=dict(arm_l=(-8, -14), arm_r=(10, 16), gaze=(0, -0.4)))],
    # S13: angkat gelas ke mulut, kejang F2086, lepas, merosot lemas
    13: [K(2010, pose="hold_glass", expr="anxious", view="three_quarter",
           loc=(0.45, 0.28, Z_STAND),
           pose_over=dict(arm_r=(52, 38), head_tilt=4, gaze=(-0.5, 0.4))),
         K(2050, pose="hold_glass", expr="fear", view="three_quarter",
           loc=(0.45, 0.28, Z_STAND),
           pose_over=dict(arm_r=(78, 62), head_tilt=-3, gaze=(-0.4, 0.2))),
         K(2085, pose="hold_glass", expr="fear", view="three_quarter",
           loc=(0.45, 0.28, Z_STAND), shake=1.5,
           pose_over=dict(arm_r=(96, 78), head_tilt=-6, gaze=(-0.3, 0.1))),
         K(2086, pose="recoil_fear", expr="fear", view="three_quarter",
           loc=(0.45, 0.28, Z_STAND), shake=6.0,
           pose_over=dict(arm_r=(88, 40), torso_lean=-9, head_tilt=-10)),
         K(2119, pose="recoil_fear", expr="fear", view="three_quarter",
           loc=(0.46, 0.30, Z_STAND), shake=5.0,
           pose_over=dict(arm_r=(70, 30), torso_lean=-11, head_tilt=-8,
                          gaze=(0, 0.9))),
         K(2180, pose="stand", expr="sad", view="three_quarter",
           loc=(0.47, 0.32, Z_STAND - 0.06),
           pose_over=dict(crouch=55, torso_lean=-13, head_tilt=16,
                          arm_l=(-16, -6), arm_r=(18, 8), gaze=(0, 0.9))),
         K(2279, pose="stand", expr="sad", view="three_quarter",
           loc=(0.47, 0.34, Z_STAND - 0.16),
           pose_over=dict(crouch=120, torso_lean=-16, head_tilt=20,
                          arm_l=(-18, -4), arm_r=(20, 6), gaze=(0, 1)))],
    # S15: lari sigap ke keran (tampak samping)
    15: [K(2460, pose="run_a", expr="determined", view="side",
           loc=(-0.90, 0.0, Z_STAND)),
         K(2475, pose="run_b", expr="determined", view="side",
           loc=(-0.62, 0.0, Z_STAND)),
         K(2490, pose="run_a", expr="determined", view="side",
           loc=(-0.34, 0.0, Z_STAND)),
         K(2505, pose="run_b", expr="determined", view="side",
           loc=(-0.06, 0.0, Z_STAND)),
         K(2520, pose="run_a", expr="determined", view="side",
           loc=(0.22, 0.0, Z_STAND)),
         K(2535, pose="run_b", expr="determined", view="side",
           loc=(0.48, 0.0, Z_STAND)),
         K(2550, pose="run_a", expr="determined", view="side",
           loc=(0.72, 0.0, Z_STAND)),
         K(2570, pose="walk_b", expr="determined", view="three_quarter",
           loc=(0.92, 0.05, Z_STAND)),
         K(2609, pose="wash_hands", expr="determined", view="three_quarter",
           loc=(1.02, 0.10, Z_STAND))],
    # S16a: cuci luka di bak luar (-0.65,0.30) — subjek di samping bak
    16: [K(2610, pose="wash_hands", expr="determined", view="three_quarter",
           loc=(-0.18, 0.02, Z_STAND),
           pose_over=dict(head_tilt=12, gaze=(-0.7, 0.8), torso_lean=-6)),
         K(2725, pose="wash_hands", expr="determined", view="three_quarter",
           loc=(-0.18, 0.02, Z_STAND),
           pose_over=dict(head_tilt=12, gaze=(-0.7, 0.8), torso_lean=-6)),
         K(2726, pose="wash_hands", expr="determined", view="three_quarter",
           loc=(-0.18, 0.02, Z_STAND), visible=False),
         K(2849, pose="wash_hands", expr="determined", view="three_quarter",
           loc=(-0.18, 0.02, Z_STAND), visible=False)],
    # S17a: disuntik lengan atas
    17: [K(2850, pose="stand", expr="anxious", view="three_quarter",
           loc=(0.34, 0.10, Z_STAND),
           pose_over=dict(arm_l=(-46, -20), arm_r=(12, 8), head_turn=-0.6,
                          gaze=(-0.8, 0.2))),
         K(2940, pose="stand", expr="anxious", view="three_quarter",
           loc=(0.34, 0.10, Z_STAND),
           pose_over=dict(arm_l=(-46, -20), arm_r=(12, 8), head_turn=-0.6,
                          gaze=(-0.8, 0.2))),
         K(2941, pose="stand", expr="anxious", view="three_quarter",
           loc=(0.34, 0.10, Z_STAND), visible=False),
         K(3059, pose="stand", expr="anxious", view="three_quarter",
           loc=(0.34, 0.10, Z_STAND), visible=False)],
    # S18: melangkah keluar pintu Y+1.10 -> -0.80 menuju kamera
    18: [K(3060, pose="stand", expr="neutral", view="front",
           loc=(0.0, 1.10, Z_STAND)),
         K(3105, pose="walk_a", expr="neutral", view="front",
           loc=(0.0, 0.95, Z_STAND)),
         K(3135, pose="walk_b", expr="smile", view="front",
           loc=(0.02, 0.45, Z_STAND)),
         K(3165, pose="walk_a", expr="smile", view="front",
           loc=(-0.02, 0.0, Z_STAND)),
         K(3195, pose="walk_b", expr="smile", view="front",
           loc=(0.02, -0.45, Z_STAND)),
         K(3225, pose="walk_a", expr="smile", view="front",
           loc=(0.0, -0.80, Z_STAND)),
         K(3239, pose="walk_b", expr="smile", view="front",
           loc=(0.0, -0.80, Z_STAND))],
}

MEDIC = {
    17: [K(2850, pose="inject", expr="alert", view="three_quarter",
           loc=(-0.28, 0.02, Z_STAND),
           pose_over=dict(arm_r=(74, 12), arm_l=(38, 30), head_tilt=8,
                          gaze=(0.8, 0.4))),
         K(2940, pose="inject", expr="alert", view="three_quarter",
           loc=(-0.28, 0.02, Z_STAND),
           pose_over=dict(arm_r=(80, 8), arm_l=(38, 30), head_tilt=8,
                          gaze=(0.8, 0.4))),
         K(2941, pose="inject", expr="alert", view="three_quarter",
           loc=(-0.28, 0.02, Z_STAND), visible=False),
         K(3059, pose="inject", expr="alert", view="three_quarter",
           loc=(-0.28, 0.02, Z_STAND), visible=False)],
}

TRACKS = {"subject": SUBJECT, "medic": MEDIC}


def _lerp(a, b, t):
    return a + (b - a) * t


def _lerp_val(a, b, t):
    if isinstance(a, (tuple, list)):
        return tuple(_lerp(x, y, t) for x, y in zip(a, b))
    return _lerp(a, b, t)


def sample_track(track, frame, poses):
    """-> dict(pose=dict, expr, view, loc, rot, scale, shake, visible)"""
    keys = sorted(track, key=lambda k: k["f"])
    if frame <= keys[0]["f"]:
        k0 = k1 = keys[0]
        t = 0.0
    elif frame >= keys[-1]["f"]:
        k0 = k1 = keys[-1]
        t = 0.0
    else:
        for a, b in zip(keys, keys[1:]):
            if a["f"] <= frame <= b["f"]:
                k0, k1 = a, b
                t = (frame - a["f"]) / max(1, b["f"] - a["f"])
                break

    def pose_of(k):
        p = dict(poses.get(k.get("pose", "stand"), {}))
        p.update(k.get("pose_over", {}))
        return p

    p0, p1 = pose_of(k0), pose_of(k1)
    pose = {}
    for name in set(p0) | set(p1):
        if name in p0 and name in p1:
            pose[name] = _lerp_val(p0[name], p1[name], t)
        elif name in p0:
            pose[name] = p0[name]
        else:
            pose[name] = p1[name]
    shake = _lerp(k0.get("shake", 0.0), k1.get("shake", 0.0), t)
    if shake:
        pose["bob"] = pose.get("bob", 0.0) + math.sin(frame * 2.3) * shake
    return dict(
        pose=pose,
        expr=k0.get("expr", "neutral"),
        view=k0.get("view", "front"),
        loc=_lerp_val(k0.get("loc", (0, 0, Z_STAND)),
                      k1.get("loc", (0, 0, Z_STAND)), t),
        rot=_lerp_val(k0.get("rot", (0, 0, 0)), k1.get("rot", (0, 0, 0)), t),
        scale=_lerp(k0.get("scale", 1.0), k1.get("scale", 1.0), t),
        shake=shake,
        visible=k0.get("visible", True),
    )
