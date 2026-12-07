#!/usr/bin/env python3
"""Karakter pose-utuh canvas (baru, v9): Darto/Rani/Dito.
Kanvas 512x768, H=200 (diameter kepala), tinggi dewasa 700px.
draw(kind, pose, phase, expr) -> PIL RGBA. phase 0..1 siklus gerak.
"""
import math
from PIL import Image, ImageDraw

W, Hh = 512, 768
INK = (21, 21, 27, 255)
SKIN = (247, 244, 238, 255)

KINDS = {
    "darto": dict(torso=(217, 201, 163, 255), legs=(30, 58, 95, 255),
                  shoe=(70, 140, 80, 255), scale=1.0),
    "rani": dict(torso=(47, 163, 154, 255), legs=(27, 42, 74, 255),
                 shoe=(240, 244, 244, 255), scale=0.97),
    "dito": dict(torso=(242, 194, 48, 255), legs=(27, 42, 74, 255),
                 shoe=(215, 38, 61, 255), scale=0.83),
}


def _limb(d, a, b, bend=0.18, w=11, col=INK):
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = max(1.0, math.hypot(dx, dy))
    cx, cy = mx - dy / L * bend * L * 0.35, my + dx / L * bend * L * 0.35
    pts = []
    for i in range(17):
        t = i / 16
        x = (1 - t) ** 2 * a[0] + 2 * (1 - t) * t * cx + t ** 2 * b[0]
        y = (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * cy + t ** 2 * b[1]
        pts.append((x, y))
    d.line(pts, fill=col, width=w, joint="curve")
    for p in (pts[0], pts[-1]):
        d.ellipse([p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2], fill=col)


def _hand(d, p, shape="relax"):
    r = 25
    d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=SKIN, outline=INK, width=5)
    if shape == "open":
        for a in (-0.7, 0, 0.7):
            d.line([p, (p[0] + 38 * math.sin(a), p[1] - 38 * math.cos(a))],
                   fill=INK, width=6)
    elif shape == "grip":
        d.arc([p[0] - 16, p[1] - 16, p[0] + 16, p[1] + 16], 200, 340, fill=INK, width=5)
    elif shape == "point":
        d.line([p, (p[0] + 44, p[1] - 8)], fill=INK, width=7)


def _shoe(d, p, kind, flip=1):
    c = KINDS[kind]["shoe"]
    x0, x1 = (p[0] - 30, p[0] + 26) if flip < 0 else (p[0] - 26, p[0] + 30)
    d.rounded_rectangle([x0, p[1] - 12, x1, p[1] + 12],
                        radius=11, fill=c, outline=INK, width=4)
    d.rectangle([x0, p[1] + 6, x1, p[1] + 13],
                fill=(245, 245, 245, 255))


