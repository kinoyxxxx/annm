#!/usr/bin/env python3
"""
character.py — Sistem karakter 2D parametrik Rabies V7 (Gerbang 1).

GEOMETRI TERKUNCI CETAK BIRU TEKNIS (Zero-Guesswork Spec, 6 Des 2026),
kanvas 1024x1024, skala 512 px = 1 unit Blender, tinggi dewasa 1.65 m:
  kepala oval 260x270 px pusat (512,230), fill #F8F7F4 stroke #14171C 6px
  rambut y95-195 fill #1B1E24 stroke 5px, 3 helai poni melengkung rapi
  mata oval 18x28 px di x468 & x556, y225, kilau putih 5x5 kanan-atas
  alis panjang 38 px tebal 5 px; sudut -25° marah/panik, +18° sedih/lemas
  skala pupil 1.0 normal, 0.65 syok/takut, 1.25 fokus
  mulut pusat (512,282): netral lengkung 44 px, panik oval 26x34 fill
  #5A1822, senyum kurva U 48 px
  torso jaket #1E3246 lebar atas 140 bawah 165, tinggi 235 (y365-600),
  radius sudut 36, kerah #334E68, kaus dalam #CBD2D9, stroke 5px
  bahu (435,395) & (589,395); lengan SATU kurva Bezier kontinu stroke
  #14171C 12px lineCap round; tangan lingkaran d24 fill #F8F7F4 stroke 4px
  (layer depan Z+0.008 m saat menggenggam — diatur di Blender tahap 2)
  pinggul (475,595) & (549,595); kaki stroke 13px satu garis kontinu;
  sepatu kapsul 54x24 fill #1A1D24, sol #E2E8F0 6px, dasar sol y920 (Z=0)
  DILARANG: hidung, telinga, pipi abu-abu, shading sabit, rambut gergaji,
  tangan kait C / jari.
Tampak: front / three_quarter / side / back (belakang: rambut halus +
rim-light hangat di tepi kepala, untuk S11 cermin & S15 lari).
Tenaga medis: geometri sama, scrub teal #1D5B63 + masker + sarung tangan
biru muda (mandat; cetak biru tidak memberi angka khusus medis).
Supersampling 2x internal lalu downscale LANCZOS ke 1024.

API
---
draw_character(role="subject"|"medic",
               view="front"|"three_quarter"|"side"|"back",
               expression="neutral"|"fear"|"anxious"|"alert"|"sad"|
                          "determined"|"smile",
               pose=None | dict, size=1024) -> PIL.Image RGBA transparan
save_sprite(path, **kwargs) -> path

Pose dict (derajat; 0 = lurus ke bawah, positif berputar ke +x layar /
ke depan pada tampak samping):
  arm_l, arm_r : (sudut_bahu, tekuk_siku)
  leg_l, leg_r : (sudut_pinggul, tekuk_lutut) tekuk lutut + = betis ke belakang
  torso_lean, head_tilt : kemiringan (deg, + condong +x)
  head_turn    : geser fitur wajah -1..1
  gaze         : (dx, dy) -1..1
  pupil        : skala pupil (None = dari ekspresi; spec 0.65/1.0/1.25)
  brow_deg     : sudut alis (None = ekspresi; -25 panik, +18 sedih)
  mouth        : "neutral"|"oval"|"smile"|"frown"|"tense"|None
  crouch, bob  : turun pinggul / geser badan, satuan px@1024

Preset POSES: stand, walk_a, walk_b, run_a, run_b, recoil_fear,
reach_forward, wash_hands, hold_glass, inject, sit_chair.
Mapping Blender: plane 2.0 m (1024px/512), pusat plane z=0.797 m agar
sol sepatu y920 tepat di Z=0; Principled Roughness 0.85, Specular IOR
Level 0.1, Cast Shadows ON, Shadow Mode Alpha Clip.
"""
import math
from PIL import Image, ImageDraw

SS = 2

