#!/usr/bin/env python3
"""18 shots S01-S18 per master shot map PDF. scene(shot,t) t=0..1 within shot."""
import math, random
from PIL import Image, ImageDraw, ImageFilter
from render_v6 import *

# ---------- set builders ----------
_SET_CACHE = {}
def _cached(key, fn, *a, **k):
    if key not in _SET_CACHE:
        _SET_CACHE[key] = fn(*a, **k)
    return _SET_CACHE[key].copy()

def _set_room_dark(seed=1, lamp_x=540, lamp_y=210, warm=True):
    img = vgrad(W, H, hx('#0B1018'), hx('#05070C'), mid=hx('#121820'))
    img = brick_wall(img, 0, 1180, hx('#121820'), (6, 9, 14), seed=seed, alpha=70)
    # window with blinds left, moonlight
    ov, d = overlay(img)
    d.rounded_rectangle([70, 240, 330, 760], radius=10, fill=(26, 44, 58, 255),
                        outline=(52, 72, 88, 255), width=8)
    for i in range(11):
        y = 268+i*44
        d.line([(84, y), (316, y-16)], fill=(96, 140, 165, 170), width=9)
    d.ellipse([228, 292, 288, 352], fill=(226, 238, 246, 235))  # moon
    # shelf right with jars/books silhouettes
    for sy in (430, 640):
        d.rectangle([742, sy, 1030, sy+16], fill=(34, 26, 20, 255))
        rnd = random.Random(seed+sy)
        x = 758
        while x < 990:
            bw = rnd.uniform(26, 52); bh = rnd.uniform(80, 150)
            col = rnd.choice([(44, 58, 74), (74, 52, 44), (38, 66, 62), (84, 70, 48)])
            d.rounded_rectangle([x, sy-bh, x+bw, sy], radius=6, fill=col+(255,),
                                outline=(10, 12, 16, 255), width=3)
            x += bw+8
    # picture frame crooked
    d.polygon([(430, 300), (650, 286), (656, 470), (436, 484)], fill=(30, 40, 52, 255),
              outline=(92, 74, 48, 255), width=8)
    d.ellipse([500, 330, 590, 420], fill=(58, 78, 96, 255))
    paste_ov(img, ov)
    # hanging lamp + cone of light
    ov, d = overlay(img)
    d.line([(lamp_x, 0), (lamp_x, lamp_y-70)], fill=(16, 18, 22, 255), width=7)
    d.polygon([(lamp_x-130, lamp_y+40), (lamp_x+130, lamp_y+40), (lamp_x+52, lamp_y-78),
               (lamp_x-52, lamp_y-78)], fill=(24, 30, 38, 255), outline=(70, 84, 100, 255), width=4)
    d.ellipse([lamp_x-46, lamp_y+18, lamp_x+46, lamp_y+58], fill=(255, 214, 150, 255))
    d.polygon([(lamp_x-110, lamp_y+46), (lamp_x+110, lamp_y+46), (lamp_x+470, 1420),
               (lamp_x-470, 1420)], fill=(246, 173, 85, 34))
    paste_ov(img, ov, blur=6)
    glow(img, lamp_x, lamp_y+40, 300, hx('#F6AD55'), alpha=95)
    img = floor_persp(img, 1400, hx('#14100D'), (40, 30, 20), glowcol=hx('#F6AD55'))
    img = fog(img, seed, 1050, 1420, alpha=16)
    img = dust(img, seed, 80, 1350, alpha=60)
    return img

def _set_alley(seed=2, morning=0.0):
    top = mix(hx('#0A1220'), hx('#7FA8C9'), morning)
    mid = mix(hx('#171E28'), hx('#E8C9A0'), morning)
    img = vgrad(W, H, top, hx('#07090F'), mid=mid)
    img = brick_wall(img, 120, 1250, hx('#2B303A'), (12, 14, 20), seed=seed, alpha=95)
    ov, d = overlay(img)
    # buildings silhouettes + lit windows
    rnd = random.Random(seed)
    for bx, bw, bh in ((0, 300, 900), (760, 320, 1020)):
        d.rectangle([bx, 1250-bh, bx+bw, 1250], fill=(16, 20, 28, 235))
        for wy in range(1250-bh+60, 1180, 118):
            for wx in range(bx+34, bx+bw-50, 86):
                if rnd.random() < 0.42:
                    warm = rnd.random() < 0.7
                    d.rectangle([wx, wy, wx+44, wy+64],
                                fill=((246, 173, 85, 225) if warm else (120, 210, 220, 200)))
                    d.line([(wx+22, wy), (wx+22, wy+64)], fill=(20, 24, 30, 255), width=4)
    # neon sign right
    d.rounded_rectangle([806, 330, 1010, 470], radius=16, outline=hx('#38B2AC')+(255,), width=7)
    d.rounded_rectangle([806, 330, 1010, 470], radius=16, outline=(160, 255, 246, 120), width=16)
    # pipes + fence
    for px in (120, 168):
        d.rectangle([px, 300, px+26, 1250], fill=(44, 54, 64, 255), outline=(14, 18, 24, 255), width=3)
        for py in range(380, 1220, 210):
            d.rectangle([px-6, py, px+32, py+22], fill=(70, 84, 98, 255))
    for fx in range(0, W, 54):
        d.line([(fx, 1080), (fx, 1300)], fill=(26, 32, 40, 220), width=7)
    d.line([(0, 1120), (W, 1120)], fill=(26, 32, 40, 220), width=8)
    # street lamp left
    d.line([(250, 1250), (250, 420)], fill=(20, 26, 34, 255), width=16)
    d.line([(250, 420), (380, 380)], fill=(20, 26, 34, 255), width=13)
    d.ellipse([348, 356, 420, 404], fill=(255, 190, 110, 255))
    d.polygon([(360, 400), (420, 400), (640, 1300), (120, 1300)], fill=(224, 122, 56, 30))
    paste_ov(img, ov, blur=2)
    glow(img, 384, 382, 240, hx('#E07A38'), alpha=100)
    glow(img, 908, 400, 210, hx('#38B2AC'), alpha=55)
    # wet asphalt
    img = floor_persp(img, 1250, hx('#171E28'), (44, 56, 72), glowcol=hx('#E07A38'))
    ov, d = overlay(img)
    rnd = random.Random(seed+9)
    for i in range(9):  # puddles with reflections
        cx, cy = rnd.uniform(90, 990), rnd.uniform(1320, 1820)
        rx, ry = rnd.uniform(90, 240), rnd.uniform(16, 40)
        d.ellipse([cx-rx, cy-ry, cx+rx, cy+ry], fill=(70, 110, 140, 110))
        d.ellipse([cx-rx*0.6, cy-ry*0.5, cx+rx*0.2, cy+ry*0.4], fill=(246, 173, 85, 80))
    for i in range(130):  # wet sparkle / drizzle residue
        x, y = rnd.uniform(0, W), rnd.uniform(1260, 1900)
        d.line([(x, y), (x+rnd.uniform(10, 42), y)], fill=(180, 215, 235, 90), width=2)
    paste_ov(img, ov, blur=2)
    img = fog(img, seed, 900, 1300, alpha=22)
    return img

def _set_bio(seed=3):
    img = vgrad(W, H, hx('#0D0A1A'), hx('#05030E'), mid=hx('#160E2E'))
    ov, d = overlay(img); rnd = random.Random(seed)
    for i in range(220):  # micro particles / bokeh
        x, y = rnd.uniform(0, W), rnd.uniform(0, 1450)
        r = rnd.uniform(2, 26)
        col = rnd.choice([(90, 60, 160), (0, 245, 212), (255, 42, 109), (140, 120, 220)])
        d.ellipse([x-r, y-r, x+r, y+r], fill=col+(int(rnd.uniform(14, 70)),))
    # tissue fibres background
    for i in range(34):
        x, y = rnd.uniform(-100, W), rnd.uniform(0, 1450)
        pts = [(x+k*36, y+math.sin(k*1.3+i)*26) for k in range(9)]
        d.line(pts, fill=(96, 64, 120, 52), width=int(rnd.uniform(4, 13)), joint='curve')
    paste_ov(img, ov, blur=3)
    img = fog(img, seed, 700, 1420, color=(110, 80, 180), alpha=20)
    return img

