#!/usr/bin/env python3
"""gen_assets.py — Generate sprite sequence karakter + tekstur diegetic/ECG/globe
dengan python sistem + PIL (Blender tidak punya PIL).

Pakai:
  python3 gen_assets.py sprites <shot> <f0> <f1>   # assets/sprites/S<nn>/<role>_####.png
  python3 gen_assets.py still-sprites              # 1 sprite per shot di frame still
  python3 gen_assets.py textures                   # assets/tex/*.png + ecg sequence
Sprite dinamai per frame global agar image sequence Blender offset sederhana.
"""
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import character
import timeline

ASSETS = os.path.join(HERE, "assets")
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def gen_sprites(shot, f0, f1):
    out = os.path.join(ASSETS, "sprites", f"S{shot:02d}")
    os.makedirs(out, exist_ok=True)
    for role, tracks in timeline.TRACKS.items():
        if shot not in tracks:
            continue
        shot_start = timeline.SHOTS[shot][0]
        for f in range(f0, f1 + 1):
            s = timeline.sample_track(tracks[shot], f, character.POSES)
            img = character.draw_character(role=role, view=s["view"],
                                           expression=s["expr"], pose=s["pose"])
            # sequence Blender: nomor file mulai 0001 di frame awal shot
            img.save(os.path.join(out, f"{role}_{f - shot_start + 1:04d}.png"))
        print(f"S{shot:02d} {role}: {f1-f0+1} sprite -> {out}")


def gen_still_sprites():
    for shot, f in timeline.STILL_FRAMES.items():
        gen_sprites(shot, f, f)


# ---------------------------------------------------------------- tekstur
def _font(size):
    return ImageFont.truetype(FONT_BOLD, size)