def _face(d, cx, cy, kind, expr):
    # mata
    for s in (-1, 1):
        ex, ey = cx + s * 34, cy + 8
        if expr in ("fear", "shock"):
            d.ellipse([ex - 13, ey - 13, ex + 13, ey + 13], outline=INK, width=5)
            d.ellipse([ex - 4, ey - 4, ex + 4, ey + 4], fill=INK)
        elif expr in ("sleep", "pasrah", "lega"):
            d.arc([ex - 12, ey - 8, ex + 12, ey + 10], 15, 165, fill=INK, width=5)
        elif expr == "wince":
            d.line([(ex - 11, ey), (ex + 11, ey)], fill=INK, width=6)
        else:
            d.ellipse([ex - 7, ey - 9, ex + 7, ey + 9], fill=INK)
        # alis
        tilt = {"fear": -12, "shock": -14, "gelisah": -8, "lelah": 8,
                "serius": 8, "ceria": -6, "berani": 9, "wince": 12}.get(expr, 0)
        if expr == "gelisah" and s > 0:
            tilt = 6
        d.line([(ex - 15, ey - 26 - tilt * s * 0), (ex + 15, ey - 26 + tilt)],
               fill=INK, width=6)
    # mulut
    my = cy + 52
    if expr in ("fear", "shock"):
        d.ellipse([cx - 13, my - 16, cx + 13, my + 16], fill=(90, 24, 34, 255),
                  outline=INK, width=4)
    elif expr in ("ceria", "lega", "peduli"):
        d.arc([cx - 24, my - 18, cx + 24, my + 18], 15, 165, fill=INK, width=6)
    elif expr == "wince":
        pts = [(cx - 20 + i * 8, my + (6 if i % 2 else -6)) for i in range(6)]
        d.line(pts, fill=INK, width=5)
    elif expr in ("pasrah", "lelah"):
        d.arc([cx - 18, my - 4, cx + 18, my + 26], 200, 340, fill=INK, width=5)
    else:
        d.line([(cx - 17, my), (cx + 17, my)], fill=INK, width=6)
    if kind == "darto":  # kumis
        d.arc([cx - 34, my - 26, cx + 34, my + 8], 25, 155, fill=INK, width=8)
    if kind == "rani":  # kacamata
        for s in (-1, 1):
            ex, ey = cx + s * 34, cy + 8
            d.ellipse([ex - 27, ey - 27, ex + 27, ey + 27], outline=INK, width=5)
        d.line([(cx - 7, cy + 2), (cx + 7, cy + 2)], fill=INK, width=5)


def _headgear(d, cx, cy, kind, sway=0):
    if kind == "darto":  # peci miring
        d.rounded_rectangle([cx - 88, cy - 128, cx + 92, cy - 52], radius=26,
                            fill=(24, 24, 30, 255), outline=INK, width=5)
        d.rectangle([cx - 88, cy - 66, cx + 92, cy - 50], fill=(24, 24, 30, 255))
    elif kind == "rani":  # rambut + kuncir
        d.pieslice([cx - 102, cy - 104, cx + 102, cy + 70], 180, 360,
                   fill=(30, 26, 24, 255))
        tx = cx + 86 + sway * 14
        _limb(d, (cx + 70, cy - 78), (tx, cy + 66), bend=0.3, w=26,
              col=(30, 26, 24, 255))
        d.ellipse([cx + 58, cy - 96, cx + 88, cy - 66], fill=(215, 38, 61, 255))
    else:  # dito jambul 3 duri
        for dx, hh in ((-52, 62), (0, 84), (52, 62)):
            d.polygon([(cx + dx - 30, cy - 78), (cx + dx + 8, cy - 78 - hh),
                       (cx + dx + 34, cy - 72)], fill=(24, 24, 30, 255))
        d.pieslice([cx - 100, cy - 102, cx + 100, cy + 40], 195, 345,
                   fill=(24, 24, 30, 255))