SKIN = (248, 247, 244, 255)      # #F8F7F4
INK = (20, 23, 28, 255)          # #14171C
HAIR = (27, 30, 36, 255)         # #1B1E24
NAVY = (30, 50, 70, 255)         # #1E3246
COLLAR = (51, 78, 104, 255)      # #334E68
INNER = (203, 210, 217, 255)     # #CBD2D9
MOUTH_IN = (90, 24, 34, 255)     # #5A1822
SHOE = (26, 29, 36, 255)         # #1A1D24
SOLE = (226, 232, 240, 255)      # #E2E8F0
TEAL = (29, 91, 99, 255)         # #1D5B63
TEAL_D = (21, 70, 77, 255)
MASK = (214, 232, 238, 255)
GLOVE = (140, 196, 232, 255)
RIM = (255, 190, 120, 255)       # rim-light hangat sprite belakang

# ekspresi: skala pupil + sudut alis + mulut (angka cetak biru)
EXPRESSIONS = {
    "neutral":    dict(pupil=1.0,  brow_deg=0,   mouth="neutral"),
    "fear":       dict(pupil=0.65, brow_deg=-25, mouth="oval"),
    "anxious":    dict(pupil=0.85, brow_deg=12,  mouth="tense"),
    "alert":      dict(pupil=1.25, brow_deg=-10, mouth="neutral"),
    "determined": dict(pupil=1.25, brow_deg=-18, mouth="neutral"),
    "sad":        dict(pupil=1.0,  brow_deg=18,  mouth="frown"),
    "smile":      dict(pupil=1.0,  brow_deg=6,   mouth="smile"),
}

POSES = {
    "stand":         dict(arm_l=(-11, -5), arm_r=(11, 5), leg_l=(-6, 2), leg_r=(6, 2)),
    "walk_a":        dict(arm_l=(-22, -9), arm_r=(18, 12), leg_l=(-19, 4), leg_r=(15, 10), torso_lean=3),
    "walk_b":        dict(arm_l=(16, 11), arm_r=(-20, -7), leg_l=(14, 11), leg_r=(-18, 3), torso_lean=3),
    "run_a":         dict(arm_l=(-36, -52), arm_r=(28, 62), leg_l=(-32, 8), leg_r=(26, 52), torso_lean=10, crouch=14),
    "run_b":         dict(arm_l=(32, 57), arm_r=(-34, -47), leg_l=(28, 57), leg_r=(-30, 6), torso_lean=10, crouch=14),
    "recoil_fear":   dict(arm_l=(-40, -36), arm_r=(42, 38), leg_l=(-9, 6), leg_r=(11, 8),
                          torso_lean=-6, head_tilt=-4, crouch=12),
    "reach_forward": dict(arm_l=(-14, -7), arm_r=(70, 10), leg_l=(-7, 3), leg_r=(8, 3), torso_lean=5),
    "wash_hands":    dict(arm_l=(50, 27), arm_r=(56, 32), leg_l=(-7, 3), leg_r=(7, 3), torso_lean=8, head_tilt=8),
    "hold_glass":    dict(arm_l=(-12, -7), arm_r=(36, 50), leg_l=(-7, 3), leg_r=(7, 3)),
    "inject":        dict(arm_l=(44, 28), arm_r=(62, 17), leg_l=(-7, 3), leg_r=(7, 3), torso_lean=6, head_tilt=6),
    "sit_chair":     dict(arm_l=(-16, -32), arm_r=(18, 34), leg_l=(-4, 86), leg_r=(5, 86), crouch=150),
}

_DEFAULT = dict(arm_l=(-11, -5), arm_r=(11, 5), leg_l=(-6, 2), leg_r=(6, 2),
                torso_lean=0.0, head_tilt=0.0, head_turn=0.0, gaze=(0.0, 0.0),
                pupil=None, brow_deg=None, mouth=None, crouch=0.0, bob=0.0)

# --- geometri terkunci (px @1024) ---
HEAD_C = (512, 230); HEAD_RX, HEAD_RY = 130, 135
EYE_X = (468, 556); EYE_Y = 225; EYE_W, EYE_H = 18, 28
MOUTH_C = (512, 282)
TORSO_Y0, TORSO_Y1 = 365, 600
TORSO_W0, TORSO_W1, TORSO_R = 140, 165, 36
SHOULDER = {"arm_l": (435, 395), "arm_r": (589, 395)}
HIP = {"leg_l": (475, 595), "leg_r": (549, 595)}
ARM_LEN = (150, 145); LEG_LEN = (153, 150)  # pinggul y595 -> pergelangan y~900, sol y920
SOLE_Y = 920