def text_texture(path, text, color=(0, 245, 212), size=120, glow=True):
    """Teks diegetic transparan berpendar (ditempel di permukaan 3D)."""
    pad = 40
    tmp = Image.new("RGBA", (10, 10), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    bbox = d.textbbox((0, 0), text, font=_font(size))
    w, h = bbox[2] - bbox[0] + pad * 2, bbox[3] - bbox[1] + pad * 2
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if glow:
        for dx, dy in ((3, 0), (-3, 0), (0, 3), (0, -3), (2, 2), (-2, -2)):
            d.text((pad - bbox[0] + dx, pad - bbox[1] + dy), text,
                   font=_font(size), fill=color + (70,))
    d.text((pad - bbox[0], pad - bbox[1]), text, font=_font(size),
           fill=color + (255,))
    img.save(path)
    return path


def ecg_frame(bpm, phase, w=1024, h=640):
    """Satu frame layar monitor ECG VITAL SIGNS (bukan EEG)."""
    img = Image.new("RGB", (w, h), (4, 14, 12))
    d = ImageDraw.Draw(img)
    for gx in range(0, w, 64):  # grid monitor
        d.line([(gx, 0), (gx, h)], fill=(10, 42, 36))
    for gy in range(0, h, 64):
        d.line([(0, gy), (w, gy)], fill=(10, 42, 36))
    d.text((36, 28), "ECG · VITAL SIGNS", font=_font(54), fill=(120, 255, 190))
    d.text((36, 100), "II", font=_font(44), fill=(70, 200, 150))
    flat = bpm <= 0
    col = (255, 60, 70) if flat else (60, 255, 150)
    bpm_txt = "0" if flat else str(int(round(bpm)))
    d.text((w - 300, 24), bpm_txt, font=_font(120), fill=col)
    d.text((w - 300, 160), "BPM", font=_font(48), fill=col)
    d.text((w - 300, 300), "SpO2  --", font=_font(44), fill=(90, 180, 255))
    d.text((w - 300, 370), "NIBP  --/--", font=_font(44), fill=(240, 200, 90))
    base_y, amp = 430, 150
    pts = []
    for x in range(30, w - 330):
        t = phase + (x - 30) / (w - 360) * 4.0  # 4 detik jendela
        if flat:
            y = base_y
        else:
            beat = (t * bpm / 60.0) % 1.0
            # gelombang QRS: P kecil, Q dip, R spike, S dip, T bump
            if beat < 0.10:
                v = 0.12 * math.sin(beat / 0.10 * math.pi)
            elif beat < 0.16:
                v = -0.18 * math.sin((beat - 0.10) / 0.06 * math.pi)
            elif beat < 0.22:
                v = 1.0 * math.sin((beat - 0.16) / 0.06 * math.pi)
            elif beat < 0.28:
                v = -0.30 * math.sin((beat - 0.22) / 0.06 * math.pi)
            elif beat < 0.48:
                v = 0.28 * math.sin((beat - 0.28) / 0.20 * math.pi)
            else:
                v = 0.0
            y = base_y - v * amp
        pts.append((x, y))
    d.line(pts, fill=col, width=6, joint="curve")
    if flat:
        d.text((36, 520), "ASYSTOLE", font=_font(56), fill=(255, 60, 70))
    return img


def gen_textures():
    tex = os.path.join(ASSETS, "tex")
    os.makedirs(os.path.join(tex, "ecg"), exist_ok=True)
    # ECG sequence F0450-F0599: 142 BPM -> 48 (F0525) -> flatline 0 (F0555+)
    for f in range(450, 600):
        if f < 525:
            bpm = 142 + (48 - 142) * (f - 450) / 75
        elif f < 555:
            bpm = 48 * (1 - (f - 525) / 30)
            if bpm < 8:
                bpm = 0
        else:
            bpm = 0
        ecg_frame(bpm, phase=(f - 450) / 30.0).save(
            os.path.join(tex, "ecg", f"ecg_{f-449:04d}.png"))
    print("ECG sequence 150 frame")
    text_texture(os.path.join(tex, "txt_2cm.png"), "2 CM / HARI")
    for i in (1, 2, 3):
        text_texture(os.path.join(tex, f"txt_bulan{i}.png"), f"BULAN {i}")
    text_texture(os.path.join(tex, "txt_timer.png"), "15:00",
                  color=(140, 240, 255), size=170)
    text_texture(os.path.join(tex, "txt_59000.png"), "59.000 NYAWA / TAHUN",
                  color=(255, 90, 90), size=96)
    text_texture(os.path.join(tex, "txt_9menit.png"), "1 ORANG / 9 MENIT",
                  color=(255, 170, 120), size=96)
    text_texture(os.path.join(tex, "txt_klinik.png"), "KLINIK",
                  color=(180, 240, 255), size=110)
    # wajah cermin S11 (pantulan gelisah) dari sprite depan
    face = character.draw_character(
        view="front", expression="anxious",
        pose=dict(character.POSES["stand"], head_tilt=6, gaze=(0.2, 0.2),
                  arm_r=(148, -58), arm_l=(-30, -62)))
    face.save(os.path.join(tex, "mirror_face.png"))
    # globe: benua stilisasi equirectangular (daratan hijau-abu di laut gelap)
    w, h = 2048, 1024
    img = Image.new("RGB", (w, h), (10, 22, 38))
    d = ImageDraw.Draw(img)
    land = (52, 84, 70)
    # poligon benua kasar (lon/lat -> px), cukup terbaca sebagai peta dunia
    continents = [
        # Amerika Utara
        [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 69), (-85, 66),
         (-80, 73), (-75, 72), (-65, 62), (-55, 52), (-65, 44), (-70, 42),
         (-74, 39), (-76, 35), (-80, 32), (-81, 26), (-84, 30), (-89, 30),
         (-94, 29), (-97, 26), (-97, 22), (-94, 18), (-90, 21), (-87, 21),
         (-83, 9), (-78, 8), (-83, 15), (-92, 15), (-105, 20), (-110, 24),
         (-114, 30), (-117, 33), (-122, 37), (-124, 46), (-130, 55),
         (-150, 60), (-165, 60)],
        # Amerika Selatan
        [(-78, 7), (-72, 12), (-64, 10), (-52, 5), (-44, -3), (-35, -8),
         (-39, -15), (-40, -22), (-48, -26), (-52, -33), (-58, -39),
         (-65, -41), (-65, -45), (-67, -50), (-68, -54), (-71, -54),
         (-74, -50), (-73, -44), (-72, -37), (-71, -30), (-70, -20),
         (-70, -18), (-75, -15), (-77, -12), (-80, -5), (-80, 1)],
        # Afrika
        [(-17, 15), (-10, 31), (0, 36), (10, 37), (20, 32), (30, 31),
         (34, 28), (38, 22), (40, 15), (43, 12), (48, 11), (51, 12),
         (48, 5), (42, -2), (40, -10), (36, -20), (33, -26), (28, -33),
         (20, -35), (17, -32), (15, -27), (13, -18), (12, -10), (13, -2),
         (9, 4), (2, 6), (-8, 5), (-13, 8)],
        # Eropa-Asia
        [(-9, 43), (-2, 48), (0, 51), (5, 53), (8, 55), (12, 56), (18, 56),
         (21, 60), (25, 66), (30, 70), (45, 68), (60, 69), (75, 72),
         (90, 75), (105, 77), (120, 73), (140, 72), (160, 70), (178, 66),
         (170, 60), (158, 52), (142, 50), (140, 40), (129, 33), (122, 31),
         (120, 25), (110, 20), (108, 12), (104, 8), (100, 6), (98, 10),
         (94, 17), (91, 22), (88, 22), (80, 15), (77, 8), (72, 20),
         (66, 25), (61, 25), (57, 27), (52, 26), (50, 29), (48, 30),
         (44, 29), (43, 12), (40, 15), (35, 28), (34, 31), (36, 36),
         (30, 36), (27, 37), (23, 36), (19, 40), (15, 38), (12, 44),
         (7, 44), (3, 42), (0, 39), (-2, 37), (-6, 36), (-9, 37)],
        # Australia + Indonesia kasar
        [(113, -22), (114, -28), (115, -34), (118, -35), (124, -33),
         (130, -32), (135, -35), (138, -36), (140, -38), (145, -38),
         (150, -37), (153, -30), (153, -25), (151, -20), (146, -19),
         (143, -15), (142, -11), (141, -13), (136, -15), (136, -12),
         (132, -11), (126, -14), (122, -17), (118, -20)],
        [(95, 5), (100, 0), (105, -6), (110, -7), (115, -8), (120, -9),
         (125, -9), (131, -3), (136, -2), (141, -3), (146, -6), (147, -9),
         (142, -8), (136, -7), (131, -4), (120, -2), (110, -1), (100, 2)],
    ]
    for poly in continents:
        pts = [((lon + 180) / 360 * w, (90 - lat) / 180 * h) for lon, lat in poly]
        d.polygon(pts, fill=land)
    img.save(os.path.join(tex, "globe.png"))
    print("tekstur diegetic + globe + mirror_face OK")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "sprites":
        gen_sprites(int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]))
    elif cmd == "still-sprites":
        gen_still_sprites()
    elif cmd == "textures":
        gen_textures()
    else:
        raise SystemExit(f"perintah tak dikenal: {cmd}")