def _set_med(seed=4, red_glow=0.0):
    img = vgrad(W, H, hx('#101826'), hx('#070B12'), mid=hx('#1E293B'))
    ov, d = overlay(img)
    # wall panels
    for x in range(0, W, 270):
        d.line([(x, 0), (x, 1380)], fill=(52, 68, 88, 130), width=4)
    for y in (360, 720, 1080):
        d.line([(0, y), (W, y)], fill=(52, 68, 88, 110), width=4)
    # ceiling light panel
    d.rounded_rectangle([240, 90, 840, 180], radius=18, fill=(226, 232, 240, 235),
                        outline=(120, 140, 160, 255), width=5)
    for x in range(300, 820, 86):
        d.line([(x, 100), (x, 170)], fill=(170, 188, 205, 255), width=6)
    d.polygon([(260, 180), (820, 180), (1020, 1380), (60, 1380)], fill=(200, 225, 245, 26))
    # vaccine fridge left with vial rows
    d.rounded_rectangle([56, 420, 330, 1180], radius=18, fill=(30, 44, 60, 255),
                        outline=(96, 120, 145, 255), width=6)
    d.rounded_rectangle([84, 470, 302, 980], radius=12, fill=(140, 190, 215, 90),
                        outline=(190, 225, 240, 200), width=4)
    rnd = random.Random(seed)
    for row in range(4):
        vy = 560+row*118
        d.line([(92, vy+52), (294, vy+52)], fill=(200, 230, 245, 200), width=5)
        for i in range(6):
            vx = 106+i*32
            d.rounded_rectangle([vx, vy, vx+22, vy+52], radius=5,
                                fill=(210, 238, 248, 235), outline=(110, 150, 175, 255), width=2)
            d.rectangle([vx+3, vy+22, vx+19, vy+40], fill=(0, 200, 190, 235))
            d.rectangle([vx+5, vy-8, vx+17, vy], fill=(150, 170, 190, 255))
    d.rectangle([84, 1010, 302, 1060], fill=(16, 26, 38, 255))
    d.ellipse([110, 1022, 134, 1046], fill=(0, 245, 212, 255))
    # cabinet right
    d.rounded_rectangle([770, 520, 1030, 1180], radius=14, fill=(36, 50, 68, 255),
                        outline=(96, 120, 145, 255), width=5)
    for i in range(4):
        y = 600+i*140
        d.line([(786, y), (1014, y)], fill=(96, 120, 145, 220), width=5)
        d.rounded_rectangle([900, y+44, 970, y+58], radius=7, fill=(160, 185, 205, 255))
    paste_ov(img, ov)
    glow(img, 540, 140, 420, hx('#E2E8F0'), alpha=70)
    if red_glow > 0:
        glow(img, 540, 760, 560, hx('#FF2A6D'), alpha=int(85*red_glow))
    img = floor_persp(img, 1380, hx('#131C28'), (54, 72, 94), glowcol=hx('#9FC6E8'))
    img = dust(img, seed, 50, 1300, alpha=36)
    return img

def _set_bathroom(seed=5):
    img = vgrad(W, H, hx('#14201F'), hx('#070D0E'), mid=hx('#2C4A47'))
    ov, d = overlay(img)
    # tiles
    for x in range(0, W, 135):
        d.line([(x, 0), (x, 1300)], fill=(70, 110, 105, 120), width=3)
    for y in range(0, 1300, 135):
        d.line([(0, y), (W, y)], fill=(70, 110, 105, 120), width=3)
    rnd = random.Random(seed)
    for i in range(40):  # tile sheen variation
        x, y = rnd.randrange(0, 8)*135, rnd.randrange(0, 9)*135
        d.rectangle([x+3, y+3, x+132, y+132], fill=(190, 235, 225, int(rnd.uniform(6, 26))))
    # neon tube top
    d.rounded_rectangle([230, 120, 850, 152], radius=16, fill=(205, 255, 240, 255))
    d.polygon([(240, 152), (840, 152), (1000, 1250), (80, 1250)], fill=(150, 240, 220, 26))
    paste_ov(img, ov, blur=2)
    glow(img, 540, 140, 430, hx('#9FE8D8'), alpha=80)
    img = floor_persp(img, 1380, hx('#101A1A'), (52, 88, 84), glowcol=hx('#7FD8C8'))
    img = fog(img, seed, 500, 1300, color=(190, 235, 228), alpha=30)  # steam
    return img

def monitor(img, cx, cy, w, h, wave_t, flat=0.0, label_txt='EEG'):
    ov, d = overlay(img)
    d.rounded_rectangle([cx-w/2, cy-h/2, cx+w/2, cy+h/2], radius=26,
                        fill=(14, 20, 28, 255), outline=(88, 110, 132, 255), width=7)
    d.rounded_rectangle([cx-w/2+26, cy-h/2+26, cx+w/2-26, cy+h/2-70], radius=16,
                        fill=(6, 18, 16, 255), outline=(40, 90, 80, 255), width=3)
    # grid
    for gx in range(int(cx-w/2+26), int(cx+w/2-26), 46):
        d.line([(gx, cy-h/2+26), (gx, cy+h/2-70)], fill=(30, 80, 70, 110), width=2)
    for gy in range(int(cy-h/2+26), int(cy+h/2-70), 46):
        d.line([(cx-w/2+26, gy), (cx+w/2-26, gy)], fill=(30, 80, 70, 110), width=2)
    paste_ov(img, ov)
    ov, d = overlay(img)
    mid_y = cy-22; amp = h*0.30*(1-flat)
    pts = []
    rnd = random.Random(31)
    for i in range(121):
        t = i/120
        x = cx-w/2+44 + t*(w-88)
        # chaotic EEG -> flat: amplitude envelope decays with x and flat param
        env = clamp(1.15 - flat*1.5 - max(0, t-(1-flat))*2.2)
        y = mid_y + (math.sin(t*46+wave_t*9)*0.55 + math.sin(t*113+wave_t*17)*0.45
                     + rnd.uniform(-0.35, 0.35)) * amp * env
        pts.append((x, y))
    d.line(pts, fill=(0, 245, 170, 90), width=13, joint='curve')
    d.line(pts, fill=(120, 255, 205, 255), width=5, joint='curve')
    # heart rate number + dot
    hr = int(lerp(128, 0, clamp(flat*1.15)))
    f = font(int(h*0.16))
    d.text((cx+w/2-52, cy-h/2+86), str(hr), font=f, fill=(255, 90, 110, 255),
           anchor='rm', stroke_width=2, stroke_fill=(0, 0, 0, 255))
    d.text((cx-w/2+52, cy-h/2+70), label_txt, font=font(int(h*0.085)),
           fill=(150, 230, 210, 255), anchor='lm')
    # stand
    d.polygon([(cx-36, cy+h/2), (cx+36, cy+h/2), (cx+90, cy+h/2+120), (cx-90, cy+h/2+120)],
              fill=(30, 40, 52, 255), outline=(88, 110, 132, 255), width=4)
    for i, col in enumerate([(0, 245, 212), (246, 173, 85), (255, 42, 109)]):
        d.ellipse([cx-w/2+52+i*44-11, cy+h/2-46, cx-w/2+52+i*44+11, cy+h/2-24],
                  fill=col+(255,))
    paste_ov(img, ov, blur=1)
    return img

def faucet(img, cx, top_y, scale=1.0, flow=1.0, t=0.5):
    """Brass faucet with running water + foam. Returns stream x, spout y."""
    ov, d = overlay(img)
    s = scale
    # pipe from top
    d.rectangle([cx-34*s, top_y-320*s, cx+34*s, top_y], fill=(120, 92, 52, 255),
                outline=(52, 38, 20, 255), width=4)
    d.rectangle([cx-34*s, top_y-320*s, cx-8*s, top_y], fill=(196, 154, 92, 255))
    # horizontal arm + spout
    d.rounded_rectangle([cx-40*s, top_y-52*s, cx+190*s, top_y+30*s], radius=int(30*s),
                        fill=(150, 112, 62, 255), outline=(52, 38, 20, 255), width=4)
    d.rounded_rectangle([cx+118*s, top_y-6*s, cx+196*s, top_y+118*s], radius=int(24*s),
                        fill=(168, 128, 72, 255), outline=(52, 38, 20, 255), width=4)
    d.rectangle([cx+118*s, top_y+92*s, cx+196*s, top_y+118*s], fill=(90, 66, 36, 255))
    # valve wheel
    vx, vy = cx-4*s, top_y-118*s
    d.ellipse([vx-72*s, vy-72*s, vx+72*s, vy+72*s], outline=(178, 60, 52, 255), width=int(17*s))
    for a in (0, 60, 120):
        dx, dy = math.cos(math.radians(a))*66*s, math.sin(math.radians(a))*66*s
        d.line([(vx-dx, vy-dy), (vx+dx, vy+dy)], fill=(178, 60, 52, 255), width=int(13*s))
    d.ellipse([vx-20*s, vy-20*s, vx+20*s, vy+20*s], fill=(120, 40, 36, 255))
    paste_ov(img, ov)
    sx = cx+157*s; sy = top_y+118*s
    if flow > 0:
        ov, d = overlay(img)
        wdt = 30*s*flow
        for i in range(9):
            off = -wdt/2 + i*(wdt/8)
            pts = [(sx+off+math.sin(k*0.9+t*22+i)*5*s, sy+k*62*s) for k in range(11)]
            d.line(pts, fill=(170, 222, 248, int(150*flow)), width=max(3, int(7*s)), joint='curve')
        rnd = random.Random(int(t*997)+3)
        for i in range(int(46*flow)):  # splash droplets
            x = sx+rnd.uniform(-90, 90)*s; y = sy+600*s+rnd.uniform(-46, 26)*s
            r = rnd.uniform(3, 9)*s
            d.ellipse([x-r, y-r, x+r, y+r], fill=(215, 242, 252, 200))
        paste_ov(img, ov, blur=2)
    return sx, sy