def _rot(p, c, deg):
    a = math.radians(deg)
    x, y = p[0] - c[0], p[1] - c[1]
    return (c[0] + x * math.cos(a) - y * math.sin(a),
            c[1] + x * math.sin(a) + y * math.cos(a))


def _dir(deg):
    a = math.radians(deg)
    return (math.sin(a), math.cos(a))


def _bez(p0, p1, p2, n=30):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1])
            for t in (i / n for i in range(n + 1))]


def _limb(d, root, ang, bend, lens, width, bend_sign=1):
    d1 = _dir(ang)
    joint = (root[0] + d1[0] * lens[0], root[1] + d1[1] * lens[0])
    d2 = _dir(ang + bend_sign * bend)
    end = (joint[0] + d2[0] * lens[1], joint[1] + d2[1] * lens[1])
    ctrl = (joint[0] + (d1[0] + d2[0]) * width * 0.4,
            joint[1] + (d1[1] + d2[1]) * width * 0.4)
    d.line(_bez(root, ctrl, end), fill=INK, width=int(round(width)), joint="curve")
    for p in (root, end):
        r = width / 2
        d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=INK)
    return end


def _rounded_poly(d, pts, radius, fill, outline, width):
    path, n = [], len(pts)
    for i in range(n):
        p, prev, nxt = pts[i], pts[i - 1], pts[(i + 1) % n]
        ends = []
        for q in (prev, nxt):
            vx, vy = q[0] - p[0], q[1] - p[1]
            L = math.hypot(vx, vy) or 1
            r = min(radius, L * 0.45)
            ends.append((p[0] + vx / L * r, p[1] + vy / L * r))
        path.append(ends[0])
        a, b = ends
        for k in range(1, 7):
            t = k / 6
            path.append(((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * p[0] + t ** 2 * b[0],
                         (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * p[1] + t ** 2 * b[1]))
    d.polygon(path, fill=fill)
    if outline:
        d.line(path + [path[0]], fill=outline, width=int(round(width)), joint="curve")
    return path


def _draw_head(role, view, expr, p):
    """Kepala di layer 420x420 (px spec, sebelum SS) agar bisa dimiringkan.
    Pusat kepala di (210,210) layer."""
    S = 420 * SS
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx = cy = 210 * SS
    rx, ry = HEAD_RX * SS, HEAD_RY * SS
    turn = p["head_turn"]
    if view == "side":
        fx, sx = 62 * SS + turn * 10 * SS, 0.5
    elif view == "three_quarter":
        fx, sx = 30 * SS + turn * 16 * SS, 0.8
    else:
        fx, sx = turn * 22 * SS, 1.0

    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=SKIN,
              outline=INK, width=6 * SS)

    if view == "back":
        # rambut menutup seluruh belakang kepala + rim-light hangat tepi kanan
        d.ellipse([cx - rx + 3 * SS, cy - ry + 3 * SS, cx + rx - 3 * SS,
                   cy + ry - 3 * SS], fill=HAIR)
        d.arc([cx - rx + 5 * SS, cy - ry + 5 * SS, cx + rx - 5 * SS,
               cy + ry - 5 * SS], start=-72, end=58, fill=RIM, width=5 * SS)
        # beberapa helai halus melengkung (bukan coretan acak)
        for off, a0, a1 in ((-0.45, 195, 300), (0.0, 205, 320), (0.45, 215, 335)):
            box = [cx - rx * (0.82 - abs(off) * 0.2) + off * rx * 0.5,
                   cy - ry * 0.86, cx + rx * (0.82 - abs(off) * 0.2) + off * rx * 0.5,
                   cy + ry * 0.55]
            d.arc(box, start=a0, end=a1, fill=(52, 57, 68, 255), width=3 * SS)
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], outline=INK, width=6 * SS)
        return img

    # rambut y95-195: tutup atas kepala, 3 helai poni melengkung
    hair = []
    steps = 44
    for i in range(steps + 1):  # busur atas kepala kiri->kanan lewat puncak
        ang = math.radians(180 + 180 * i / steps)
        hair.append((cx + (rx - 2 * SS) * math.cos(ang),
                     cy + (ry - 2 * SS) * math.sin(ang)))
    fringe = []
    for i in range(steps + 1):  # poni kanan->kiri, 3 gelombang landai
        t = i / steps
        x = cx + rx * 0.97 - t * 2 * rx * 0.97
        edge = abs(t - 0.5) * 2
        # dasar poni y~172 tengah, turun ke y195 di sisi (spec y95-195)
        y = cy + (-58 + edge ** 2 * 23 + math.sin(t * math.pi * 3) * 9) * SS
        if view == "side":
            y -= (1 - t) * 10 * SS
        fringe.append((x, y))
    d.polygon(hair + fringe, fill=HAIR)
    d.line(fringe, fill=INK, width=5 * SS, joint="curve")

    # mata 18x28 di x468/556 y225 (relatif pusat kepala: -44/+44, -5)
    pupil = p["pupil"] if p["pupil"] is not None else expr["pupil"]
    brow_deg = p["brow_deg"] if p["brow_deg"] is not None else expr["brow_deg"]
    gx, gy = p["gaze"]
    eye_y = cy + (EYE_Y - HEAD_C[1]) * SS + gy * 6 * SS
    ew, eh = EYE_W * pupil * SS, EYE_H * pupil * SS
    if view == "side":
        eyes = [(cx + fx + gx * 8 * SS, 1.0, -1)]
    else:
        eyes = [(cx + fx - 44 * sx * SS + gx * 7 * SS, 0.88 if view == "three_quarter" else 1.0, -1),
                (cx + fx + 44 * sx * SS + gx * 7 * SS, 1.0, 1)]
    for ex, esc, side in eyes:
        d.ellipse([ex - ew * esc / 2, eye_y - eh / 2, ex + ew * esc / 2,
                   eye_y + eh / 2], fill=INK)
        hr = 2.5 * SS  # kilau 5x5 kanan-atas
        d.ellipse([ex + ew * 0.18 - hr, eye_y - eh * 0.30 - hr,
                   ex + ew * 0.18 + hr, eye_y - eh * 0.30 + hr],
                  fill=(255, 255, 255, 255))
        # alis 38px tebal 5px, sudut brow_deg (inner turun bila negatif)
        by = eye_y - 30 * SS
        half = 19 * SS * esc
        inner_dy = -math.sin(math.radians(brow_deg)) * half
        inner = (ex - side * half, by + inner_dy) if view != "side" else (ex - half, by + inner_dy)
        outer = (ex + side * half, by - inner_dy) if view != "side" else (ex + half, by - inner_dy)
        mid = ((inner[0] + outer[0]) / 2, by - 4 * SS)
        d.line(_bez(outer, mid, inner, 16), fill=INK, width=5 * SS, joint="curve")
        for pt in (inner, outer):
            d.ellipse([pt[0] - 2.5 * SS, pt[1] - 2.5 * SS,
                       pt[0] + 2.5 * SS, pt[1] + 2.5 * SS], fill=INK)

    mx = cx + fx + gx * 4 * SS
    my = cy + (MOUTH_C[1] - HEAD_C[1]) * SS
    if role == "medic":
        mw, mh = 62 * (0.55 + 0.45 * sx) * SS, 40 * SS
        my2 = cy + 38 * SS
        for sgn in (-1, 1):
            if view == "side" and sgn > 0:
                continue
            d.line([(mx + sgn * mw, my2 - mh * 0.35),
                    (cx + sgn * rx * 0.94, cy + 2 * SS)],
                   fill=(150, 175, 185, 255), width=3 * SS)
        _rounded_poly(d, [(mx - mw, my2 - mh), (mx + mw, my2 - mh),
                          (mx + mw * 0.88, my2 + mh), (mx - mw * 0.88, my2 + mh)],
                      14 * SS, MASK, (120, 150, 160, 255), 3 * SS)
        for k in (-0.35, 0.05, 0.45):
            yy = my2 + k * mh
            d.line([(mx - mw * 0.8, yy), (mx + mw * 0.8, yy)],
                   fill=(175, 200, 210, 255), width=2 * SS)
        return img

    mouth = p["mouth"] or expr["mouth"]
    msx = 0.6 + 0.4 * sx
    if mouth == "oval":  # panik 26x34 fill #5A1822
        d.ellipse([mx - 13 * msx * SS, my - 17 * SS, mx + 13 * msx * SS,
                   my + 17 * SS], fill=MOUTH_IN, outline=INK, width=5 * SS)
    elif mouth == "smile":  # kurva U 48px
        pts = [(mx - 24 * msx * SS + 48 * msx * SS * i / 18,
                my + math.sin(i / 18 * math.pi) * 13 * SS) for i in range(19)]
        d.line(pts, fill=INK, width=5 * SS, joint="curve")
    elif mouth == "frown":
        pts = [(mx - 20 * msx * SS + 40 * msx * SS * i / 18,
                my + 8 * SS - math.sin(i / 18 * math.pi) * 11 * SS) for i in range(19)]
        d.line(pts, fill=INK, width=5 * SS, joint="curve")
    elif mouth == "tense":
        pts = [(mx - 20 * msx * SS + 40 * msx * SS * i / 22,
                my + math.sin(i / 22 * math.pi * 3) * 3 * SS) for i in range(23)]
        d.line(pts, fill=INK, width=5 * SS, joint="curve")
    else:  # netral lengkung 44px
        pts = [(mx - 22 * msx * SS + 44 * msx * SS * i / 18,
                my + math.sin(i / 18 * math.pi) * 5 * SS) for i in range(19)]
        d.line(pts, fill=INK, width=5 * SS, joint="curve")
    return img


