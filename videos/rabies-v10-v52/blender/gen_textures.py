#!/usr/bin/env python3
"""Tekstur prosedural PIL untuk V10: wajah atlas per ekspresi, kain, keramik,
kayu, poster, jam, register. Dijalankan sebelum Blender (lokal + GitHub)."""
import math, os, random
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "tex")
os.makedirs(OUT, exist_ok=True)
random.seed(42)

def font(sz, bold=True):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()

def save(im, name):
    im.save(os.path.join(OUT, name)); print("tex", name, im.size)

# ---------- wajah: garis tipis di atas transparan, tanpa hidung/pipi/telinga ----------
# kanvas 1024x1024 memetakan patch depan kepala (lebar ~0.9H, tinggi ~0.9H)
INK = (21, 21, 27, 255)
EXPR = {  # brow_dy, brow_tilt(deg, + = turun dalam), eye, mouth
 "netral":  (0, 0, "dot", "flat"),   "acuh":    (6, -8, "half", "smirk"),
 "lelah":   (-2, 4, "half", "flat_short"), "gelisah": (-6, 6, "dot_side", "wave"),
 "ngeri":   (-16, 18, "ring_big", "o_small"), "pasrah": (-10, -6, "arc_down", "down"),
 "peduli":  (-6, 8, "dot", "smile_small"), "serius": (4, 6, "dot", "flat"),
 "ceria":   (-6, -5, "dot", "smile"), "kaget": (-14, 15, "ring", "o_small"),
 "meringis":(6, 14, "line", "teeth"), "berani": (6, 10, "dot", "firm"),
 "lega":    (-4, -3, "arc_up", "smile"), "kedip": (0, 0, "line", "flat"),
}
def face(expr, mustache=False):
    im = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    bdy, tilt, eye, mouth = EXPR[expr]
    ey, ex, edx = 462, 512, 238          # mata 55% dari atas patch, jarak 0.34H
    by = ey - 120 + bdy
    for s in (-1, 1):                     # alis: tilt + = ujung dalam turun
        cx = ex + s * edx
        inner = (cx - s * 96, by + tilt * 1.8)
        outer = (cx + s * 96, by - tilt * 0.6)
        mid = (cx, by - 14 + tilt * 0.4)
        d.line([outer, mid, inner], fill=INK, width=24, joint="curve")
    for s in (-1, 1):
        cx = ex + s * edx
        if eye == "dot":
            d.ellipse([cx - 35, ey - 35, cx + 35, ey + 35], fill=INK)
        elif eye == "dot_side":
            d.ellipse([cx - 8, ey - 26, cx + 44, ey + 26], fill=INK)
        elif eye == "half":
            d.arc([cx - 62, ey - 40, cx + 62, ey + 52], 15, 165, fill=INK, width=16)
            d.ellipse([cx - 20, ey - 6, cx + 20, ey + 34], fill=INK)
        elif eye == "arc_down":
            d.arc([cx - 60, ey - 52, cx + 60, ey + 40], 20, 160, fill=INK, width=17)
        elif eye == "arc_up":
            d.arc([cx - 60, ey - 30, cx + 60, ey + 62], 200, 340, fill=INK, width=17)
        elif eye == "line":
            d.line([cx - 58, ey, cx + 58, ey], fill=INK, width=17)
        elif eye in ("ring", "ring_big"):
            r = 66 if eye == "ring" else 80
            d.ellipse([cx - r, ey - r, cx + r, ey + r], outline=INK, width=15)
            d.ellipse([cx - 17, ey - 17, cx + 17, ey + 17], fill=INK)
    my = 790                              # mulut 78%
    if mouth == "flat":
        d.line([ex - 88, my, ex + 88, my], fill=INK, width=16)
    elif mouth == "flat_short":
        d.line([ex - 60, my, ex + 60, my], fill=INK, width=16)
    elif mouth == "firm":
        d.line([ex - 82, my, ex + 82, my], fill=INK, width=20)
    elif mouth == "smirk":
        d.line([ex - 70, my + 14, ex + 78, my - 16], fill=INK, width=15)
    elif mouth == "down":
        d.arc([ex - 80, my - 30, ex + 80, my + 90], 200, 340, fill=INK, width=16)
    elif mouth == "smile_small":
        d.arc([ex - 74, my - 64, ex + 74, my + 44], 25, 155, fill=INK, width=16)
    elif mouth == "smile":
        d.arc([ex - 112, my - 86, ex + 112, my + 62], 20, 160, fill=INK, width=18)
    elif mouth == "wave":
        pts = [(ex - 92 + i * 23, my + 14 * math.sin(i * 1.7)) for i in range(9)]
        d.line(pts, fill=INK, width=15, joint="curve")
    elif mouth == "o_big":
        d.ellipse([ex - 58, my - 66, ex + 58, my + 66], outline=INK, width=17)
    elif mouth == "o_small":
        d.ellipse([ex - 38, my - 44, ex + 38, my + 44], outline=INK, width=16)
    elif mouth == "teeth":
        d.rounded_rectangle([ex - 104, my - 42, ex + 104, my + 42], 26, outline=INK, width=15)
        for i in range(-2, 3):
            d.line([ex + i * 42, my - 40, ex + i * 42, my + 40], fill=INK, width=9)
        d.line([ex - 100, my, ex + 100, my], fill=INK, width=9)
    if mustache:                          # kumis Darto: dua lengkung tebal
        for s in (-1, 1):
            pts = []
            for i in range(21):
                t = i / 20
                pts.append((ex + s * (14 + 168 * t), my - 58 + 46 * math.sin(t * 2.4) - 26 * t))
            d.line(pts, fill=INK, width=46, joint="curve")
    return im