def syringe(img, tip, angle_deg, size=1.0):
    """Syringe pointing to tip socket. angle = direction from barrel to tip."""
    s = int(340*size)
    ov = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov); c = s/2
    # needle to the right, tip at (c+150*size, c)
    d.line([(c+52*size, c), (c+152*size, c)], fill=(225, 235, 242, 255), width=max(2, int(4*size)))
    d.rounded_rectangle([c-96*size, c-30*size, c+54*size, c+30*size], radius=int(12*size),
                        fill=(214, 238, 248, 215), outline=(120, 160, 185, 255), width=4)
    d.rectangle([c-84*size, c-22*size, c+18*size, c+22*size], fill=(0, 200, 190, 190))
    for i in range(6):
        x = c-70*size+i*20*size
        d.line([(x, c-28*size), (x, c-14*size)], fill=(70, 100, 125, 255), width=3)
    d.rectangle([c+54*size, c-16*size, c+76*size, c+16*size], fill=(150, 175, 195, 255))
    d.line([(c-96*size, c), (c-140*size, c)], fill=(190, 208, 222, 255), width=int(10*size))
    d.rounded_rectangle([c-162*size, c-36*size, c-138*size, c+36*size], radius=int(8*size),
                        fill=(226, 238, 246, 255), outline=(120, 160, 185, 255), width=3)
    d.line([(c-96*size, c-44*size), (c-96*size, c+44*size)], fill=(226, 238, 246, 255),
           width=int(9*size))
    ov = ov.rotate(-angle_deg, resample=Image.BICUBIC, center=(c, c))
    # tip offset after rotation
    a = math.radians(angle_deg)
    off = (math.cos(a)*152*size, math.sin(a)*152*size)
    img.paste(ov, (int(tip[0]-off[0]-c), int(tip[1]-off[1]-c)), ov)
    return img

def set_room_dark(**k): return _cached(('room', tuple(sorted(k.items()))), _set_room_dark, **k)
def set_alley(**k): return _cached(('alley', tuple(sorted(k.items()))), _set_alley, **k)
def set_bio(**k): return _cached(('bio', tuple(sorted(k.items()))), _set_bio, **k)
def set_med(**k): return _cached(('med', tuple(sorted(k.items()))), _set_med, **k)
def set_bathroom(**k): return _cached(('bath', tuple(sorted(k.items()))), _set_bathroom, **k)

# ---------- shots ----------
def s01(t):
    img = set_room_dark(seed=1, lamp_x=540, lamp_y=230)
    img = wood_table(img, 1180)
    glow(img, 540, 820, 430, hx('#F6AD55'), alpha=70)
    scale = lerp(0.92, 1.16, ease(t))
    ripple = 0.35+0.65*abs(math.sin(t*math.pi*3))
    glass_water(img, 540, 470, 430, 700, ripple=ripple,
                brain_reflect=clamp(0.25+0.95*t))
    # foreground silhouette shoulders bottom corners (depth, below caption band)
    ov, d = overlay(img)
    d.ellipse([-330, 1660, 300, 2050], fill=(5, 7, 11, 235))
    d.ellipse([800, 1700, 1420, 2080], fill=(5, 7, 11, 235))
    paste_ov(img, ov, blur=14)
    img = camera(img, (540, 800), scale)
    return finish(img, seed=101)

def s02(t):
    img = set_room_dark(seed=2, lamp_x=760, lamp_y=200)
    img = wood_table(img, 1240)
    # chair
    ov, d = overlay(img)
    d.rounded_rectangle([560, 760, 930, 1330], radius=36, fill=(38, 30, 26, 255),
                        outline=(16, 12, 9, 255), width=6)
    for i in range(5):
        d.line([(600+i*76, 790), (600+i*76, 1300)], fill=(58, 46, 36, 255), width=10)
    paste_ov(img, ov)
    shadow_ellipse(img, 700, 1400, 330, 46, 170)
    tremble = math.sin(t*70)*4*clamp(t*2)
    # seated subject panik, hands gripping knees, staring at glass left
    subject(img, 715+tremble, 1415, 880, expr='panik', view=1, gaze=(-1, 0.35),
            wristL=(565, 1135), wristR=(865, 1135), handL='C', handR='C',
            ankleL=(585, 1415), ankleR=(850, 1415),
            kneeL=(560, 1160), kneeR=(875, 1160), seated=True, sweat=7, lean=-14)
    glass_water(img, 300, 880, 250, 380, ripple=0.8, brain_reflect=0.55)
    # pull-back: start zoomed on eye, end medium
    scale = lerp(2.6, 1.0, ease(clamp(t*1.12)))
    img = camera(img, (700, 640), scale)
    if t < 0.30:  # pupil darkness receding
        ov, d = overlay(img)
        r = lerp(1150, 240, ease(t/0.30))
        d.ellipse([540-r, 760-r, 540+r, 760+r], fill=(0, 0, 0, 0))
        mask = Image.new('L', (W, H), 255)
        md = ImageDraw.Draw(mask)
        md.ellipse([540-r, 760-r, 540+r, 760+r], fill=0)
        mask = mask.filter(ImageFilter.GaussianBlur(90))
        img = Image.composite(Image.new('RGB', (W, H), (0, 0, 0)), img, mask)
    return finish(img, seed=102)

def s03(t):
    img = set_bio(seed=3)
    glow(img, 540, 800, 560, hx('#3B185F'), alpha=110)
    orbit = math.sin(t*math.pi)*0.85
    infection = clamp(0.12+0.95*ease(t))
    brain(img, 540, 760, 430, infection=infection, orbit=orbit)
    # rising sparks from stem
    ov, d = overlay(img); rnd = random.Random(41)
    for i in range(40):
        x = 540+rnd.uniform(-260, 260); y = 1250-((t*900+i*67) % 900)
        r = rnd.uniform(2, 6)
        d.ellipse([x-r, y-r, x+r, y+r], fill=(255, 90, 140, int(190*clamp(1-(1250-y)/950))))
    paste_ov(img, ov, blur=2)
    # foreground nerve cables bottom (below caption)
    ov, d = overlay(img)
    for i, x0 in enumerate((180, 540, 900)):
        pts = [(x0+math.sin(k*1.2+i*2)*44, 1920-k*62) for k in range(7)]
        d.line(pts, fill=(0, 245, 212, 150), width=15, joint='curve')
        d.line(pts, fill=(190, 255, 246, 190), width=3, joint='curve')
    paste_ov(img, ov, blur=2)
    img = camera(img, (540, 800), lerp(0.94, 1.10, ease(t)))
    return finish(img, seed=103)

def s04(t):
    img = set_med(seed=4, red_glow=0.35+0.65*t)
    # silhouetted bed + figure mound left background
    ov, d = overlay(img)
    d.rounded_rectangle([40, 1080, 1040, 1240], radius=30, fill=(22, 30, 42, 255),
                        outline=(70, 92, 116, 255), width=5)
    d.ellipse([120, 990, 560, 1130], fill=(34, 46, 62, 255))   # blanket mound
    d.ellipse([150, 960, 300, 1080], fill=(52, 66, 84, 255))   # pillow/head shadow
    d.line([(90, 1240), (90, 1400)], fill=(70, 92, 116, 255), width=14)
    d.line([(990, 1240), (990, 1400)], fill=(70, 92, 116, 255), width=14)
    # IV stand right
    d.line([(950, 420), (950, 1240)], fill=(120, 145, 168, 255), width=10)
    d.rounded_rectangle([896, 450, 1004, 640], radius=26, fill=(190, 225, 240, 190),
                        outline=(220, 240, 250, 255), width=4)
    pts = [(950, 640), (930, 830), (760, 1010), (520, 1060)]
    d.line(pts, fill=(190, 225, 240, 200), width=5, joint='curve')
    paste_ov(img, ov)
    monitor(img, 540, 720, 760, 560, wave_t=t, flat=clamp((t-0.35)/0.65))
    glow(img, 540, 720, 480, hx('#00F5D4'), alpha=34)
    img = camera(img, (540, 720), lerp(0.95, 1.13, ease(t)))
    return finish(img, seed=104)

