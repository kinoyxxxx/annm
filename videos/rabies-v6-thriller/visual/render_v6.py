#!/usr/bin/env python3
"""Rabies V6 thriller — procedural 2.5D neo-noir renderer (original, Pillow).
Sheets + 18 key stills (1080x1920) + Babak 1 preview frames (600).
Caption zone 76-86% (y 1459-1651) kept free of focal objects.
"""
import math, os, random, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance

W, H = 1080, 1920
BASE = os.path.dirname(os.path.abspath(__file__))
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

def font(sz, bold=True):
    return ImageFont.truetype(FONT_B if bold else FONT_R, sz)

def hx(c):
    c = c.lstrip('#'); return tuple(int(c[i:i+2], 16) for i in (0, 2, 4))

def mix(a, b, t):
    return tuple(int(a[i] + (b[i]-a[i])*t) for i in range(3))

def clamp(v, a=0.0, b=1.0): return max(a, min(b, v))
def ease(t): t = clamp(t); return t*t*(3-2*t)
def lerp(a, b, t): return a + (b-a)*t

# ---------- canvas helpers ----------
def vgrad(w, h, top, bot, mid=None, midpos=0.55):
    col = Image.new('RGB', (1, h))
    px = col.load()
    for y in range(h):
        t = y/(h-1)
        if mid and t < midpos: c = mix(top, mid, t/midpos)
        elif mid: c = mix(mid, bot, (t-midpos)/(1-midpos))
        else: c = mix(top, bot, t)
        px[0, y] = c
    return col.resize((w, h))

def overlay(img):
    ov = Image.new('RGBA', img.size, (0, 0, 0, 0))
    return ov, ImageDraw.Draw(ov)