for e in EXPR:
    save(face(e), f"face_{e}.png")
    save(face(e, True), f"face_{e}_darto.png")

# ---------- kain / permukaan ----------
def noise_over(im, amt=10):
    noise = Image.effect_noise(im.size, amt * 2.2).convert('RGB')
    return Image.blend(im.convert('RGB'), noise, 0.16)

def plaid():  # sarung kotak biru #1E3A5F
    im = Image.new("RGB", (512, 512), (30, 58, 95)); d = ImageDraw.Draw(im)
    for i in range(0, 512, 64):
        d.rectangle([i, 0, i + 30, 512], fill=(24, 46, 78))
        d.rectangle([0, i, 512, i + 30], fill=(38, 70, 112))
        d.line([i + 32, 0, i + 32, 512], fill=(96, 132, 172), width=2)
        d.line([0, i + 32, 512, i + 32], fill=(90, 130, 175), width=3)
        d.line([i + 48, 0, i + 48, 512], fill=(200, 170, 90), width=2)
    return noise_over(im, 7)
save(plaid(), "sarung_plaid.png")

def sheet():  # seprai tenun garis biru-putih + noda lembap
    im = Image.new("RGB", (1024, 1024), (238, 234, 224)); d = ImageDraw.Draw(im)
    for i in range(0, 1024, 128):
        d.rectangle([i, 0, i + 34, 1024], fill=(196, 212, 226))
        d.rectangle([i + 40, 0, i + 48, 1024], fill=(150, 178, 205))
    for _ in range(2600):  # serat tenun
        x, y = random.randrange(1024), random.randrange(1024)
        d.line([x, y, x + random.randint(4, 14), y], fill=(205, 212, 216), width=1)
    for _ in range(7):     # noda lembap
        x, y, r = random.randrange(1024), random.randrange(1024), random.randint(40, 130)
        d.ellipse([x - r, y - r // 2, x + r, y + r // 2], fill=(214, 208, 188))
    return noise_over(im, 6)
save(sheet(), "seprai.png")

def floor_tiles():
    im = Image.new("RGB", (1024, 1024), (196, 188, 168)); d = ImageDraw.Draw(im)
    for gy in range(4):
        for gx in range(4):
            v = random.randint(-12, 12)
            d.rectangle([gx * 256 + 4, gy * 256 + 4, gx * 256 + 252, gy * 256 + 252],
                        fill=(222 + v, 214 + v, 192 + v))
            for _ in range(40):
                x = gx * 256 + random.randrange(250); y = gy * 256 + random.randrange(250)
                d.ellipse([x, y, x + random.randint(3, 16), y + random.randint(2, 8)],
                          fill=(198, 188, 166))
    return noise_over(im, 8)
save(floor_tiles(), "lantai_keramik.png")

def wall_tiles():
    im = Image.new("RGB", (1024, 512), (150, 158, 150)); d = ImageDraw.Draw(im)
    for gy in range(4):
        for gx in range(8):
            v = random.randint(-9, 9)
            d.rectangle([gx * 128 + 3, gy * 128 + 3, gx * 128 + 125, gy * 128 + 125],
                        fill=(226 + v, 236 + v, 228 + v))
    for _ in range(10):  # lumut/noda di nat
        x, y = random.randrange(1024), random.randrange(512)
        d.ellipse([x, y, x + random.randint(20, 70), y + random.randint(8, 26)],
                  fill=(168, 182, 160))
    return noise_over(im, 6)
save(wall_tiles(), "dinding_keramik.png")

def plaster():
    im = Image.new("RGB", (512, 512), (176, 192, 166)); d = ImageDraw.Draw(im)
    for _ in range(90):
        x, y, r = random.randrange(512), random.randrange(512), random.randint(18, 90)
        c = random.choice([(168, 186, 160), (186, 200, 176), (160, 178, 154), (194, 206, 184)])
        d.ellipse([x - r, y - r // 2, x + r, y + r // 2], fill=c)
    for _ in range(14):  # retak rambut
        x, y = random.randrange(512), random.randrange(512)
        pts = [(x + i * random.randint(-6, 10), y + i * random.randint(6, 16)) for i in range(7)]
        d.line(pts, fill=(110, 130, 112), width=2)
    return noise_over(im, 9)
save(plaster(), "plester_hijau.png")

def wood(base=(130, 94, 60), dark=(112, 78, 50), light=(148, 112, 76)):
    im = Image.new("RGB", (1024, 512), base); d = ImageDraw.Draw(im)
    for p in range(4):
        y0 = p * 128
        d.rectangle([0, y0, 1024, y0 + 126], fill=tuple(c + random.randint(-10, 10) for c in base))
        for _ in range(26):
            y = y0 + random.randrange(126); amp = random.uniform(1, 4)
            pts = [(x, y + amp * math.sin(x / random.uniform(60, 160))) for x in range(0, 1024, 32)]
            d.line(pts, fill=random.choice([dark, light]), width=random.randint(1, 3))
        for _ in range(3):  # simpul
            x, y = random.randrange(1024), y0 + random.randrange(20, 108)
            for r in (16, 11, 6):
                d.ellipse([x - r, y - r // 2, x + r, y + r // 2], outline=dark, width=2)
        d.line([0, y0 + 127, 1024, y0 + 127], fill=(52, 34, 20), width=3)
    return noise_over(im, 8)
save(wood(), "kayu.png")
save(wood((104, 116, 104), (88, 100, 90), (122, 134, 120)), "kayu_cat_hijau.png")

def curtain():
    im = Image.new("RGB", (512, 512), (52, 110, 84)); d = ImageDraw.Draw(im)
    for x in range(512):
        v = int(26 * math.sin(x / 512 * math.pi * 14))
        d.line([x, 0, x, 512], fill=(52 + v, 110 + v, 84 + v))
    for _ in range(1500):
        x, y = random.randrange(512), random.randrange(512)
        d.line([x, y, x, y + random.randint(4, 12)], fill=(40, 92, 70), width=1)
    return im
save(curtain(), "tirai_hijau.png")

def poster_cuci():
    im = Image.new("RGB", (512, 720), (240, 244, 240)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 512, 120], fill=(30, 120, 160))
    d.text((256, 60), "CUCI TANGAN", font=font(52), fill=(255, 255, 255), anchor="mm")
    d.text((256, 168), "15 MENIT  •  SABUN", font=font(36), fill=(30, 90, 120), anchor="mm")
    # ikon keran + tangan sederhana (gambar poster, bukan latar)
    d.rectangle([196, 240, 256, 470], fill=(140, 150, 158))       # pipa tegak
    d.rectangle([196, 240, 340, 292], fill=(120, 132, 142))       # lengan keran
    d.rectangle([306, 292, 340, 340], fill=(100, 112, 122))       # mulut keran
    d.rectangle([176, 214, 276, 240], fill=(90, 160, 190))        # tuas
    d.ellipse([306, 356, 340, 404], fill=(90, 170, 220))          # tetes besar
    for i in range(9):
        x = 288 + i * 7
        d.line([x, 340, x + random.randint(-4, 4), 500], fill=(90, 170, 220), width=5)
    for cx, cy, r in [(180, 540, 34), (250, 575, 26), (330, 540, 30), (290, 610, 20)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(90, 170, 220), width=5)
    d.rectangle([40, 648, 472, 692], fill=(46, 163, 154))
    d.text((256, 670), "POS KESEHATAN DESA SUKAMAJU", font=font(25), fill=(255, 255, 255), anchor="mm")
    return noise_over(im, 5)
save(poster_cuci(), "poster_cuci.png")

def poster_rabies():
    im = Image.new("RGB", (512, 720), (246, 240, 226)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 512, 130], fill=(200, 40, 48))
    d.text((256, 65), "WASPADA RABIES", font=font(50), fill=(255, 255, 255), anchor="mm")
    # siluet anjing sederhana
    d.ellipse([120, 300, 360, 440], fill=(90, 70, 50))
    d.ellipse([320, 250, 440, 370], fill=(90, 70, 50))
    d.polygon([(345, 265), (385, 190), (405, 280)], fill=(74, 56, 40))
    d.rectangle([150, 420, 185, 540], fill=(90, 70, 50)); d.rectangle([300, 420, 335, 540], fill=(90, 70, 50))
    d.line([125, 330, 60, 260], fill=(90, 70, 50), width=22)
    for i, t in enumerate(["DIGIGIT? CUCI LUKA", "DENGAN SABUN 15 MENIT", "LALU KE POS KESEHATAN"]):
        d.text((256, 580 + i * 44), t, font=font(33), fill=(60, 40, 30), anchor="mm")
    return noise_over(im, 5)
save(poster_rabies(), "poster_rabies.png")

def clock_face():
    im = Image.new("RGB", (512, 512), (242, 240, 232)); d = ImageDraw.Draw(im)
    d.ellipse([16, 16, 496, 496], outline=(40, 44, 48), width=14)
    for i in range(12):
        a = i * math.pi / 6
        r1, r2 = (196, 228) if i % 3 == 0 else (210, 228)
        d.line([256 + r1 * math.sin(a), 256 - r1 * math.cos(a),
                256 + r2 * math.sin(a), 256 - r2 * math.cos(a)], fill=(40, 44, 48),
               width=12 if i % 3 == 0 else 6)
    d.text((256, 150), "POS", font=font(40), fill=(90, 100, 105), anchor="mm")
    return noise_over(im, 4)
save(clock_face(), "jam.png")

def register_pages():
    im = Image.new("RGB", (1024, 640), (244, 240, 228)); d = ImageDraw.Draw(im)
    d.line([512, 0, 512, 640], fill=(190, 180, 160), width=6)
    for side in (0, 512):
        d.rectangle([side + 30, 34, side + 482, 92], outline=(120, 140, 150), width=3)
        d.text((side + 256, 63), "REGISTER PASIEN", font=font(34), fill=(70, 90, 110), anchor="mm")
        for r in range(9):
            y = 130 + r * 54
            d.line([side + 30, y + 38, side + 482, y + 38], fill=(180, 190, 196), width=2)
            for cxx in (120, 300, 400):
                d.line([side + cxx, y, side + cxx, y + 38], fill=(180, 190, 196), width=2)
            # coretan tulisan tangan
            x = side + 44
            while x < side + random.randint(300, 460):
                wlen = random.randint(24, 64)
                pts = [(x + i * 4, y + 24 + 5 * math.sin(i * 1.3)) for i in range(wlen // 4)]
                d.line(pts, fill=(60, 70, 110), width=3); x += wlen + 16
    return noise_over(im, 4)
save(register_pages(), "register.png")

def book_cover():
    im = Image.new("RGB", (512, 720), (36, 84, 96)); d = ImageDraw.Draw(im)
    d.rectangle([28, 28, 484, 692], outline=(220, 200, 140), width=5)
    d.text((256, 120), "BUKU", font=font(64), fill=(240, 230, 200), anchor="mm")
    d.text((256, 200), "REGISTER", font=font(64), fill=(240, 230, 200), anchor="mm")
    d.rectangle([206, 300, 306, 400], fill=(46, 163, 154))
    d.rectangle([241, 318, 271, 382], fill=(255, 255, 255))
    d.rectangle([224, 335, 288, 365], fill=(255, 255, 255))
    d.text((256, 560), "POS KESEHATAN", font=font(38), fill=(220, 210, 180), anchor="mm")
    d.text((256, 612), "DESA SUKAMAJU", font=font(38), fill=(220, 210, 180), anchor="mm")
    return noise_over(im, 6)
save(book_cover(), "sampul_register.png")

def bottle_label():
    im = Image.new("RGB", (256, 256), (244, 242, 236)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 256, 64], fill=(46, 163, 154))
    d.text((128, 32), "OBAT", font=font(36), fill=(255, 255, 255), anchor="mm")
    for r in range(4):
        d.line([28, 104 + r * 36, 228 - random.randint(0, 60), 104 + r * 36],
               fill=(110, 120, 128), width=7)
    return im
save(bottle_label(), "label_botol.png")

def rain_glass():
    im = Image.new("RGBA", (512, 512), (160, 190, 210, 26)); d = ImageDraw.Draw(im)
    for _ in range(420):
        x, y, r = random.randrange(512), random.randrange(512), random.randint(2, 7)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(210, 232, 245, 150))
    for _ in range(60):
        x, y = random.randrange(512), random.randrange(400)
        d.line([x, y, x + random.randint(-3, 3), y + random.randint(26, 90)],
               fill=(200, 226, 242, 120), width=3)
    return im
save(rain_glass(), "kaca_hujan.png")

def koko():
    im = Image.new("RGB", (512, 512), (217, 201, 163)); d = ImageDraw.Draw(im)
    for x in range(0, 512, 16):
        d.line([x, 0, x, 512], fill=(210, 195, 158), width=3)
    for _ in range(900):
        x, y = random.randrange(512), random.randrange(512)
        d.line([x, y, x + 6, y], fill=(226, 212, 178), width=1)
    return noise_over(im, 6)
save(koko(), "koko.png")

def tunik():
    im = Image.new("RGB", (512, 512), (47, 163, 154)); d = ImageDraw.Draw(im)
    for x in range(0, 512, 18):
        d.line([x, 0, x, 512], fill=(43, 152, 143), width=4)
    for _ in range(700):
        x, y = random.randrange(512), random.randrange(512)
        d.line([x, y, x + 6, y], fill=(70, 182, 172), width=1)
    return noise_over(im, 6)
save(tunik(), "tunik.png")

def kaus():
    im = Image.new("RGB", (512, 512), (242, 194, 48)); d = ImageDraw.Draw(im)
    for x in range(0, 512, 10):
        d.line([x, 0, x, 512], fill=(230, 180, 40), width=3)
    return noise_over(im, 6)
save(kaus(), "kaus_kuning.png")
print("selesai", len(os.listdir(OUT)), "tekstur")