def draw(kind, pose="stand", phase=0.0, expr="netral"):
    img = Image.new("RGBA", (W, Hh), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cfg = KINDS[kind]
    s = cfg["scale"]
    ph = phase * 2 * math.pi
    bob = 0
    # kerangka dasar (koordinat kanvas, kaki di y=736)
    hip = (256, 470)
    chest = (256, 330)
    head = (256, 185)
    shL, shR = (196, 345), (316, 345)
    wrL, wrR = (168, 500), (344, 500)
    anL, anR = (216, 726), (296, 726)
    handL = handR = "relax"
    lean = 0

    if pose in ("walk", "run"):
        amp = 62 if pose == "walk" else 92
        sw = math.sin(ph)
        bob = -abs(math.cos(ph)) * (6 if pose == "walk" else 14)
        anL = (256 - 34 + sw * amp, 726 - max(0, math.cos(ph)) * 34)
        anR = (256 + 34 - sw * amp, 726 - max(0, -math.cos(ph)) * 34)
        wrL = (176 - sw * amp * 0.55, 492)
        wrR = (336 + sw * amp * 0.55, 492)
        lean = 8 if pose == "walk" else 26
    elif pose == "carry":  # seikat kayu di bahu kanan
        sw = math.sin(ph)
        bob = -abs(math.cos(ph)) * 6
        anL = (222 + sw * 58, 726 - max(0, math.cos(ph)) * 30)
        anR = (290 - sw * 58, 726 - max(0, -math.cos(ph)) * 30)
        wrR = (330, 300); handR = "grip"
        wrL = (176 - sw * 30, 492)
        lean = 10
    elif pose == "sit":
        hip = (256, 520); chest = (256, 385); head = (256, 240)
        shL, shR = (196, 400), (316, 400)
        wrL, wrR = (186, 560), (326, 560)
        anL, anR = (198, 726), (314, 726)
    elif pose == "sit_hold":
        hip = (256, 520); chest = (256, 385); head = (256, 240)
        shL, shR = (196, 400), (316, 400)
        wrR = (330, 452); handR = "grip"
        wrL = (190, 566)
        anL, anR = (198, 726), (314, 726)
    elif pose == "sit_drink":
        hip = (256, 520); chest = (256, 385); head = (256, 232)
        shL, shR = (196, 400), (316, 400)
        wrR = (318, 330); handR = "grip"
        wrL = (190, 566)
        anL, anR = (198, 726), (314, 726)
    elif pose == "fear":
        wrL, wrR = (140, 380), (372, 380)
        handL = handR = "open"
        hip = (256, 520); chest = (256, 392); head = (244, 248)
        shL, shR = (196, 406), (316, 406)
        anL, anR = (198, 726), (314, 726)
    elif pose == "rub":  # mengusap betis kiri
        chest = (238, 352); head = (226, 208)
        shL, shR = (180, 366), (296, 366)
        wrL = (214 + math.sin(ph) * 16, 640); handL = "open"
        wrR = (344, 500)
        anL, anR = (210, 726), (302, 726)
        lean = 12
    elif pose == "stand_hold":
        wrR = (338, 448); handR = "grip"
    elif pose == "drink":
        wrR = (322, 268); handR = "grip"
        head = (256, 178)
    elif pose == "point":
        wrR = (396, 420); handR = "point"
    elif pose == "crouch":
        hip = (256, 560); chest = (250, 440); head = (246, 300)
        shL, shR = (192, 452), (308, 452)
        wrL, wrR = (180, 620), (360, 520)
        handR = "point"
        anL, anR = (196, 726), (322, 726)
    elif pose == "wash":  # tangan ke depan bawah keran
        wrL = (300 + math.sin(ph) * 12, 540); handL = "open"
        wrR = (356, 520 + math.cos(ph) * 10); handR = "open"
        chest = (262, 338); head = (266, 196)
        lean = 10
    elif pose == "legup":  # duduk kaki kiri terangkat
        hip = (256, 520); chest = (256, 385); head = (256, 240)
        shL, shR = (196, 400), (316, 400)
        wrL, wrR = (186, 566), (340, 470)
        anL, anR = (150, 600), (314, 726)
    elif pose == "inject":  # rani menyuntik ke kanan
        wrR = (398, 430); handR = "grip"
        wrL = (330, 480); handL = "open"
        lean = 8
    elif pose == "armout":  # dito lengan kiri terulur, mata pejam
        wrL = (120, 430); handL = "open"
        wrR = (330, 540); handR = "grip"
    elif pose == "write":
        wrR = (330, 470 + math.sin(ph) * 6); handR = "grip"
        wrL = (206, 520); handL = "grip"
        head = (256, 200)
    elif pose == "wipe":
        wrR = (320, 190); handR = "open"
    elif pose == "think":
        wrR = (322, 240); handR = "open"
    elif pose == "wave":
        wrR = (368, 300 + math.sin(ph) * 22); handR = "open"
    elif pose == "sleep":
        pass  # digambar khusus di bawah

    if pose == "sleep":
        # berbaring: kepala kiri, kaki kanan, selimut menutup badan
        d.rounded_rectangle([120, 470, 470, 620], radius=46,
                            fill=cfg["legs"], outline=INK, width=5)
        for i in range(5):
            d.line([(150 + i * 66, 478), (140 + i * 66, 612)],
                   fill=(255, 255, 255, 90), width=7)
        cx, cy = 128, 500
        d.ellipse([cx - 96, cy - 96, cx + 96, cy + 96], fill=SKIN, outline=INK, width=6)
        _headgear(d, cx, cy, kind)
        _face(d, cx, cy, kind, expr)
        _shoe(d, (478, 596), kind)
        return img

    def T(p):
        x = 256 + (p[0] - 256) * s + lean * (736 - p[1]) / 736
        y = 736 - (736 - p[1]) * s + bob
        return (x, y)

    hip, chest, head = T(hip), T(chest), T(head)
    shL, shR, wrL, wrR, anL, anR = T(shL), T(shR), T(wrL), T(wrR), T(anL), T(anR)
    # anggota belakang
    _limb(d, shL, wrL, bend=-0.16)
    _limb(d, (hip[0] - 34 * s, hip[1]), anL, bend=-0.14, w=12)
    # torso kacang
    tw = 84 * s
    d.rounded_rectangle([chest[0] - tw, chest[1] - 34 * s,
                         chest[0] + tw, hip[1] + 66 * s],
                        radius=int(52 * s), fill=cfg["torso"], outline=INK, width=6)
    if kind == "darto":  # sarung kotak
        d.rounded_rectangle([hip[0] - tw, hip[1] + 6, hip[0] + tw, hip[1] + 120 * s],
                            radius=20, fill=cfg["legs"], outline=INK, width=5)
        for i in range(-2, 3):
            d.line([(hip[0] + i * 34 * s, hip[1] + 10),
                    (hip[0] + i * 34 * s, hip[1] + 116 * s)],
                   fill=(255, 255, 255, 110), width=5)
    if kind == "rani":  # lencana palang hijau
        bx, by = chest[0] + 40 * s, chest[1] + 42 * s
        d.rectangle([bx - 7, by - 20, bx + 7, by + 20], fill=(30, 160, 90, 255))
        d.rectangle([bx - 20, by - 7, bx + 20, by + 7], fill=(30, 160, 90, 255))
    if kind == "dito":  # kaus kaki putih + luka betis kiri
        d.line([(anL[0], anL[1] - 44), (anL[0], anL[1] - 8)],
               fill=(248, 248, 248, 255), width=15)
        d.line([(anL[0] - 12, anL[1] - 58), (anL[0] + 10, anL[1] - 48)],
               fill=(200, 30, 40, 255), width=5)
        d.line([(anL[0] - 10, anL[1] - 44), (anL[0] + 12, anL[1] - 36)],
               fill=(200, 30, 40, 255), width=5)
    # kaki depan + lengan depan
    _limb(d, (hip[0] + 34 * s, hip[1]), anR, bend=0.14, w=12)
    _limb(d, shR, wrR, bend=0.16)
    _shoe(d, anL, kind, flip=-1)
    _shoe(d, anR, kind, flip=1)
    # kepala
    r = 100 * s
    d.ellipse([head[0] - r, head[1] - r, head[0] + r, head[1] + r],
              fill=SKIN, outline=INK, width=6)
    _headgear(d, head[0], head[1], kind, sway=math.sin(ph))
    _face(d, head[0], head[1], kind, expr)
    _hand(d, wrL, handL)
    _hand(d, wrR, handR)
    return img


if __name__ == "__main__":
    import os
    os.makedirs("/tmp/sprite-test", exist_ok=True)
    for kind in KINDS:
        for pose in ("stand", "walk", "run", "sit_hold", "fear", "rub",
                     "wash", "sleep", "crouch", "inject"):
            draw(kind, pose, 0.3, "gelisah").save(f"/tmp/sprite-test/{kind}-{pose}.png")
    print("ok")