def paste_ov(img, ov, blur=0):
    if blur >= 3:  # fast blur via downscale
        small = ov.resize((max(1, ov.width//4), max(1, ov.height//4)), Image.BILINEAR)
        small = small.filter(ImageFilter.GaussianBlur(max(1, blur/4)))
        ov = small.resize(ov.size, Image.BILINEAR)
    # blur 1-2 skipped: negligible visually, very costly full-frame
    img.paste(ov, (0, 0), ov)
    return img

def glow(img, cx, cy, r, color, alpha=110):
    s = int(r*2.6)
    ov = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov); c = s/2
    for i in range(6, 0, -1):
        rr = r*i/6
        d.ellipse([c-rr, c-rr, c+rr, c+rr], fill=color+(int(alpha*(1-i/7)),))
    ov = ov.resize((s//3, s//3), Image.BILINEAR).filter(
        ImageFilter.GaussianBlur(max(2, r*0.07))).resize((s, s), Image.BILINEAR)
    img.paste(ov, (int(cx-c), int(cy-c)), ov)
    return img

def grain(img, seed=7, amt=14):
    noise = Image.effect_noise((img.width//2, img.height//2), amt*2.2)
    noise = noise.resize(img.size).convert('RGB')
    return Image.blend(img, noise, 0.09)

def vignette(img, strength=0.55):
    ov, d = overlay(img)
    d.ellipse([-W*0.45, -H*0.28, W*1.45, H*1.28], fill=(0, 0, 0, 0))
    # dark frame via inverted ellipse mask
    mask = Image.new('L', (W, H), 255)
    md = ImageDraw.Draw(mask)
    md.ellipse([-W*0.38, -H*0.20, W*1.38, H*1.20], fill=0)
    mask = mask.resize((W//6, H//6)).filter(ImageFilter.GaussianBlur(30)).resize((W, H))
    black = Image.new('RGB', (W, H), (2, 3, 6))
    return Image.composite(black, img, mask.point(lambda v: int(v*strength)))

def dust(img, seed, n=90, ymax=1400, alpha=70, drift=0):
    rnd = random.Random(seed)
    ov, d = overlay(img)
    for i in range(n):
        x = (rnd.uniform(0, W) + drift*(i % 5)) % W
        y = rnd.uniform(0, ymax)
        r = rnd.uniform(1, 3.2)
        d.ellipse([x-r, y-r, x+r, y+r], fill=(255, 240, 210, int(alpha*rnd.uniform(0.3, 1))))
    return paste_ov(img, ov, blur=1)

def fog(img, seed, y0=900, y1=1450, color=(150, 180, 200), alpha=26):
    rnd = random.Random(seed)
    ov, d = overlay(img)
    for i in range(14):
        cx, cy = rnd.uniform(-100, W+100), rnd.uniform(y0, y1)
        rx, ry = rnd.uniform(220, 520), rnd.uniform(40, 110)
        d.ellipse([cx-rx, cy-ry, cx+rx, cy+ry], fill=color+(alpha,))
    return paste_ov(img, ov, blur=60)

def brick_wall(img, y0, y1, base, line, seed=3, alpha=90):
    ov, d = overlay(img); rnd = random.Random(seed)
    bh = 64
    for row, y in enumerate(range(y0, y1, bh)):
        d.line([(0, y), (W, y)], fill=line+(alpha,), width=3)
        off = 90 if row % 2 else 0
        for x in range(-90+off, W, 180):
            d.line([(x, y), (x, y+bh)], fill=line+(alpha,), width=3)
            if rnd.random() < 0.5:
                d.rectangle([x+4, y+4, x+176, y+bh-4],
                            fill=mix(base, (255, 255, 255), rnd.uniform(0, 0.05))+(46,))
    # damp streaks
    for i in range(26):
        x = rnd.uniform(0, W); ln = rnd.uniform(120, 520)
        d.line([(x, y0), (x+rnd.uniform(-14, 14), y0+ln)], fill=(0, 0, 0, 44), width=int(rnd.uniform(6, 22)))
    return paste_ov(img, ov, blur=1)

def floor_persp(img, y0, base, line, glowcol=None):
    ov, d = overlay(img)
    d.rectangle([0, y0, W, H], fill=base+(255,))
    for i in range(-6, 13):
        x_top = W/2 + i*46; x_bot = W/2 + i*190
        d.line([(x_top, y0), (x_bot, H)], fill=line+(120,), width=3)
    y = y0; step = 26
    while y < H:
        d.line([(0, y), (W, y)], fill=line+(110,), width=3)
        y += step; step = int(step*1.42)
    if glowcol:
        for i in range(5):
            d.ellipse([W*0.18, y0+60+i*90, W*0.82, y0+150+i*90], fill=glowcol+(16,))
    return paste_ov(img, ov, blur=1)

def wood_table(img, y0, seed=5):
    ov, d = overlay(img); rnd = random.Random(seed)
    d.rectangle([0, y0, W, H], fill=(43, 30, 22, 255))
    for i in range(7):  # planks
        y = y0 + i*86
        d.line([(0, y), (W, y)], fill=(18, 11, 7, 220), width=5)
    for i in range(150):  # grain
        y = rnd.uniform(y0+6, H-6); x = rnd.uniform(-80, W-200); ln = rnd.uniform(140, 420)
        c = (92, 64, 40) if rnd.random() < 0.5 else (24, 15, 9)
        d.line([(x, y), (x+ln, y+rnd.uniform(-5, 5))], fill=c+(90,), width=2)
    for i in range(8):  # knots
        x, y = rnd.uniform(60, W-60), rnd.uniform(y0+40, H-60)
        for r in (16, 10, 5):
            d.ellipse([x-r, y-r*0.6, x+r, y+r*0.6], outline=(20, 12, 7, 160), width=3)
    return paste_ov(img, ov, blur=1)

def shadow_ellipse(img, cx, cy, rx, ry, alpha=150):
    ov, d = overlay(img)
    d.ellipse([cx-rx, cy-ry, cx+rx, cy+ry], fill=(0, 0, 0, alpha))
    return paste_ov(img, ov, blur=26)

def limb(d, p0, p1, p2, width, color=(22, 26, 32, 255)):
    """One continuous curved dark line shoulder->elbow->wrist (quadratic bezier)."""
    pts = []
    for i in range(25):
        t = i/24
        x = (1-t)**2*p0[0] + 2*(1-t)*t*p1[0] + t*t*p2[0]
        y = (1-t)**2*p0[1] + 2*(1-t)*t*p1[1] + t*t*p2[1]
        pts.append((x, y))
    d.line(pts, fill=color, width=max(3, int(width)), joint='curve')
    r = width/2
    for p in (pts[0], pts[-1]):
        d.ellipse([p[0]-r, p[1]-r, p[0]+r, p[1]+r], fill=color)
    return pts[-1]

def hand(d, p, Hh, kind='drop', color=(234, 230, 223, 255), angle=0):
    """Small droplet hand / open / C-grip. Hh = head height px."""
    r = 0.055*Hh
    if kind == 'drop':
        d.ellipse([p[0]-r, p[1]-r*1.25, p[0]+r, p[1]+r*1.25], fill=color,
                   outline=(22, 26, 32, 255), width=max(2, int(Hh*0.012)))
    elif kind == 'open':
        d.ellipse([p[0]-r*1.15, p[1]-r*1.15, p[0]+r*1.15, p[1]+r*1.15], fill=color,
                   outline=(22, 26, 32, 255), width=max(2, int(Hh*0.012)))
        for a in (-0.7, -0.25, 0.2, 0.65):  # short stub fingers, simplified
            x2 = p[0] + math.sin(a+angle)*r*1.9; y2 = p[1] - math.cos(a+angle)*r*1.9
            d.line([(p[0], p[1]), (x2, y2)], fill=color, width=max(3, int(r*0.62)))
            d.ellipse([x2-r*0.3, y2-r*0.3, x2+r*0.3, y2+r*0.3], fill=color)
    elif kind == 'C':
        # thin C curve hugging an object, opening toward angle
        bbox = [p[0]-r*1.7, p[1]-r*1.7, p[0]+r*1.7, p[1]+r*1.7]
        start = math.degrees(angle) + 55
        d.arc(bbox, start=start, end=start+250, fill=color, width=max(4, int(r*0.95)))
        d.arc(bbox, start=start, end=start+250, fill=(22, 26, 32, 90), width=2)
    return p

def face(d, cx, cy, Hh, expr='netral', shift=0.0, gaze=(0, 0), sweat=0):
    """Ivory face: no nose/ears/teeth. Eyes vertical ovals, brows, minimal mouth."""
    ex = 0.185*Hh; ey = cy + 0.02*Hh
    gx, gy = gaze[0]*0.03*Hh, gaze[1]*0.03*Hh
    ink = (24, 27, 34, 255)
    if expr == 'lega':
        for s in (-1, 1):
            d.arc([cx+shift+s*ex-0.075*Hh, ey-0.05*Hh, cx+shift+s*ex+0.075*Hh, ey+0.09*Hh],
                  start=15, end=165, fill=ink, width=max(3, int(Hh*0.022)))
        for s in (-1, 1):  # relaxed brows
            d.arc([cx+shift+s*ex-0.09*Hh, ey-0.20*Hh, cx+shift+s*ex+0.09*Hh, ey-0.08*Hh],
                  start=200, end=340, fill=ink, width=max(3, int(Hh*0.018)))
        d.arc([cx+shift-0.11*Hh, cy+0.20*Hh, cx+shift+0.11*Hh, cy+0.40*Hh],
              start=15, end=165, fill=ink, width=max(3, int(Hh*0.024)))
        return
    panic = expr in ('panik', 'kejang')
    sakit = expr == 'sakit'
    ew = 0.052*Hh*(1.55 if panic else 1.0)
    eh = 0.085*Hh*(1.5 if panic else (0.55 if sakit else 1.0))
    for s in (-1, 1):
        ecx = cx+shift+s*ex+gx
        if panic:  # white of eye
            d.ellipse([ecx-ew*1.5, ey-eh*1.25+gy, ecx+ew*1.5, ey+eh*1.25+gy],
                      fill=(250, 248, 244, 255), outline=ink, width=max(2, int(Hh*0.012)))
        d.ellipse([ecx-ew, ey-eh+gy, ecx+ew, ey+eh+gy], fill=ink)
        d.ellipse([ecx-ew*0.35, ey-eh*0.75+gy, ecx+ew*0.15, ey-eh*0.25+gy],
                  fill=(255, 255, 255, 220))
        # brows
        by = ey - (0.24*Hh if panic else 0.185*Hh)
        tilt = (0.075*Hh if panic else (0.05*Hh if sakit else 0.012*Hh))
        inner_y = by + (tilt if (panic or sakit) else -tilt*0.3)
        outer_y = by - (tilt*0.4 if panic else 0)
        x_in = cx+shift+s*ex - s*0.085*Hh; x_out = cx+shift+s*ex + s*0.095*Hh
        mid = ((x_in+x_out)/2, min(inner_y, outer_y)-0.028*Hh)
        pts = []
        for i in range(13):
            t = i/12
            pts.append(((1-t)**2*x_in+2*(1-t)*t*mid[0]+t*t*x_out,
                        (1-t)**2*inner_y+2*(1-t)*t*mid[1]+t*t*outer_y))
        d.line(pts, fill=ink, width=max(3, int(Hh*0.020)), joint='curve')
    my = cy + 0.30*Hh
    if panic or expr == 'kejang':
        d.ellipse([cx+shift-0.055*Hh, my-0.045*Hh, cx+shift+0.055*Hh, my+0.105*Hh],
                  fill=(74, 30, 34, 255), outline=ink, width=max(2, int(Hh*0.012)))
    elif sakit:
        pts = [(cx+shift-0.10*Hh+0.02*Hh*i, my + (0.018*Hh if i % 2 else -0.018*Hh)) for i in range(11)]
        d.line(pts, fill=ink, width=max(3, int(Hh*0.020)), joint='curve')
    elif expr == 'sigap':
        d.line([(cx+shift-0.085*Hh, my+0.02*Hh), (cx+shift+0.085*Hh, my+0.005*Hh)],
               fill=ink, width=max(3, int(Hh*0.024)))
    else:
        d.arc([cx+shift-0.085*Hh, my-0.07*Hh, cx+shift+0.085*Hh, my+0.07*Hh],
              start=20, end=160, fill=ink, width=max(3, int(Hh*0.020)))
    if sweat:
        rnd = random.Random(11)
        for i in range(sweat):
            x = cx+shift+rnd.uniform(-0.38, 0.38)*Hh; y = cy+rnd.uniform(-0.28, 0.18)*Hh
            r = 0.022*Hh
            d.ellipse([x-r, y-r*1.5, x+r, y+r*1.5], fill=(170, 220, 240, 200))

def head(d, cx, cy, Hh, expr='netral', view=0, gaze=(0, 0), hair=(30, 34, 41, 255),
         skin=(234, 230, 223, 255), sweat=0, rim=(246, 173, 85), tilt=0):
    """Round dominant head 1.0H x 1.05H, textured short hair, rim light."""
    hw, hh = Hh*0.5, Hh*0.525
    shift = view*0.10*Hh
    # neck shadow
    d.ellipse([cx-0.16*Hh, cy+hh*0.78, cx+0.16*Hh, cy+hh*1.12], fill=mix(skin[:3], (90, 80, 80), 0.45)+(255,))
    d.ellipse([cx-hw, cy-hh, cx+hw, cy+hh], fill=skin, outline=(22, 26, 32, 255),
              width=max(3, int(Hh*0.016)))
    # side shading (cool) + warm rim
    d.arc([cx-hw, cy-hh, cx+hw, cy+hh], start=-58, end=72, fill=rim+(235,),
          width=max(3, int(Hh*0.030)))
    d.arc([cx-hw+4, cy-hh+4, cx+hw-4, cy+hh-4], start=105, end=215,
          fill=(120, 150, 180, 120), width=max(3, int(Hh*0.045)))
    # hair cap with jagged hairline
    rnd = random.Random(4)
    pts = []
    for i in range(25):
        a = math.pi + i/24*math.pi  # top half
        pts.append((cx+math.cos(a)*hw*1.0, cy+math.sin(a)*hh*1.0))
    for i in range(24, -1, -1):
        t = i/24
        x = cx - hw*0.96 + t*hw*1.92
        y = cy - hh*0.34 + math.sin(t*math.pi)*-0.10*Hh + (0.045*Hh if i % 2 else -0.01*Hh) + shift*0.2*(t-0.5)
        pts.append((x, y))
    d.polygon(pts, fill=hair)
    for i in range(46):  # hair texture strokes
        x = cx+rnd.uniform(-0.42, 0.42)*Hh; y = cy-hh+rnd.uniform(0.02, 0.20)*Hh
        if (x-cx)**2/hw**2 + (y-cy)**2/hh**2 < 0.92:
            d.line([(x, y), (x+rnd.uniform(6, 20), y+rnd.uniform(8, 22))],
                   fill=(86, 96, 112, 150), width=max(2, int(Hh*0.010)))
    face(d, cx, cy, Hh, expr, shift=shift, gaze=gaze, sweat=sweat)
    return (cx, cy)

def torso_parka(d, cx, neck_y, hip_y, Hh, lean=0, view=0, shade=1.0):
    """Parka #1F3247, high collar, grey tee, zipper, pockets."""
    tw = Hh*(0.52 if view else 0.58)
    top = neck_y; bot = hip_y
    col = mix(hx('#1F3247'), (0, 0, 0), 1-shade)
    pts = [(cx-tw+lean, top+0.10*Hh), (cx-tw*0.92+lean*0.4, bot),
           (cx+tw*0.92+lean*0.4, bot), (cx+tw+lean, top+0.10*Hh),
           (cx+tw*0.55+lean, top-0.06*Hh), (cx-tw*0.55+lean, top-0.06*Hh)]
    d.polygon(pts, fill=col+(255,), outline=(13, 18, 26, 255), width=max(3, int(Hh*0.016)))
    # side shade + rim
    d.polygon([(cx+tw*0.35+lean, top), (cx+tw+lean, top+0.10*Hh),
               (cx+tw*0.92+lean*0.4, bot), (cx+tw*0.30+lean*0.4, bot)],
              fill=mix(col, (246, 173, 85), 0.16)+(255,))
    d.polygon([(cx-tw+lean, top+0.10*Hh), (cx-tw*0.45+lean, top),
               (cx-tw*0.40+lean*0.4, bot), (cx-tw*0.92+lean*0.4, bot)],
              fill=mix(col, (0, 0, 0), 0.38)+(255,))
    # inner tee
    d.polygon([(cx-0.20*Hh+lean, top+0.02*Hh), (cx+0.20*Hh+lean, top+0.02*Hh),
               (cx+lean*0.7, top+0.52*Hh)], fill=hx('#CBD2D9')+(255,))
    # high collar
    d.rounded_rectangle([cx-0.34*Hh+lean, top-0.17*Hh, cx+0.34*Hh+lean, top+0.10*Hh],
                        radius=int(0.09*Hh), fill=mix(col, (255, 255, 255), 0.10)+(255,),
                        outline=(13, 18, 26, 255), width=max(3, int(Hh*0.014)))
    # zipper + pockets + hem
    d.line([(cx+lean*0.7, top+0.50*Hh), (cx+lean*0.4, bot-0.04*Hh)],
           fill=(150, 170, 190, 255), width=max(2, int(Hh*0.014)))
    for s in (-1, 1):
        px = cx+s*tw*0.58+lean*0.4
        d.rounded_rectangle([px-0.13*Hh, bot-0.34*Hh, px+0.13*Hh, bot-0.12*Hh],
                            radius=int(0.04*Hh), outline=(120, 150, 180, 200),
                            width=max(2, int(Hh*0.012)))
    d.line([(cx-tw*0.92+lean*0.4, bot-0.05*Hh), (cx+tw*0.92+lean*0.4, bot-0.05*Hh)],
           fill=(10, 14, 20, 255), width=max(3, int(Hh*0.03)))
    return {'shL': (cx-tw*0.88+lean, top+0.16*Hh), 'shR': (cx+tw*0.88+lean, top+0.16*Hh),
            'hipL': (cx-tw*0.45+lean*0.4, bot), 'hipR': (cx+tw*0.45+lean*0.4, bot)}

def shoe(d, p, Hh, flip=1):
    x0 = p[0]-0.05*Hh if flip > 0 else p[0]-0.30*Hh
    x1 = p[0]+0.30*Hh if flip > 0 else p[0]+0.05*Hh
    d.rounded_rectangle([x0, p[1]-0.09*Hh, x1, p[1]+0.015*Hh],
                        radius=max(2,int(0.04*Hh)), fill=(24, 28, 34, 255),
                        outline=(10, 12, 16, 255), width=3)
    d.line([(x0, p[1]+0.005*Hh), (x1, p[1]+0.005*Hh)],
           fill=(240, 240, 238, 255), width=max(3, int(Hh*0.028)))

def subject(img, cx, ground_y, height, expr='netral', view=0, gaze=(0, 0),
            wristL=None, wristR=None, handL='drop', handR='drop',
            ankleL=None, ankleR=None, kneeL=None, kneeR=None,
            lean=0, seated=False, wound=None, plaster=False, sweat=0,
            elbowL=None, elbowR=None, shade=1.0, back=False):
    """Full subject 3.3H. wound: None|'fresh'|'healed' on left wrist. Returns sockets."""
    ov, d = overlay(img)
    Hh = height/3.3
    lw = max(7, 0.042*Hh*2.2)  # line width px (0.042H radius-ish, readable)
    head_cy = ground_y - height + Hh*0.56
    neck_y = head_cy + Hh*0.62
    hip_y = ground_y - height*0.40 if not seated else ground_y - height*0.34
    ankL = ankleL or (cx-0.30*Hh, ground_y)
    ankR = ankleR or (cx+0.34*Hh, ground_y)
    # legs behind torso
    j = torso_parka(d, cx, neck_y, hip_y, Hh, lean=lean, view=view, shade=shade)
    # draw legs first visually below hem: redraw order fix — legs then hem overlap ok
    kL = kneeL or ((j['hipL'][0]+ankL[0])/2 - 0.06*Hh, (hip_y+ankL[1])/2)
    kR = kneeR or ((j['hipR'][0]+ankR[0])/2 + 0.06*Hh, (hip_y+ankR[1])/2)
    # trouser legs: thick dark tapered lines
    for hip, knee, ank in ((j['hipL'], kL, ankL), (j['hipR'], kR, ankR)):
        limb(d, hip, knee, ank, Hh*0.235, color=(104, 126, 156, 255))  # rim separation
        limb(d, hip, knee, ank, Hh*0.195, color=hx('#232D3D')+(255,))
    shoe(d, ankL, Hh, flip=-1 if ankL[0] < cx else 1)
    shoe(d, ankR, Hh, flip=1)
    # torso again over leg tops
    j = torso_parka(d, cx, neck_y, hip_y, Hh, lean=lean, view=view, shade=shade)
    # arms: sleeve upper (parka thick) fading to thin dark line forearm
    wL = wristL or (cx-0.78*Hh, hip_y+0.18*Hh)
    wR = wristR or (cx+0.78*Hh, hip_y+0.18*Hh)
    eL = elbowL or ((j['shL'][0]+wL[0])/2-0.16*Hh, (j['shL'][1]+wL[1])/2+0.10*Hh)
    eR = elbowR or ((j['shR'][0]+wR[0])/2+0.16*Hh, (j['shR'][1]+wR[1])/2+0.10*Hh)
    for sh, el, wr in ((j['shL'], eL, wL), (j['shR'], eR, wR)):
        limb(d, sh, ((sh[0]+el[0])/2, (sh[1]+el[1])/2), el, Hh*0.17,
             color=mix(hx('#1F3247'), (0, 0, 0), 1-shade)+(255,))
        limb(d, el, ((el[0]+wr[0])/2, (el[1]+wr[1])/2), wr, lw+7, color=(88, 108, 134, 200))
        limb(d, el, ((el[0]+wr[0])/2, (el[1]+wr[1])/2), wr, lw, color=(22, 26, 32, 255))
    if back:
        # back of head: hair full
        hw, hh = Hh*0.5, Hh*0.525
        d.ellipse([cx+lean-hw, head_cy-hh, cx+lean+hw, head_cy+hh], fill=(30, 34, 41, 255),
                  outline=(13, 16, 20, 255), width=max(3, int(Hh*0.016)))
        rnd = random.Random(9)
        for i in range(60):
            x = cx+lean+rnd.uniform(-0.42, 0.42)*Hh; y = head_cy+rnd.uniform(-0.45, 0.42)*Hh
            if ((x-cx-lean)/hw)**2 + ((y-head_cy)/hh)**2 < 0.9:
                d.line([(x, y), (x+rnd.uniform(-8, 18), y+rnd.uniform(10, 26))],
                       fill=(92, 104, 122, 140), width=max(2, int(Hh*0.010)))
        d.arc([cx+lean-hw, head_cy-hh, cx+lean+hw, head_cy+hh], start=-60, end=70,
              fill=(246, 173, 85, 230), width=max(3, int(Hh*0.03)))
    else:
        head(d, cx+lean, head_cy, Hh, expr, view=view, gaze=gaze, sweat=sweat)
    # hands on top
    hand(d, wL, Hh, handL)
    hand(d, wR, Hh, handR)
    if wound or plaster:
        wx, wy = wL
        if plaster:
            d.rounded_rectangle([wx-0.16*Hh, wy-0.055*Hh, wx+0.16*Hh, wy+0.055*Hh],
                                radius=int(0.05*Hh), fill=(232, 205, 170, 255),
                                outline=(160, 130, 95, 255), width=3)
            d.ellipse([wx-0.045*Hh, wy-0.04*Hh, wx+0.045*Hh, wy+0.04*Hh],
                      fill=(246, 230, 205, 255))
        elif wound == 'fresh':
            for dx in (-0.045*Hh, 0.045*Hh):
                d.ellipse([wx+dx-0.028*Hh, wy-0.10*Hh, wx+dx+0.028*Hh, wy-0.045*Hh],
                          fill=hx('#9E1B24')+(255,))
            d.line([(wx-0.07*Hh, wy-0.03*Hh), (wx+0.08*Hh, wy-0.06*Hh)],
                   fill=hx('#9E1B24')+(180,), width=max(2, int(Hh*0.012)))
        elif wound == 'healed':
            d.line([(wx-0.06*Hh, wy-0.06*Hh), (wx+0.07*Hh, wy-0.085*Hh)],
                   fill=(196, 170, 160, 220), width=max(2, int(Hh*0.010)))
    paste_ov(img, ov)
    return {'head': (cx+lean, head_cy), 'Hh': Hh, 'wristL': wL, 'wristR': wR,
            'shL': j['shL'], 'shR': j['shR'], 'hip_y': hip_y}

def medic(img, cx, ground_y, height, view=0, wristL=None, wristR=None,
          handL='open', handR='C', gaze=(0, 0), elbowL=None, elbowR=None):
    ov, d = overlay(img)
    Hh = height/3.3
    lw = max(7, 0.042*Hh*2.2)
    head_cy = ground_y - height + Hh*0.56
    neck_y = head_cy + Hh*0.62
    hip_y = ground_y - height*0.40
    tw = Hh*(0.52 if view else 0.57)
    scrub = hx('#194D54')
    # legs scrub trousers
    ankL, ankR = (cx-0.30*Hh, ground_y), (cx+0.34*Hh, ground_y)
    for hip, ank in (((cx-tw*0.45, hip_y), ankL), ((cx+tw*0.45, hip_y), ankR)):
        knee = ((hip[0]+ank[0])/2, (hip[1]+ank[1])/2)
        limb(d, hip, knee, ank, Hh*0.235, color=(96, 140, 150, 255))
        limb(d, hip, knee, ank, Hh*0.195, color=mix(scrub, (0, 0, 0), 0.18)+(255,))
    shoe(d, ankL, Hh, flip=-1); shoe(d, ankR, Hh, flip=1)
    # scrub top
    pts = [(cx-tw, neck_y+0.10*Hh), (cx-tw*0.92, hip_y), (cx+tw*0.92, hip_y),
           (cx+tw, neck_y+0.10*Hh), (cx+tw*0.5, neck_y-0.04*Hh), (cx-tw*0.5, neck_y-0.04*Hh)]
    d.polygon(pts, fill=scrub+(255,), outline=(10, 26, 30, 255), width=max(3, int(Hh*0.016)))
    d.polygon([(cx+tw*0.3, neck_y), (cx+tw, neck_y+0.10*Hh), (cx+tw*0.92, hip_y), (cx+tw*0.28, hip_y)],
              fill=mix(scrub, (226, 232, 240), 0.14)+(255,))
    d.polygon([(cx-0.20*Hh, neck_y), (cx+0.20*Hh, neck_y), (cx, neck_y+0.34*Hh)],
              fill=(234, 230, 223, 255))  # V-neck skin
    d.line([(cx-0.20*Hh, neck_y), (cx, neck_y+0.34*Hh), (cx+0.20*Hh, neck_y)],
           fill=(10, 26, 30, 255), width=max(3, int(Hh*0.016)))
    # pocket + badge
    d.rounded_rectangle([cx+tw*0.34, neck_y+0.52*Hh, cx+tw*0.72, neck_y+0.80*Hh],
                        radius=int(0.04*Hh), outline=(140, 200, 205, 220), width=3)
    d.rounded_rectangle([cx-tw*0.72, neck_y+0.40*Hh, cx-tw*0.40, neck_y+0.62*Hh],
                        radius=int(0.03*Hh), fill=(226, 232, 240, 255))
    d.rectangle([cx-tw*0.66, neck_y+0.46*Hh, cx-tw*0.46, neck_y+0.50*Hh], fill=(25, 77, 84, 255))
    shL, shR = (cx-tw*0.88, neck_y+0.16*Hh), (cx+tw*0.88, neck_y+0.16*Hh)
    wL = wristL or (cx-0.78*Hh, hip_y+0.18*Hh)
    wR = wristR or (cx+0.78*Hh, hip_y+0.18*Hh)
    eL = elbowL or ((shL[0]+wL[0])/2-0.16*Hh, (shL[1]+wL[1])/2+0.10*Hh)
    eR = elbowR or ((shR[0]+wR[0])/2+0.16*Hh, (shR[1]+wR[1])/2+0.10*Hh)
    for sh, el, wr in ((shL, eL, wL), (shR, eR, wR)):
        limb(d, sh, ((sh[0]+el[0])/2, (sh[1]+el[1])/2), el, Hh*0.17, color=scrub+(255,))
        limb(d, el, ((el[0]+wr[0])/2, (el[1]+wr[1])/2), wr, lw+7, color=(88, 108, 134, 200))
        limb(d, el, ((el[0]+wr[0])/2, (el[1]+wr[1])/2), wr, lw, color=(22, 26, 32, 255))
    head(d, cx, head_cy, Hh, 'netral', view=view, gaze=gaze, hair=(42, 36, 34, 255),
         rim=(190, 230, 240))
    # surgical mask over lower face
    shift = view*0.10*Hh
    mw, mh = 0.34*Hh, 0.30*Hh
    my = head_cy + 0.16*Hh
    d.rounded_rectangle([cx+shift-mw, my, cx+shift+mw, my+mh], radius=int(0.10*Hh),
                        fill=(214, 233, 236, 255), outline=(120, 160, 170, 255), width=3)
    for i in range(3):
        yy = my + mh*(0.3+0.22*i)
        d.line([(cx+shift-mw+8, yy), (cx+shift+mw-8, yy)], fill=(160, 195, 205, 255), width=3)
    for s in (-1, 1):  # straps
        d.line([(cx+shift+s*mw, my+mh*0.3), (cx+s*0.48*Hh, head_cy+0.05*Hh)],
               fill=(214, 233, 236, 255), width=max(3, int(Hh*0.016)))
    # gloved hands
    glove = hx('#63B3ED')+(255,)
    hand(d, wL, Hh, handL, color=glove)
    hand(d, wR, Hh, handR, color=glove)
    paste_ov(img, ov)
    return {'head': (cx, head_cy), 'Hh': Hh, 'wristL': wL, 'wristR': wR}

# ---------- bio entities ----------
def virus(img, cx, cy, size, angle=0, pulse=0.5, alpha=255, glow_amt=90):
    """Bullet-shaped lyssavirus: purple envelope, spikes, magenta core."""
    s = int(size*3.2)
    ov = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    c = s/2; L = size; Rr = size*0.34
    # spikes
    rnd = random.Random(6)
    for i in range(30):
        t = i/29
        x = c - L/2 + t*L
        # bullet profile radius
        prof = Rr*math.sin(math.pi*clamp(0.12+0.88*t))**0.55 if t > 0.08 else Rr*t/0.08*0.55
        for sgn in (-1, 1):
            if rnd.random() < 0.18: continue
            y0 = c + sgn*prof*0.92
            x1 = x + rnd.uniform(-4, 4); y1 = c + sgn*(prof+size*0.13)
            d.line([(x, y0), (x1, y1)], fill=hx('#7B4FA6')+(alpha,), width=max(2, int(size*0.028)))
            d.ellipse([x1-size*0.032, y1-size*0.032, x1+size*0.032, y1+size*0.032],
                      fill=hx('#B388D9')+(alpha,))
    # body: pointed left, flat-ish right (bullet)
    pts = []
    for i in range(41):
        t = i/40
        x = c - L/2 + t*L
        prof = Rr*math.sin(math.pi*clamp(0.10+0.90*t))**0.5
        if t > 0.93: prof *= 1-(t-0.93)/0.07*0.35
        pts.append((x, c-prof))
    for i in range(40, -1, -1):
        t = i/40
        x = c - L/2 + t*L
        prof = Rr*math.sin(math.pi*clamp(0.10+0.90*t))**0.5
        if t > 0.93: prof *= 1-(t-0.93)/0.07*0.35
        pts.append((x, c+prof))
    d.polygon(pts, fill=hx('#3B185F')+(alpha,), outline=hx('#8E5CC0')+(alpha,),
              width=max(2, int(size*0.02)))
    # envelope shading + inner coil
    d.line([(c-L*0.36, c-Rr*0.45), (c+L*0.34, c-Rr*0.55)], fill=(150, 105, 205, 160),
           width=max(2, int(size*0.05)))
    coil = [(c-L*0.30+ i*(L*0.62/24), c+math.sin(i*1.15)*Rr*0.34) for i in range(25)]
    d.line(coil, fill=hx('#FF2A6D')+(alpha,), width=max(2, int(size*0.032)), joint='curve')
    # magenta core glow
    core_r = size*(0.105+0.028*math.sin(pulse*math.pi*2))
    for i in range(3, 0, -1):
        rr = core_r*(1+i*0.38)
        d.ellipse([c-rr, c-rr, c+rr, c+rr], fill=hx('#FF2A6D')+(int(34*(1-i/4)),))
    d.ellipse([c-core_r, c-core_r, c+core_r, c+core_r], fill=(255, 120, 170, alpha))
    d.ellipse([c-core_r*0.45, c-core_r*0.45, c+core_r*0.45, c+core_r*0.45],
              fill=(255, 230, 240, alpha))
    ov = ov.rotate(angle, resample=Image.BICUBIC, center=(c, c))
    if glow_amt:
        glow(img, cx, cy, size*0.85, hx('#FF2A6D'), alpha=int(glow_amt*0.55))
    img.paste(ov, (int(cx-s/2), int(cy-s/2)), ov)
    return img

def immune_cell(img, cx, cy, r, seed=2, alpha=235):
    ov, d = overlay(img); rnd = random.Random(seed)
    pts = []
    for i in range(28):
        a = i/28*math.pi*2
        rr = r*(1+0.16*math.sin(a*3+seed)+rnd.uniform(-0.05, 0.05))
        pts.append((cx+math.cos(a)*rr, cy+math.sin(a)*rr*0.92))
    d.polygon(pts, fill=hx('#CBD5E1')+(alpha,), outline=(240, 246, 252, alpha), width=3)
    d.ellipse([cx-r*0.42, cy-r*0.38, cx+r*0.30, cy+r*0.34], fill=(148, 163, 184, alpha))
    d.ellipse([cx+r*0.05, cy-r*0.10, cx+r*0.55, cy+r*0.38], fill=(168, 182, 200, alpha))
    for i in range(16):
        x, y = cx+rnd.uniform(-0.7, 0.7)*r, cy+rnd.uniform(-0.6, 0.6)*r
        d.ellipse([x-4, y-4, x+4, y+4], fill=(226, 236, 246, 190))
    d.arc([cx-r*0.8, cy-r*0.85, cx+r*0.5, cy+r*0.4], start=140, end=300,
          fill=(255, 255, 255, 220), width=max(3, int(r*0.09)))
    return paste_ov(img, ov, blur=1)

def brain(img, cx, cy, scale, infection=0.0, orbit=0.0, alpha=255, stem_glow=True):
    """Two fused hemispheres, gyri, dark sulci, cerebellum + brainstem.
    infection 0..1: magenta spreads upward from brainstem."""
    ov, d = overlay(img)
    sx = 1 - 0.16*abs(math.sin(orbit))  # pseudo-orbit squash
    shift = math.sin(orbit)*scale*0.10
    bw, bh = scale*1.55*sx, scale*1.18
    base = mix(hx('#6E4353'), hx('#4A2438'), infection*0.5)
    light = mix(hx('#9A6A76'), hx('#7A3550'), infection*0.5)
    # brainstem (behind, below)
    stem_top = cy+bh*0.30; stem_bot = cy+bh*0.86
    d.polygon([(cx+shift-scale*0.16, stem_top), (cx+shift+scale*0.20, stem_top),
               (cx+shift+scale*0.13, stem_bot), (cx+shift-scale*0.10, stem_bot)],
              fill=mix(base, (0, 0, 0), 0.18)+(alpha,), outline=hx('#2D1B2E')+(alpha,), width=4)
    for i in range(5):  # stem rings
        y = stem_top + (stem_bot-stem_top)*(0.18+0.17*i)
        d.arc([cx+shift-scale*0.17, y-scale*0.07, cx+shift+scale*0.20, y+scale*0.07],
              start=10, end=170, fill=hx('#2D1B2E')+(200,), width=max(2, int(scale*0.016)))
    # cerebellum
    cbx, cby = cx+shift-scale*0.34, cy+bh*0.52
    d.ellipse([cbx-scale*0.34, cby-scale*0.20, cbx+scale*0.34, cby+scale*0.20],
              fill=mix(base, (0, 0, 0), 0.10)+(alpha,), outline=hx('#2D1B2E')+(alpha,), width=4)
    for i in range(6):
        yy = cby-scale*0.15+i*scale*0.06
        d.arc([cbx-scale*0.32, yy-scale*0.05, cbx+scale*0.32, yy+scale*0.05],
              start=5, end=175, fill=hx('#2D1B2E')+(190,), width=max(2, int(scale*0.014)))
    # hemispheres: fused blob outline
    pts = []
    for i in range(49):
        a = i/48*math.pi*2
        rr = 1 + 0.045*math.sin(a*5+1.2) + 0.03*math.sin(a*9)
        x = cx+shift+math.cos(a)*bw/2*rr
        y = cy+math.sin(a)*bh/2*rr
        if y > cy+bh*0.30:  # flatten underside
            y = cy+bh*0.30 + (y-(cy+bh*0.30))*0.42
        pts.append((x, y))
    d.polygon(pts, fill=base+(alpha,), outline=hx('#241222')+(alpha,),
              width=max(3, int(scale*0.018)))
    # gyri: lighter rounded bumps + dark sulci curves (seeded, inside ellipse)
    rnd = random.Random(17)
    for i in range(64):
        a = rnd.uniform(0, math.pi*2); rr = math.sqrt(rnd.uniform(0.02, 0.80))
        x = cx+shift+math.cos(a)*bw/2*rr; y = cy+math.sin(a)*bh/2*rr*0.92
        if y > cy+bh*0.30: continue
        gr = scale*rnd.uniform(0.10, 0.20)
        d.ellipse([x-gr, y-gr*0.72, x+gr, y+gr*0.72],
                  fill=mix(light, (255, 255, 255), rnd.uniform(0, 0.13))+(alpha,))
    for i in range(46):
        a = rnd.uniform(0, math.pi*2); rr = math.sqrt(rnd.uniform(0.05, 0.82))
        x = cx+shift+math.cos(a)*bw/2*rr; y = cy+math.sin(a)*bh/2*rr*0.92
        if y > cy+bh*0.30: continue
        ln = scale*rnd.uniform(0.16, 0.34); ang = rnd.uniform(0, math.pi)
        bend = rnd.uniform(-0.5, 0.5)
        sp = []
        for k in range(13):
            t = k/12
            px = x + math.cos(ang)*(t-0.5)*ln - math.sin(ang)*math.sin(t*math.pi)*bend*ln*0.4
            py = y + math.sin(ang)*(t-0.5)*ln*0.7 + math.cos(ang)*math.sin(t*math.pi)*bend*ln*0.3
            sp.append((px, py))
        d.line(sp, fill=hx('#2D1B2E')+(215,), width=max(2, int(scale*0.020)), joint='curve')
        d.line([(p[0], p[1]-scale*0.022) for p in sp], fill=(255, 205, 200, 70),
               width=max(2, int(scale*0.012)), joint='curve')
    # longitudinal fissure
    fiss = [(cx+shift+math.sin(i/16*math.pi*2.2)*scale*0.035,
             cy-bh*0.47+i/16*bh*0.78) for i in range(17)]
    d.line(fiss, fill=hx('#1E0F22')+(235,), width=max(3, int(scale*0.026)), joint='curve')
    # top rim light
    d.arc([cx+shift-bw/2, cy-bh/2, cx+shift+bw/2, cy+bh/2], start=195, end=330,
          fill=(255, 190, 170, 150), width=max(3, int(scale*0.024)))
    paste_ov(img, ov)
    if infection > 0.01:
        # magenta invasion front rising from stem, clipped approx by ellipse mask
        ov2, d2 = overlay(img)
        front_y = lerp(cy+bh*0.55, cy-bh*0.52, infection)
        for i in range(26):
            yy = front_y + i*(cy+bh*0.62-front_y)/25
            a = int(150*clamp((yy-front_y)/(bh*0.5)+0.25))
            d2.rectangle([cx-bw*0.62, yy, cx+bw*0.62, yy+bh*0.05],
                         fill=hx('#FF2A6D')+(min(a, 120),))
        # glowing veins
        rnd2 = random.Random(23)
        for i in range(int(10+22*infection)):
            x = cx+shift+rnd2.uniform(-0.42, 0.42)*bw
            y = rnd2.uniform(front_y, cy+bh*0.34)
            if ((x-cx)/ (bw/2))**2 + ((y-cy)/(bh/2))**2 > 0.95: continue
            pts2 = [(x, y)]
            for k in range(4):
                x += rnd2.uniform(-0.09, 0.09)*scale; y -= rnd2.uniform(0.02, 0.10)*scale
                pts2.append((x, y))
            d2.line(pts2, fill=(255, 60, 120, 230), width=max(2, int(scale*0.016)), joint='curve')
        # mask to brain ellipse + stem
        mask = Image.new('L', img.size, 0)
        md = ImageDraw.Draw(mask)
        md.ellipse([cx+shift-bw/2, cy-bh/2, cx+shift+bw/2, cy+bh*0.42], fill=255)
        md.rectangle([cx+shift-scale*0.2, cy+bh*0.2, cx+shift+scale*0.24, cy+bh*0.88], fill=255)
        mask = mask.filter(ImageFilter.GaussianBlur(10))
        ov2.putalpha(Image.composite(ov2.split()[3], Image.new('L', img.size, 0), mask))
        paste_ov(img, ov2, blur=6)
        if stem_glow:
            glow(img, cx+shift, cy+bh*0.62, scale*0.55, hx('#FF2A6D'),
                 alpha=int(60+90*infection))
    return {'stem': (cx+shift, cy+bh*0.86), 'top': cy-bh/2}

def dog(img, cx, cy, size, flip=1, lunge=0.5, alpha=255):
    """Stylized clay street dog silhouette, glowing amber eye, motion trails."""
    ov, d = overlay(img)
    col = hx('#4A3B32'); dark = mix(col, (0, 0, 0), 0.45)
    # motion trails
    for i in range(5):
        off = -flip*(30+i*44)*(0.4+lunge)
        d.line([(cx+off, cy-size*0.16+i*size*0.09),
                (cx+off-flip*size*0.55, cy-size*0.16+i*size*0.09)],
               fill=(160, 180, 200, 60-i*9), width=max(3, int(size*0.02)))
    # tail
    limb(d, (cx-flip*size*0.52, cy-size*0.18), (cx-flip*size*0.78, cy-size*0.44),
         (cx-flip*size*0.92, cy-size*0.30), size*0.075, color=dark+(alpha,))
    # legs (running)
    legs = [(-0.36, 0.42, -0.55), (-0.24, 0.40, -0.05), (0.30, 0.42, 0.62), (0.42, 0.40, 0.18)]
    for lx, ly, swing in legs:
        hip = (cx+flip*lx*size, cy+size*0.14)
        knee = (cx+flip*(lx+swing*0.22)*size, cy+size*0.34)
        paw = (cx+flip*(lx+swing*0.5)*size, cy+ly*size)
        limb(d, hip, knee, paw, size*0.085, color=dark+(alpha,))
    # body
    d.ellipse([cx-size*0.58, cy-size*0.34, cx+size*0.58, cy+size*0.24],
              fill=mix(col,(255,220,190),0.13)+(alpha,), outline=(196,150,110,alpha), width=max(3, int(size*0.022)))
    d.arc([cx-size*0.58, cy-size*0.34, cx+size*0.58, cy+size*0.24], start=190, end=320,
          fill=(224, 122, 56, 200), width=max(3, int(size*0.035)))  # streetlight rim
    # ribs / fur strokes
    rnd = random.Random(8)
    for i in range(26):
        x = cx+rnd.uniform(-0.5, 0.45)*size; y = cy+rnd.uniform(-0.28, 0.12)*size
        d.line([(x, y), (x+flip*size*0.09, y+size*0.05)], fill=(110, 88, 72, 160),
               width=max(2, int(size*0.014)))
    # head + snout + ear
    hx_ = cx+flip*size*0.62; hy = cy-size*0.30
    d.polygon([(hx_-flip*size*0.10, hy-size*0.30), (hx_+flip*size*0.06, hy-size*0.40),
               (hx_+flip*size*0.20, hy-size*0.24)], fill=dark+(alpha,))  # ear
    d.ellipse([hx_-size*0.30, hy-size*0.30, hx_+size*0.30, hy+size*0.30],
              fill=mix(col,(255,220,190),0.22)+(alpha,), outline=(210,165,120,alpha), width=max(3, int(size*0.022)))
    d.polygon([(hx_+flip*size*0.16, hy-size*0.06), (hx_+flip*size*0.58, hy+size*0.08),
               (hx_+flip*size*0.16, hy+size*0.24)], fill=mix(col, (0, 0, 0), 0.2)+(alpha,))
    # open jaw + teeth hint (animal, allowed)
    d.polygon([(hx_+flip*size*0.20, hy+size*0.20), (hx_+flip*size*0.52, hy+size*0.16),
               (hx_+flip*size*0.30, hy+size*0.38)], fill=(60, 22, 26, alpha))
    for i in range(3):
        tx = hx_+flip*size*(0.30+0.09*i)
        d.polygon([(tx, hy+size*0.17), (tx+flip*size*0.035, hy+size*0.17),
                   (tx+flip*size*0.018, hy+size*0.25)], fill=(240, 238, 230, alpha))
    d.ellipse([hx_+flip*size*0.50-size*0.045, hy+size*0.02, hx_+flip*size*0.50+size*0.045,
               hy+size*0.11], fill=(16, 12, 10, alpha))  # nose
    ex, ey = hx_+flip*size*0.10, hy-size*0.10
    d.ellipse([ex-size*0.05, ey-size*0.05, ex+size*0.05, ey+size*0.05],
              fill=hx('#F6AD55')+(alpha,))
    d.ellipse([ex-size*0.02, ey-size*0.02, ex+size*0.02, ey+size*0.02], fill=(20, 14, 8, alpha))
    paste_ov(img, ov)
    glow(img, ex, ey, size*0.16, hx('#F6AD55'), alpha=70)
    return {'mouth': (hx_+flip*size*0.52, hy+size*0.16), 'eye': (ex, ey)}

def glass_water(img, cx, top_y, w, h, ripple=0.5, brain_reflect=0.0, tilt=0):
    """Thick glass of clear water; optional red brain reflection in surface."""
    ov, d = overlay(img)
    bot_y = top_y+h; bw = w*0.80
    # shadow + caustic
    d.ellipse([cx-w*0.62, bot_y-14, cx+w*0.62, bot_y+34], fill=(0, 0, 0, 150))
    d.ellipse([cx-w*0.4, bot_y+2, cx+w*0.55, bot_y+40], fill=(150, 210, 235, 42))
    # water body
    wy = top_y+h*0.16
    d.polygon([(cx-w/2+8, wy), (cx+w/2-8, wy), (cx+bw/2-6, bot_y-16), (cx-bw/2+6, bot_y-16)],
              fill=(96, 158, 190, 120))
    d.polygon([(cx-w/2+8, wy), (cx-w*0.18, wy), (cx-bw*0.2, bot_y-16), (cx-bw/2+6, bot_y-16)],
              fill=(190, 228, 246, 70))
    # glass walls
    d.polygon([(cx-w/2, top_y), (cx+w/2, top_y), (cx+bw/2, bot_y), (cx-bw/2, bot_y)],
              outline=(205, 232, 244, 235), width=max(4, int(w*0.022)))
    d.line([(cx-w/2+10, top_y+14), (cx-bw/2+12, bot_y-24)], fill=(255, 255, 255, 200),
           width=max(3, int(w*0.03)))
    d.line([(cx+w/2-16, top_y+30), (cx+bw/2-14, bot_y-60)], fill=(160, 205, 230, 130),
           width=max(3, int(w*0.02)))
    d.rectangle([cx-bw/2, bot_y-h*0.07, cx+bw/2, bot_y], fill=(180, 215, 235, 90))
    # surface ellipse + ripples
    d.ellipse([cx-w/2+6, wy-w*0.075, cx+w/2-6, wy+w*0.075], fill=(168, 216, 240, 150),
              outline=(240, 250, 255, 230), width=3)
    for i in range(3):
        rr = w*(0.14+0.13*i)*(0.75+0.45*ripple)
        a = int(190*(1-i*0.28))
        d.ellipse([cx-rr, wy-rr*0.16, cx+rr, wy+rr*0.16], outline=(255, 255, 255, a), width=3)
    # droplets on glass
    rnd = random.Random(13)
    for i in range(22):
        x = cx+rnd.uniform(-0.42, 0.42)*w; y = rnd.uniform(wy+30, bot_y-40)
        r = rnd.uniform(2.5, 6)
        d.ellipse([x-r, y-r*1.4, x+r, y+r*1.4], fill=(220, 242, 252, 170))
    paste_ov(img, ov, blur=1)
    if brain_reflect > 0:
        # reflected head silhouette + glowing red brain inside water
        ov2, d2 = overlay(img)
        hy = top_y+h*0.52
        d2.ellipse([cx-w*0.30, hy-h*0.24, cx+w*0.30, hy+h*0.24], fill=(14, 20, 30, int(120*brain_reflect)))
        paste_ov(img, ov2, blur=8)
        brain(img, cx, hy-h*0.05, w*0.30, infection=brain_reflect, alpha=int(235*brain_reflect))
        # wobble lines over reflection
        ov3, d3 = overlay(img)
        for i in range(7):
            y = top_y+h*(0.30+0.09*i)
            pts = [(cx-w*0.34+ k*(w*0.68/16), y+math.sin(k*1.4+ripple*9)*4) for k in range(17)]
            d3.line(pts, fill=(200, 235, 250, 90), width=3)
        paste_ov(img, ov3, blur=2)
    return {'rim': (cx, top_y), 'center': (cx, top_y+h/2)}

def label(img, x, y, text, sz=34, color=(240, 244, 248), anchor='mm', bg=None):
    ov, d = overlay(img)
    f = font(sz)
    if bg:
        bbox = d.textbbox((x, y), text, font=f, anchor=anchor)
        d.rounded_rectangle([bbox[0]-16, bbox[1]-10, bbox[2]+16, bbox[3]+10],
                            radius=14, fill=bg+(215,), outline=(255, 255, 255, 70), width=2)
    d.text((x, y), text, font=f, fill=color+(255,), anchor=anchor,
           stroke_width=2, stroke_fill=(0, 0, 0, 200))
    return paste_ov(img, ov)

def camera(img, focus, scale):
    """Push/pull: crop around focus by scale>1 zoom in, <1 handled by caller padding."""
    if abs(scale-1) < 0.005: return img
    cw, ch = int(W/scale), int(H/scale)
    x0 = int(clamp(focus[0]-cw/2, 0, W-cw)); y0 = int(clamp(focus[1]-ch/2, 0, H-ch))
    return img.crop((x0, y0, x0+cw, y0+ch)).resize((W, H), Image.LANCZOS)

def finish(img, seed=7):
    img = vignette(img, 0.5)
    img = grain(img, seed=seed, amt=12)
    return img