def draw_character(role="subject", view="front", expression="neutral",
                   pose=None, size=1024):
    """Gambar satu sprite transparan persis geometri cetak biru."""
    p = dict(_DEFAULT)
    if pose:
        p.update(pose)
    expr = EXPRESSIONS[expression]
    S = 1024 * SS
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    bob = p["bob"] * SS
    crouch = p["crouch"] * SS
    lean = p["torso_lean"]
    hip_c = (512 * SS, (595) * SS + crouch + bob)

    # faktor tampak: kompresi horizontal torso/bahu/pinggul
    if view == "side":
        tx = 0.42
    elif view == "three_quarter":
        tx = 0.8
    else:
        tx = 1.0

    def X(x):  # kompres x mengelilingi pusat 512
        return (512 + (x - 512) * tx) * SS

    def U(pt):  # rotasi badan atas mengelilingi pinggul
        return _rot(pt, hip_c, lean)

    # ---- kaki stroke 13px dari pinggul (475,595)/(549,595) ----
    ankles = {}
    for name in ("leg_l", "leg_r"):
        root = (X(HIP[name][0]), HIP[name][1] * SS + crouch + bob)
        ang, bend = p[name]
        ankles[name] = _limb(d, root, ang, bend,
                             (LEG_LEN[0] * SS, LEG_LEN[1] * SS), 13 * SS,
                             bend_sign=-1)
    # sepatu kapsul 54x24, sol 6px, dasar y920 saat berdiri
    for name, (ax, ay) in ankles.items():
        sgn = -1 if name == "leg_l" else 1
        ox = (10 if view == "side" else sgn * 6) * SS
        sw, sh = 54 * SS, 24 * SS
        top = ay - 4 * SS
        _rounded_poly(d, [(ax + ox - sw / 2, top), (ax + ox + sw / 2, top),
                          (ax + ox + sw / 2, top + sh), (ax + ox - sw / 2, top + sh)],
                      11 * SS, SHOE, INK, 4 * SS)
        d.line([(ax + ox - sw / 2 + 6 * SS, top + sh - 6 * SS),
                (ax + ox + sw / 2 - 6 * SS, top + sh - 6 * SS)],
               fill=SOLE, width=6 * SS)

    # ---- torso y365-600 lebar 140->165 radius 36 ----
    tw0, tw1 = TORSO_W0 / 2, TORSO_W1 / 2
    torso_pts = [U((X(512 - tw0), TORSO_Y0 * SS + crouch + bob)),
                 U((X(512 + tw0), TORSO_Y0 * SS + crouch + bob)),
                 U((X(512 + tw1), TORSO_Y1 * SS + crouch + bob)),
                 U((X(512 - tw1), TORSO_Y1 * SS + crouch + bob))]
    base = NAVY if role == "subject" else TEAL
    _rounded_poly(d, torso_pts, TORSO_R * SS, base, INK, 5 * SS)

    def T(x, y):  # titik detail torso (ikut kompresi+crouch+lean)
        return U((X(x), y * SS + crouch + bob))

    if view == "back":
        # tudung hoodie di punggung (subjek) / punggung scrub polos
        if role == "subject":
            _rounded_poly(d, [T(462, 372), T(562, 372), T(548, 448), T(476, 448)],
                          30 * SS, COLLAR, INK, 4 * SS)
    elif role == "subject":
        # kaus dalam + kerah + ritsleting + kantong
        d.polygon([T(478, 368), T(546, 368), T(512, 428)], fill=INNER)
        d.line([T(466, 366), T(512, 434), T(558, 366)], fill=COLLAR,
               width=13 * SS, joint="curve")
        d.line([T(512, 434), T(512, 548)], fill=COLLAR, width=4 * SS)
        if view != "side":
            _rounded_poly(d, [T(466, 512), T(558, 512), T(546, 584), T(478, 584)],
                          16 * SS, (24, 41, 58, 255), INK, 3 * SS)
    else:
        d.polygon([T(482, 368), T(542, 368), T(512, 430)], fill=SKIN)
        d.line([T(482, 368), T(512, 430), T(542, 368)], fill=TEAL_D,
               width=6 * SS, joint="curve")
        if view != "side":
            _rounded_poly(d, [T(532, 452), T(572, 452), T(572, 500), T(532, 500)],
                          8 * SS, TEAL_D, INK, 3 * SS)

    # ---- lengan stroke 12px dari bahu (435,395)/(589,395) + tangan d24 ----
    hand_col = GLOVE if role == "medic" else SKIN
    for name in ("arm_l", "arm_r"):
        root = U((X(SHOULDER[name][0]), SHOULDER[name][1] * SS + crouch + bob))
        ang, bend = p[name]
        wrist = _limb(d, root, ang + lean, bend,
                      (ARM_LEN[0] * SS, ARM_LEN[1] * SS), 12 * SS, bend_sign=1)
        r = 12 * SS
        d.ellipse([wrist[0] - r, wrist[1] - r, wrist[0] + r, wrist[1] + r],
                  fill=hand_col, outline=INK, width=4 * SS)

    # ---- kepala pusat (512,230) ----
    head = _draw_head(role, view, expr, p)
    tilt = lean + p["head_tilt"]
    if abs(tilt) > 0.01:
        head = head.rotate(-tilt, resample=Image.BICUBIC,
                           center=(head.width / 2, head.height / 2))
    hc = U((512 * SS, HEAD_C[1] * SS + crouch + bob))
    img.alpha_composite(head, (int(hc[0] - head.width / 2),
                               int(hc[1] - head.height / 2)))
    out = img.resize((1024, 1024), Image.LANCZOS)
    if size != 1024:
        out = out.resize((size, size), Image.LANCZOS)
    return out


def save_sprite(path, **kwargs):
    draw_character(**kwargs).save(path)
    return path


if __name__ == "__main__":
    import os
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
    os.makedirs(out, exist_ok=True)
    tiles = [
        draw_character(view="front", pose=POSES["stand"]),
        draw_character(view="three_quarter", expression="anxious", pose=POSES["stand"]),
        draw_character(view="side", expression="alert", pose=POSES["walk_a"]),
        draw_character(view="back", pose=POSES["stand"]),
        draw_character(expression="fear", pose=POSES["recoil_fear"]),
        draw_character(role="medic", expression="alert", pose=POSES["inject"]),
    ]
    sheet = Image.new("RGBA", (1024 * 3, 1024 * 2), (38, 40, 48, 255))
    for i, t in enumerate(tiles):
        sheet.alpha_composite(t, ((i % 3) * 1024, (i // 3) * 1024))
    sheet.convert("RGB").save(os.path.join(out, "character_check.png"))
    # verifikasi angka spec: bbox sprite berdiri (atas kepala y95, sol y920)
    im = draw_character(pose=POSES["stand"])
    bbox = im.getchannel("A").getbbox()
    print("character_check.png OK; bbox berdiri:", bbox,
          "(spec: atas y95, sol y920)")