def s05(t):
    img = set_alley(seed=2)
    # subject walking right, left wrist forward (bite target)
    bob = abs(math.sin(t*math.pi*6))*10
    shadow_ellipse(img, 470, 1420, 260, 40, 170)
    wristL = (612, 1072-bob)
    subject(img, 440, 1420-bob, 920, expr='sakit' if t > 0.55 else 'netral', view=1,
            gaze=(0.6, 0.2), wristL=wristL, wristR=(300, 1080-bob),
            handL='open', handR='drop',
            ankleL=(330, 1420), ankleR=(580, 1406),
            kneeL=(390, 1180), kneeR=(520, 1170), lean=16, wound='fresh' if t > 0.6 else None)
    # dog lunging from right shadow toward wrist
    lunge = clamp((t-0.25)/0.45)
    dx = lerp(1010, 825, ease(lunge)); dy = lerp(1150, 1020, ease(lunge))
    dog(img, dx, dy, 330, flip=-1, lunge=lunge)
    if 0.55 < t < 0.8:  # impact star at wrist
        ov, d = overlay(img)
        for a in range(0, 360, 45):
            x2 = wristL[0]+math.cos(math.radians(a))*86; y2 = wristL[1]+math.sin(math.radians(a))*86
            d.line([wristL, (x2, y2)], fill=(255, 220, 150, 235), width=7)
        paste_ov(img, ov, blur=2)
        glow(img, wristL[0], wristL[1], 150, hx('#F6AD55'), alpha=90)
    img = camera(img, (540, 980), 1.04)
    return finish(img, seed=105)

def s06(t):
    img = set_room_dark(seed=6, lamp_x=300, lamp_y=190)
    # macro forearm diagonal + hand, wound fading
    ov, d = overlay(img)
    # sleeve cuff
    d.polygon([(-60, 560), (430, 760), (360, 1060), (-60, 920)], fill=hx('#1F3247')+(255,),
              outline=(13, 18, 26, 255), width=6)
    d.polygon([(330, 742), (452, 782), (392, 1046), (288, 1012)], fill=(16, 24, 36, 255))
    # forearm skin (big, textured)
    d.polygon([(400, 790), (880, 940), (860, 1190), (380, 1030)], fill=(234, 220, 205, 255),
              outline=(120, 96, 84, 255), width=5)
    d.polygon([(400, 790), (880, 940), (872, 1030), (392, 900)], fill=(246, 236, 222, 255))
    rnd = random.Random(15)
    for i in range(120):  # skin texture / fine hair
        x, y = rnd.uniform(430, 850), rnd.uniform(830, 1150)
        d.line([(x, y), (x+rnd.uniform(6, 18), y+rnd.uniform(-3, 3))],
               fill=(190, 165, 148, 130), width=2)
    for i in range(7):  # veins
        y0 = 860+i*44
        pts = [(430+k*58, y0+math.sin(k*1.4+i)*16+k*9) for k in range(8)]
        d.line(pts, fill=(130, 150, 185, 110), width=5, joint='curve')
    paste_ov(img, ov, blur=1)
    # hand at right end, fingers relaxed simplified
    ov, d = overlay(img)
    d.ellipse([800, 920, 1060, 1210], fill=(234, 220, 205, 255), outline=(120, 96, 84, 255), width=5)
    for i in range(4):  # grouped relaxed fingers
        fx = 884+i*46
        limb(d, (fx, 1150), (fx+16, 1262), (fx+2, 1352-(i%2)*26), 30,
             color=(234, 220, 205, 255))
        d.line([(fx+24, 1160), (fx+26, 1320)], fill=(170, 142, 128, 255), width=4)
    limb(d, (836, 1064), (772, 1176), (812, 1272), 34, color=(234, 220, 205, 255))  # thumb
    paste_ov(img, ov, blur=1)
    # two puncture dots fading with t (time-lapse healing)
    fade = clamp(1-t*0.82)
    ov, d = overlay(img)
    for dx in (-46, 46):
        r = lerp(13, 34, fade)
        d.ellipse([640+dx-r, 985-r, 640+dx+r, 985+r],
                  fill=hx('#9E1B24')+(int(min(255,120+200*fade)),))
        d.ellipse([640+dx-r*1.9, 985-r*1.9, 640+dx+r*1.9, 985+r*1.9],
                  fill=(190, 70, 70, int(70*fade)))
    if t > 0.55:  # healed faint line
        d.line([(575, 1005), (710, 975)], fill=(196, 170, 160, int(220*clamp((t-0.55)/0.4))),
               width=6)
    paste_ov(img, ov, blur=2)
    # day-night light sweep
    sweep = math.sin(t*math.pi*4)
    glow(img, 300 if sweep > 0 else 820, 300, 460,
         hx('#FBD38D') if sweep > 0 else hx('#7FB2E8'), alpha=62)
    label(img, 540, 330, 'MINGGU KE-1  →  MINGGU KE-4', sz=36, bg=(10, 16, 26))
    img = camera(img, (620, 980), lerp(0.96, 1.12, ease(t)))
    return finish(img, seed=106)

def s07(t):
    img = set_bio(seed=7)
    # skin layers top: epidermis band with pores/hair
    ov, d = overlay(img)
    for i, (y0, col) in enumerate([(0, (238, 214, 192)), (120, (226, 186, 160)),
                                   (240, (206, 150, 128)), (360, (170, 104, 96))]):
        pts = [(x, y0+118+math.sin(x*0.012+i*2)*22) for x in range(-40, W+41, 40)]
        d.polygon([(-40, y0)]+pts+[(W+40, y0)], fill=col+(255,))
    rnd = random.Random(19)
    for i in range(60):
        x, y = rnd.uniform(0, W), rnd.uniform(10, 430)
        d.ellipse([x-5, y-5, x+5, y+5], fill=(150, 104, 88, 160))
    for i in range(14):  # hairs piercing
        x = rnd.uniform(40, W-40)
        pts = [(x+k*7, -10+k*38) for k in range(9)]
        d.line(pts, fill=(40, 30, 26, 255), width=7, joint='curve')
    # collagen fibres below
    for i in range(30):
        x, y = rnd.uniform(-80, W), rnd.uniform(520, 1400)
        pts = [(x+k*44, y+math.sin(k*1.5+i)*30) for k in range(8)]
        d.line(pts, fill=rnd.choice([(196, 140, 130, 130), (150, 110, 150, 120),
                                     (220, 180, 160, 110)]), width=int(rnd.uniform(6, 15)),
               joint='curve')
    paste_ov(img, ov, blur=2)
    glow(img, 540, 950, 430, hx('#FF2A6D'), alpha=66)
    virus(img, 540, 950, 460, angle=-18+math.sin(t*6)*7, pulse=t)
    # small companion viruses dim
    virus(img, 205, 1240, 170, angle=24, pulse=t+0.4, alpha=190, glow_amt=34)
    virus(img, 880, 660, 140, angle=-42, pulse=t+0.7, alpha=170, glow_amt=26)
    label(img, 540, 560, 'MODE SILUMAN', sz=38, color=(255, 170, 200), bg=(24, 8, 34))
    img = camera(img, (540, 920), lerp(0.95, 1.12, ease(t)))
    return finish(img, seed=107)

def nerve_track(img, x, y0, y1, t, virus_y=None, shield_y=None, width=54):
    """Cyan axon highway vertical with nodes + electric pulses."""
    ov, d = overlay(img)
    # outer sheath
    d.rounded_rectangle([x-width, y0, x+width, y1], radius=width, fill=(8, 60, 70, 235),
                        outline=(0, 245, 212, 200), width=5)
    d.rounded_rectangle([x-width*0.55, y0+8, x+width*0.55, y1-8], radius=max(2,int(width*0.4)),
                        fill=(10, 110, 125, 220))
    # myelin segments
    y = y0+70
    while y < y1-40:
        d.arc([x-width, y-34, x+width, y+34], start=0, end=180, fill=(140, 255, 240, 170), width=6)
        y += 118
    # travelling pulses
    for i in range(7):
        py = y0 + ((t*1300 + i*230) % max(1, (y1-y0)))
        d.ellipse([x-13, py-13, x+13, py+13], fill=(210, 255, 248, 240))
    paste_ov(img, ov, blur=1)
    glow(img, x, (y0+y1)/2, width*3.4, hx('#00F5D4'), alpha=36)
    if shield_y is not None:
        ov, d = overlay(img)
        for i in range(4):
            rr = 120+i*54
            d.arc([x-rr, shield_y-rr*0.62, x+rr, shield_y+rr*0.62], start=180, end=360,
                  fill=(255, 209, 102, 235-i*44), width=13-i*2)
            d.arc([x-rr, shield_y-rr*0.62, x+rr, shield_y+rr*0.62], start=180, end=360,
                  fill=(0, 245, 212, 170-i*32), width=5)
        paste_ov(img, ov, blur=2)
        glow(img, x, shield_y, 300, hx('#FFD166'), alpha=90)
    if virus_y is not None:
        virus(img, x, virus_y, 230, angle=90, pulse=t)
    return img

def s08(t):
    img = set_bio(seed=8)
    # left: blood vessel with immune patrol
    ov, d = overlay(img)
    d.rounded_rectangle([96, 190, 400, 1400], radius=150, fill=hx('#5E1224')+(255,),
                        outline=(150, 44, 66, 255), width=7)
    d.rounded_rectangle([150, 220, 250, 1370], radius=50, fill=(196, 60, 84, 120))
    rnd = random.Random(27)
    for i in range(46):  # red blood cells
        x, y = rnd.uniform(140, 360), rnd.uniform(250, 1350)
        r = rnd.uniform(20, 38)
        d.ellipse([x-r, y-r*0.72, x+r, y+r*0.72], fill=(178, 40, 58, 235),
                  outline=(120, 22, 40, 255), width=3)
        d.ellipse([x-r*0.4, y-r*0.28, x+r*0.4, y+r*0.28], fill=(140, 28, 46, 255))
    paste_ov(img, ov, blur=1)
    for i, (ix, iy, ir) in enumerate([(248, 520, 86), (230, 900, 72), (262, 1220, 62)]):
        immune_cell(img, ix+math.sin(t*5+i*2)*16, iy+math.cos(t*4+i)*22, ir, seed=30+i)
    label(img, 248, 300, 'DARAH', sz=34, color=(255, 190, 200), bg=(40, 6, 16))
    # right: nerve highway, virus climbing, brain silhouette top
    brain(img, 800, 330, 205, infection=0.06)
    vy = lerp(1290, 640, ease(t))
    nerve_track(img, 800, 470, 1400, t, virus_y=vy)
    label(img, 800, 1352, 'SARAF', sz=34, color=(170, 255, 242), bg=(4, 34, 38))
    # stealth dashed path avoiding vessel
    ov, d = overlay(img)
    for i in range(12):
        tt = i/11
        x = lerp(430, 800, tt); y = 1330-math.sin(tt*math.pi)*190-tt*60
        if i % 2 == 0:
            d.ellipse([x-8, y-8, x+8, y+8], fill=(255, 120, 170, 200))
    paste_ov(img, ov, blur=1)
    label(img, 540, 150, '2 cm / HARI', sz=38, color=(255, 225, 160), bg=(16, 12, 34))
    return finish(img, seed=108)

def s09(t):
    img = set_room_dark(seed=9, lamp_x=820, lamp_y=180)
    # desk + laptop, subject working normal (top plane)
    ov, d = overlay(img)
    d.rectangle([90, 1010, 990, 1062], fill=(52, 38, 26, 255), outline=(20, 14, 9, 255), width=4)
    d.rectangle([130, 1062, 176, 1330], fill=(38, 28, 20, 255))
    d.rectangle([904, 1062, 950, 1330], fill=(38, 28, 20, 255))
    # laptop
    d.rounded_rectangle([600, 760, 920, 1010], radius=14, fill=(24, 32, 44, 255),
                        outline=(110, 135, 160, 255), width=5)
    d.rounded_rectangle([622, 782, 898, 988], radius=10, fill=(52, 92, 120, 255))
    for i in range(6):
        y = 816+i*30
        d.rounded_rectangle([646, y, 646+150+((i*67) % 90), y+15], radius=7,
                            fill=(190, 225, 245, 220))
    d.polygon([(580, 1010), (940, 1010), (972, 1046), (548, 1046)], fill=(40, 52, 68, 255))
    # mug + papers + plant
    d.rounded_rectangle([452, 936, 536, 1010], radius=12, fill=(178, 60, 52, 255))
    d.arc([520, 948, 576, 1000], start=-80, end=80, fill=(178, 60, 52, 255), width=11)
    for i in range(3):
        d.polygon([(150+i*16, 962-i*8), (400+i*16, 946-i*8), (410+i*16, 1010), (160+i*16, 1010)],
                  fill=(226, 228, 222, 255), outline=(150, 152, 148, 255), width=2)
    d.polygon([(948, 1010), (1024, 1010), (1012, 936), (960, 936)], fill=(150, 84, 54, 255))
    for a in range(-60, 71, 24):
        x2 = 986+math.sin(math.radians(a))*86; y2 = 936-math.cos(math.radians(a))*120
        d.line([(986, 940), (x2, y2)], fill=(52, 130, 84, 255), width=9)
        d.ellipse([x2-20, y2-13, x2+20, y2+13], fill=(66, 158, 100, 255))
    paste_ov(img, ov)
    shadow_ellipse(img, 400, 1340, 270, 40, 160)
    subject(img, 395, 1345, 860, expr='netral', view=1, gaze=(0.8, 0.25),
            wristL=(585, 1000), wristR=(700, 1005), handL='open', handR='open',
            ankleL=(300, 1345), ankleR=(520, 1345), kneeL=(330, 1140), kneeR=(545, 1135),
            seated=True, wound='healed')
    # bottom plane: nerve track at right edge + month markers (below caption band)
    nerve_track(img, 950, 1120, 1900, t, virus_y=lerp(1780, 1500, ease(t)), width=40)
    for i, m in enumerate(['BULAN 1', 'BULAN 2', 'BULAN 3']):
        y = 1835-i*0  # single row under caption zone
        label(img, 215+i*255, 1805, m, sz=34,
              color=(255, 225, 160) if i == int(clamp(t*2.99)) else (170, 185, 200),
              bg=(12, 14, 30))
    ov, d = overlay(img)
    d.line([(110, 1862), (760, 1862)], fill=(120, 150, 180, 200), width=6)
    px = lerp(140, 730, ease(t))
    d.ellipse([px-17, 1845, px+17, 1879], fill=(255, 42, 109, 255))
    paste_ov(img, ov)
    label(img, 540, 300, 'TANPA GEJALA', sz=38, bg=(10, 16, 26))
    return finish(img, seed=109)

def s10(t):
    img = set_bio(seed=10)
    brain(img, 540, 640, 420, infection=clamp(0.25+0.75*ease(t)))
    # nerve highway entering stem from below
    nerve_track(img, 540, 1050, 1900, t, width=58)
    # virus wave impacting stem
    impact = clamp(t*1.4)
    for i in range(7):
        a = math.radians(-70+i*24)
        dist = lerp(430, 150, ease(impact)) + (i % 3)*44
        x = 540+math.cos(a)*dist; y = 1010+math.sin(a)*dist*0.72
        virus(img, x, y, 165-(i % 3)*26, angle=math.degrees(a)+180, pulse=t+i*0.2,
              glow_amt=52)
    # electric arcs
    ov, d = overlay(img); rnd = random.Random(53)
    for i in range(12):
        x, y = 540, 1010
        pts = [(x, y)]
        ang = rnd.uniform(0, math.pi*2)
        for k in range(5):
            x += math.cos(ang)*rnd.uniform(50, 110); y += math.sin(ang)*rnd.uniform(36, 84)-26
            pts.append((x, y)); ang += rnd.uniform(-0.7, 0.7)
        d.line(pts, fill=(255, 120, 190, int(210*impact)), width=5, joint='curve')
        d.line(pts, fill=(255, 235, 245, int(200*impact)), width=2, joint='curve')
    paste_ov(img, ov, blur=2)
    glow(img, 540, 1010, 340, hx('#FF2A6D'), alpha=int(120*impact))
    label(img, 540, 1385, 'BATANG OTAK DITEMBUS', sz=36, color=(255, 190, 215),
          bg=(30, 6, 26))
    img = camera(img, (540, 800), lerp(0.94, 1.12, ease(t)))
    return finish(img, seed=110)

def s11(t):
    img = set_bathroom(seed=5)
    # mirror with steamed reflection
    ov, d = overlay(img)
    d.rounded_rectangle([250, 250, 900, 1080], radius=34, fill=(96, 138, 140, 255),
                        outline=(52, 84, 84, 255), width=12)
    d.rounded_rectangle([278, 278, 872, 1052], radius=26, fill=(126, 168, 168, 255))
    paste_ov(img, ov)
    # reflection subject (pale, fever) inside mirror, clipped approx
    refl = Image.new('RGB', (W, H), (126, 168, 168))
    subject(refl, 590, 1240, 820, expr='sakit', view=0, gaze=(0, 0.2),
            wristR=(688, 478), handR='open',           # hand on forehead
            wristL=(430, 1010), handL='C', sweat=9, wound='healed')
    # electric spark at healed wrist in reflection
    ov, d = overlay(refl)
    for a in range(0, 360, 60):
        x2 = 430+math.cos(math.radians(a))*64; y2 = 1010+math.sin(math.radians(a))*64
        d.line([(430, 1010), (x2, y2)], fill=(190, 140, 255, 240), width=5)
    paste_ov(refl, ov, blur=1)
    glow(refl, 430, 1010, 130, hx('#9B5CFF'), alpha=95)
    refl = refl.filter(ImageFilter.GaussianBlur(1.6))
    mask = Image.new('L', (W, H), 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle([278, 278, 872, 1052], radius=26, fill=255)
    img = Image.composite(refl, img, mask)
    # steam wipe streaks + droplets on mirror
    ov, d = overlay(img); rnd = random.Random(61)
    for i in range(26):
        x, y = rnd.uniform(300, 850), rnd.uniform(300, 1030)
        d.ellipse([x-46, y-70, x+46, y+70], fill=(225, 245, 242, 34))
    for i in range(90):
        x, y = rnd.uniform(290, 860), rnd.uniform(290, 1040)
        r = rnd.uniform(2, 6)
        d.ellipse([x-r, y-r*1.5, x+r, y+r*1.5], fill=(235, 250, 248, 170))
    # sink + faucet silhouette bottom of mirror
    d.polygon([(210, 1210), (940, 1210), (860, 1360), (290, 1360)], fill=(214, 228, 228, 255),
              outline=(120, 150, 150, 255), width=5)
    d.ellipse([430, 1236, 720, 1310], fill=(168, 196, 196, 255))
    d.rectangle([548, 1100, 602, 1230], fill=(150, 175, 180, 255))
    d.rounded_rectangle([548, 1084, 690, 1130], radius=18, fill=(170, 196, 200, 255))
    paste_ov(img, ov, blur=1)
    # OTS back of head + shoulder foreground left (focal, above caption)
    subject(img, 235, 1620, 980, expr='netral', back=True,
            wristL=(120, 1330), wristR=(430, 1300), handL='drop', handR='open',
            ankleL=(150, 1620), ankleR=(330, 1620))
    img = camera(img, (560, 760), lerp(0.96, 1.09, ease(t)))
    return finish(img, seed=111)

def s12(t):
    img = set_room_dark(seed=12, lamp_x=880, lamp_y=210)
    # sofa
    ov, d = overlay(img)
    d.rounded_rectangle([70, 820, 1010, 1300], radius=44, fill=(44, 52, 68, 255),
                        outline=(18, 24, 34, 255), width=6)
    d.rounded_rectangle([70, 820, 1010, 1010], radius=44, fill=(56, 66, 86, 255))
    for x in (380, 690):
        d.line([(x, 840), (x, 1280)], fill=(30, 38, 52, 255), width=7)
    d.rounded_rectangle([46, 960, 210, 1300], radius=36, fill=(50, 60, 78, 255),
                        outline=(18, 24, 34, 255), width=5)
    d.rounded_rectangle([870, 960, 1034, 1300], radius=36, fill=(50, 60, 78, 255),
                        outline=(18, 24, 34, 255), width=5)
    paste_ov(img, ov)
    # lying subject: head left on pillow, blanket body
    ov, d = overlay(img)
    d.rounded_rectangle([120, 880, 430, 1040], radius=40, fill=(226, 228, 224, 255),
                        outline=(160, 164, 160, 255), width=4)
    # blanket with woven folds
    d.polygon([(330, 1030), (960, 980), (980, 1280), (320, 1300)], fill=(74, 44, 58, 255),
              outline=(36, 20, 30, 255), width=5)
    rnd = random.Random(67)
    for i in range(16):
        x = 360+i*38
        pts = [(x+math.sin(k*1.6+i)*14, 1010+k*36) for k in range(8)]
        d.line(pts, fill=(104, 64, 82, 200), width=9, joint='curve')
    for i in range(60):
        x, y = rnd.uniform(350, 950), rnd.uniform(1000, 1270)
        d.line([(x, y), (x+26, y)], fill=(140, 96, 112, 120), width=3)
    paste_ov(img, ov, blur=1)
    ov, d = overlay(img)
    head(d, 300, 950, 250, 'sakit', gaze=(0.2, -0.3), sweat=6)
    paste_ov(img, ov)
    # x-ray brain glow above head (dissolve-push reveal)
    glow(img, 262, 752, 280, hx('#FF2A6D'), alpha=int(40+80*t))
    brain(img, 262, 745, 128, infection=clamp(0.35+0.65*t), alpha=int(120+120*t))
    # side table: flu meds + thermometer + tissue
    ov, d = overlay(img)
    d.rectangle([760, 1300, 1020, 1340], fill=(52, 38, 26, 255))
    d.rectangle([790, 1340, 824, 1450], fill=(38, 28, 20, 255))
    d.rectangle([956, 1340, 990, 1450], fill=(38, 28, 20, 255))
    d.rounded_rectangle([800, 1170, 884, 1300], radius=10, fill=(240, 240, 238, 255),
                        outline=(150, 152, 150, 255), width=3)
    d.rectangle([800, 1210, 884, 1252], fill=(56, 150, 190, 255))
    d.text((842, 1231), 'FLU', font=font(30), fill=(255, 255, 255, 255), anchor='mm')
    d.rounded_rectangle([906, 1206, 958, 1300], radius=12, fill=(246, 173, 85, 255),
                        outline=(150, 100, 44, 255), width=3)
    d.rectangle([918, 1180, 946, 1210], fill=(240, 240, 238, 255))
    # thermometer leaning
    d.line([(700, 1300), (790, 1160)], fill=(230, 242, 248, 255), width=13)
    d.line([(700, 1300), (758, 1210)], fill=(230, 60, 70, 255), width=6)
    d.ellipse([684, 1286, 720, 1322], fill=(230, 60, 70, 255))
    paste_ov(img, ov)
    label(img, 540, 430, '“NANTI JUGA SEMBUH…”', sz=38, bg=(10, 16, 26))
    img = camera(img, (470, 950), lerp(0.96, 1.10, ease(t)))
    return finish(img, seed=112)

def s13(t):
    img = set_room_dark(seed=13, lamp_x=300, lamp_y=200)
    img = wood_table(img, 1300)
    # subject seated, throat spasm, glass falling (peak t~0.7)
    spasm = clamp((t-0.3)/0.4)
    tremble = math.sin(t*80)*5*spasm
    subject(img, 430+tremble, 1420, 900, expr='kejang' if t > 0.35 else 'panik',
            view=1, gaze=(0.7, 0.3),
            wristR=(690, lerp(980, 1120, spasm)), handR='open',
            wristL=(300, 1140), handL='drop',
            ankleL=(320, 1420), ankleR=(560, 1420),
            kneeL=(315, 1170), kneeR=(575, 1165), seated=True, sweat=8,
            lean=int(lerp(6, -20, spasm)))
    # throat tension lines
    if spasm > 0.2:
        ov, d = overlay(img)
        for i in range(3):
            y = 800+i*34
            d.arc([470, y-26, 600, y+26], start=300, end=60,
                  fill=(255, 110, 130, int(220*spasm)), width=6)
        paste_ov(img, ov, blur=1)
    # falling glass + water arc + shards
    gy = lerp(900, 1330, ease(clamp((t-0.35)/0.5)))
    gx = lerp(720, 800, ease(clamp((t-0.35)/0.5)))
    if t < 0.85:
        glass_water(img, gx, gy-190, 210, 320, ripple=1.0, brain_reflect=0.3)
        ov, d = overlay(img); rnd = random.Random(71)
        for i in range(26):
            x = gx+rnd.uniform(-170, 170); y = gy-rnd.uniform(0, 300)
            r = rnd.uniform(3, 10)
            d.ellipse([x-r, y-r*1.5, x+r, y+r*1.5], fill=(190, 230, 250, 210))
        paste_ov(img, ov, blur=1)
    ov, d = overlay(img); rnd = random.Random(73)
    for i in range(16):  # shards on table/floor edge
        x, y = 800+rnd.uniform(-220, 220), 1360+rnd.uniform(-16, 60)
        s = rnd.uniform(18, 52)
        d.polygon([(x, y), (x+s, y+8), (x+s*0.4, y-16)], fill=(190, 228, 244, 200),
                  outline=(240, 250, 255, 255), width=2)
    d.ellipse([600, 1346, 1010, 1406], fill=(120, 190, 225, 80))  # spilled water
    paste_ov(img, ov, blur=1)
    # fading heartbeat line top-right
    ov, d = overlay(img)
    pts = []
    for i in range(61):
        tt = i/60; x = 620+tt*400
        env = clamp(1.2-tt*1.6*t)
        y = 420 + (math.sin(tt*40)*36 if i % 9 else -64)*env
        pts.append((x, y))
    d.line(pts, fill=(0, 245, 170, 220), width=5, joint='curve')
    paste_ov(img, ov, blur=1)
    glow(img, 540, 900, 520, hx('#FF2A6D'), alpha=int(30+55*spasm))
    return finish(img, seed=113)

def s14(t):
    img = vgrad(W, H, hx('#05070F'), hx('#020308'), mid=hx('#0A1020'))
    ov, d = overlay(img); rnd = random.Random(79)
    for i in range(260):  # stars
        x, y = rnd.uniform(0, W), rnd.uniform(0, 1450)
        r = rnd.uniform(1, 3)
        d.ellipse([x-r, y-r, x+r, y+r], fill=(220, 232, 248, int(rnd.uniform(70, 220))))
    paste_ov(img, ov)
    cx, cy, R = 540, 800, 400
    glow(img, cx, cy, 560, hx('#2A4A7A'), alpha=80)
    ov, d = overlay(img)
    d.ellipse([cx-R, cy-R, cx+R, cy+R], fill=(16, 24, 38, 255),
              outline=(96, 140, 190, 255), width=5)
    # latitude/longitude
    for i in range(-3, 4):
        ry = R*math.cos(i*0.42); yy = cy+i*R*0.27
        d.ellipse([cx-ry, yy-ry*0.24, cx+ry, yy+ry*0.24], outline=(70, 105, 150, 130), width=3)
        rx = R*math.cos(i*0.42)
        d.ellipse([cx-rx, cy-R, cx+rx, cy+R], outline=(70, 105, 150, 110), width=3)
    # continent blobs (stylised, dark teal-grey)
    continents = [(-210, -190, 150, 105), (-150, 60, 105, 150), (30, -210, 190, 95),
                  (90, -40, 130, 165), (265, 130, 110, 80), (-40, -300, 90, 55),
                  (185, -120, 95, 80), (215, 30, 70, 95), (-285, -60, 70, 90)]
    for dx, dy, rw, rh in continents:
        for k in range(9):
            a = k/9*math.pi*2
            x = cx+dx+math.cos(a)*rw*0.45; y = cy+dy+math.sin(a)*rh*0.45
            d.ellipse([x-rw*0.42, y-rh*0.42, x+rw*0.42, y+rh*0.42], fill=(44, 72, 78, 255))
    # terminator shading
    d.ellipse([cx+R*0.18, cy-R, cx+R*1.45, cy+R], fill=(0, 0, 0, 72))
    d.arc([cx-R, cy-R, cx+R, cy+R], start=120, end=250, fill=(170, 215, 250, 220), width=7)
    paste_ov(img, ov, blur=1)
    # red death dots igniting in sequence
    ov, d = overlay(img); rnd = random.Random(83)
    n = int(10+150*ease(t))
    for i in range(n):
        dx, dy, rw, rh = rnd.choice(continents)
        x = cx+dx+rnd.uniform(-rw, rw)*0.72; y = cy+dy+rnd.uniform(-rh, rh)*0.72
        if (x-cx)**2+(y-cy)**2 > (R-14)**2: continue
        r = rnd.uniform(4, 10)
        d.ellipse([x-r*2.2, y-r*2.2, x+r*2.2, y+r*2.2], fill=(255, 70, 60, 70))
        d.ellipse([x-r, y-r, x+r, y+r], fill=(255, 96, 72, 255))
    paste_ov(img, ov, blur=1)
    glow(img, cx, cy, 470, hx('#FF463C'), alpha=int(26+54*t))
    label(img, 540, 300, '59.000 NYAWA / TAHUN', sz=44, color=(255, 205, 190),
          bg=(26, 8, 10))
    label(img, 540, 1350, '1 ORANG TIAP 9 MENIT', sz=38, color=(255, 225, 200),
          bg=(26, 8, 10))
    img = camera(img, (540, 800), lerp(0.96, 1.07, ease(t)))
    return finish(img, seed=114)

def s15(t):
    img = set_alley(seed=15)
    # rewind streaks gold-cyan horizontal
    ov, d = overlay(img); rnd = random.Random(89)
    for i in range(70):
        y = rnd.uniform(120, 1420); x = rnd.uniform(-200, W)
        ln = rnd.uniform(120, 420)
        col = rnd.choice([(255, 209, 102), (0, 245, 212), (255, 240, 200)])
        d.line([(x, y), (x+ln, y)], fill=col+(int(rnd.uniform(50, 170)),),
               width=int(rnd.uniform(3, 9)))
    paste_ov(img, ov, blur=3)
    # subject sprinting toward light/faucet glow right
    bob = abs(math.sin(t*math.pi*8))*16
    shadow_ellipse(img, 480, 1425, 280, 42, 170)
    subject(img, 470, 1425-bob, 930, expr='sigap', view=1, gaze=(1, 0),
            wristL=(660, 1040-bob), wristR=(300, 1120-bob),
            handL='open', handR='drop',
            ankleL=(250, 1380), ankleR=(660, 1425),
            kneeL=(380, 1200), kneeR=(590, 1160), lean=30, wound='fresh')
    # dog frozen behind in shadow left
    dog(img, 150, 1180, 250, flip=1, lunge=0.15)
    glow(img, 950, 900, 330, hx('#FFD166'), alpha=95)
    # faucet silhouette in light right
    faucet(img, 800, 760, scale=0.85, flow=0.9, t=t)
    label(img, 540, 300, 'SEBELUM GEJALA MUNCUL', sz=38, color=(255, 238, 190),
          bg=(14, 18, 30))
    return finish(img, seed=115)

def s16(t):
    img = set_alley(seed=16)
    # big sink basin foreground
    ov, d = overlay(img)
    d.polygon([(60, 1180), (1020, 1180), (920, 1420), (160, 1420)], fill=(196, 214, 222, 255),
              outline=(110, 135, 150, 255), width=6)
    d.ellipse([260, 1210, 820, 1330], fill=(150, 190, 210, 255))
    d.ellipse([470, 1252, 610, 1306], fill=(90, 120, 140, 255))
    paste_ov(img, ov)
    sx, sy = faucet(img, 390, 560, scale=1.15, flow=1.0, t=t)
    # subject arms from left under stream, hands socketed at stream
    subject(img, 215, 1450, 900, expr='sigap', view=1, gaze=(0.9, 0.4),
            wristL=(545, 1085), wristR=(610, 1145), handL='open', handR='C',
            ankleL=(130, 1450), ankleR=(320, 1450), lean=18, wound='fresh')
    # foam mound over hands
    ov, d = overlay(img); rnd = random.Random(97)
    for i in range(90):
        x = 575+rnd.uniform(-150, 150); y = 1115+rnd.uniform(-70, 80)
        r = rnd.uniform(14, 44)
        d.ellipse([x-r, y-r*0.8, x+r, y+r*0.8], fill=(248, 252, 255, int(rnd.uniform(170, 255))),
                  outline=(190, 220, 238, 200), width=2)
    for i in range(40):
        x = 575+rnd.uniform(-190, 190); y = 1115+rnd.uniform(-120, 30)
        r = rnd.uniform(4, 13)
        d.ellipse([x-r, y-r, x+r, y+r], outline=(225, 246, 255, 220), width=3)
    paste_ov(img, ov, blur=1)
    # soap bottle on sink edge
    ov, d = overlay(img)
    d.rounded_rectangle([856, 1010, 958, 1180], radius=18, fill=(0, 180, 190, 255),
                        outline=(10, 70, 80, 255), width=4)
    d.rectangle([892, 962, 922, 1012], fill=(226, 238, 246, 255))
    d.line([(907, 962), (962, 962)], fill=(226, 238, 246, 255), width=13)
    d.rounded_rectangle([872, 1060, 942, 1130], radius=10, fill=(255, 255, 255, 255))
    d.text((907, 1095), 'SABUN', font=font(24), fill=(10, 90, 100, 255), anchor='mm')
    paste_ov(img, ov)
    # macro inset bubble: soap dissolving virus envelope (right, above caption)
    ov, d = overlay(img)
    d.ellipse([640, 300, 1030, 690], fill=(16, 10, 34, 235), outline=(0, 245, 212, 255), width=6)
    paste_ov(img, ov, blur=1)
    dissolve = clamp(t*1.3)
    virus(img, 835, 495, 250, angle=-24, pulse=t, alpha=int(255-110*dissolve))
    ov, d = overlay(img); rnd = random.Random(101)
    for i in range(int(8+16*dissolve)):  # soap molecules attacking
        a = rnd.uniform(0, math.pi*2); dist = rnd.uniform(70, 165)
        x, y = 835+math.cos(a)*dist, 495+math.sin(a)*dist*0.8
        d.ellipse([x-13, y-13, x+13, y+13], fill=(0, 245, 212, 235))
        d.line([(x, y), (x+math.cos(a)*30, y+math.sin(a)*24)], fill=(255, 209, 102, 255), width=6)
        d.ellipse([x+math.cos(a)*30-8, y+math.sin(a)*24-8, x+math.cos(a)*30+8,
                   y+math.sin(a)*24+8], fill=(255, 209, 102, 255))
    if dissolve > 0.4:  # envelope fragments
        for i in range(12):
            x, y = 835+rnd.uniform(-150, 150), 495+rnd.uniform(-110, 110)
            d.polygon([(x, y), (x+30, y+10), (x+12, y+26)], fill=(123, 79, 166, 220))
    paste_ov(img, ov, blur=1)
    label(img, 300, 300, '15:00', sz=64, color=(190, 255, 246), bg=(8, 26, 34))
    label(img, 300, 392, 'AIR + SABUN', sz=34, bg=(8, 26, 34))
    return finish(img, seed=116)

def s17(t):
    img = set_med(seed=17)
    # subject seated left, arm extended; medic right injecting (syringe socket)
    ov, d = overlay(img)
    d.rounded_rectangle([120, 980, 520, 1330], radius=34, fill=(44, 58, 76, 255),
                        outline=(18, 26, 38, 255), width=5)
    paste_ov(img, ov)
    shadow_ellipse(img, 540, 1425, 420, 44, 165)
    subject(img, 340, 1425, 880, expr='lega', view=1, gaze=(0.7, 0.2),
            wristL=(610, 1020), wristR=(430, 1160), handL='open', handR='drop',
            ankleL=(240, 1425), ankleR=(470, 1425),
            kneeL=(260, 1190), kneeR=(490, 1185), seated=True, wound='healed')
    medic(img, 820, 1425, 900, view=1, gaze=(-0.8, 0.35),
          wristR=(668, 952), wristL=(700, 1085), handR='C', handL='open',
          elbowR=(860, 1120), elbowL=(760, 1210))
    # syringe tip socketed on subject upper arm
    syringe(img, (508, 938), angle_deg=174, size=1.05)
    glow(img, 508, 938, 130, hx('#00F5D4'), alpha=70)
    # antibody shield inset bottom strip above caption: nerve + shield vs virus
    ov, d = overlay(img)
    d.rounded_rectangle([70, 1170, 1010, 1420], radius=28, fill=(10, 8, 28, 225),
                        outline=(0, 245, 212, 220), width=5)
    paste_ov(img, ov, blur=1)
    # horizontal nerve inside inset
    ov, d = overlay(img)
    d.rounded_rectangle([110, 1262, 970, 1338], radius=38, fill=(8, 60, 70, 255),
                        outline=(0, 245, 212, 220), width=4)
    for x in range(170, 960, 92):
        d.arc([x-38, 1262, x+38, 1338], start=90, end=270, fill=(140, 255, 240, 170), width=5)
    # shield arcs facing virus (left), brain gate right
    for i in range(3):
        rr = 78+i*36
        d.arc([560-rr, 1300-rr, 560+rr, 1300+rr], start=105, end=255,
              fill=(255, 209, 102, 240-i*55), width=11-i*2)
    paste_ov(img, ov, blur=1)
    virus(img, 330, 1300, 185, angle=0, pulse=t)
    brain(img, 905, 1285, 105, infection=0.05)
    label(img, 540, 1218, 'PERISAI ANTIBODI', sz=32, color=(255, 232, 170),
          bg=(16, 12, 34))
    label(img, 540, 330, 'VAR + SAR', sz=42, color=(190, 255, 246), bg=(10, 26, 38))
    return finish(img, seed=117)

def s18(t):
    # morning doorway
    img = vgrad(W, H, hx('#F7C98B'), hx('#8A5A44'), mid=hx('#FBD38D'))
    ov, d = overlay(img)
    # sun + rays
    d.ellipse([640, 180, 920, 460], fill=(255, 244, 205, 255))
    for a in range(0, 360, 30):
        x1 = 780+math.cos(math.radians(a))*170; y1 = 320+math.sin(math.radians(a))*170
        x2 = 780+math.cos(math.radians(a))*300; y2 = 320+math.sin(math.radians(a))*300
        d.line([(x1, y1), (x2, y2)], fill=(255, 230, 170, 150), width=13)
    # building facade sides framing doorway
    d.rectangle([0, 0, 300, 1450], fill=(52, 62, 78, 255))
    d.rectangle([780, 0, W, 1450], fill=(58, 68, 84, 255))
    for bx in (0, 780):
        for wy in range(140, 1250, 240):
            d.rounded_rectangle([bx+52, wy, bx+248, wy+160], radius=12,
                                fill=(255, 214, 150, 235), outline=(30, 38, 50, 255), width=6)
            d.line([(bx+150, wy), (bx+150, wy+160)], fill=(30, 38, 50, 255), width=5)
    # open door panels
    d.polygon([(300, 420), (430, 500), (430, 1450), (300, 1450)], fill=(25, 77, 84, 255),
              outline=(12, 40, 44, 255), width=6)
    d.polygon([(780, 420), (660, 500), (660, 1450), (780, 1450)], fill=(25, 77, 84, 255),
              outline=(12, 40, 44, 255), width=6)
    for px in (330, 700):
        d.rounded_rectangle([px, 620, px+72, 900], radius=10, fill=(170, 220, 228, 200))
    # sign cross above door
    d.rounded_rectangle([430, 250, 650, 390], radius=18, fill=(240, 248, 250, 255),
                        outline=(25, 77, 84, 255), width=6)
    d.rectangle([518, 278, 562, 362], fill=(0, 170, 160, 255))
    d.rectangle([476, 298, 604, 342], fill=(0, 170, 160, 255))
    # steps + path
    d.polygon([(300, 1450), (780, 1450), (940, 1920), (140, 1920)], fill=(214, 178, 140, 255))
    for i, y in enumerate((1500, 1620, 1760)):
        d.line([(300-i*36, y), (780+i*36, y)], fill=(160, 124, 92, 255), width=7)
    # trees / bushes sides
    rnd = random.Random(103)
    for bx in (90, 990):
        for i in range(22):
            x, y = bx+rnd.uniform(-80, 80), 1250+rnd.uniform(-130, 130)
            r = rnd.uniform(38, 86)
            d.ellipse([x-r, y-r, x+r, y+r],
                      fill=rnd.choice([(52, 120, 74, 255), (72, 148, 88, 255),
                                       (40, 100, 62, 255)]))
    paste_ov(img, ov, blur=1)
    glow(img, 540, 800, 520, hx('#FBD38D'), alpha=80)
    # subject walking out toward camera, plaster on wrist, relieved
    bob = abs(math.sin(t*math.pi*6))*12
    shadow_ellipse(img, 540, 1445, 270, 42, 150)
    subject(img, 540, 1445-bob, 950, expr='lega', view=0, gaze=(0, 0),
            wristL=(335, 1085-bob), wristR=(750, 1065-bob),
            handL='open', handR='open',
            ankleL=(420, 1445), ankleR=(665, 1428),
            kneeL=(470, 1210), kneeR=(620, 1200), plaster=True)
    img = dust(img, 18, 70, 1400, alpha=80)
    img = camera(img, (540, 900), lerp(1.08, 0.97, ease(t)))
    return finish(img, seed=118)

SCENES = {1: s01, 2: s02, 3: s03, 4: s04, 5: s05, 6: s06, 7: s07, 8: s08,
          9: s09, 10: s10, 11: s11, 12: s12, 13: s13, 14: s14, 15: s15,
          16: s16, 17: s17, 18: s18}
PEAK_T = {1: 0.85, 2: 0.9, 3: 0.85, 4: 0.8, 5: 0.68, 6: 0.75, 7: 0.7, 8: 0.75,
          9: 0.7, 10: 0.8, 11: 0.7, 12: 0.8, 13: 0.72, 14: 0.85, 15: 0.7,
          16: 0.75, 17: 0.75, 18: 0.7}
