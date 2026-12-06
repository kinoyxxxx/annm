#!/usr/bin/env python3
"""Build sheets, 18 key stills + contact sheet, Babak1 preview frames (600)."""
import os, sys, math, random
from multiprocessing import Pool
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render_v6 import *
from scenes_v6 import SCENES, PEAK_T, nerve_track

BASE = os.path.dirname(os.path.abspath(__file__))

def sheet_bg(w=2048, h=1536, title='', subtitle=''):
    img = vgrad(w, h, hx('#131B28'), hx('#080C14'), mid=hx('#1A2436'))
    # grid
    ov = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for x in range(0, w, 128): d.line([(x, 0), (x, h)], fill=(90, 120, 160, 36), width=2)
    for y in range(0, h, 128): d.line([(x, y) if False else (0, y), (w, y)], fill=(90, 120, 160, 36), width=2)
    img.paste(Image.alpha_composite(img.convert('RGBA'), ov).convert('RGB'), (0, 0))
    d = ImageDraw.Draw(img)
    d.text((64, 56), title, font=font(58), fill=(240, 246, 252), anchor='lm')
    d.text((64, 122), subtitle, font=font(32, bold=False), fill=(165, 185, 205), anchor='lm')
    d.line([(64, 158), (w-64, 158)], fill=(246, 173, 85), width=5)
    return img

def caption(img, x, y, text, sz=30, color=(210, 222, 236)):
    d = ImageDraw.Draw(img)
    d.text((x, y), text, font=font(sz), fill=color, anchor='mm',
           stroke_width=2, stroke_fill=(0, 0, 0))

def panel(img, box, fill=(22, 32, 46)):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(box, radius=24, fill=fill, outline=(84, 108, 138), width=4)

def prop_guides(img, cx, top, height):
    """3.3H proportion guides."""
    d = ImageDraw.Draw(img); Hh = height/3.3
    for i in range(4):
        y = top+i*Hh
        d.line([(cx-300, y), (cx+300, y)], fill=(246, 173, 85), width=3)
        d.text((cx+318, y), f'{i}H', font=font(30), fill=(246, 197, 120), anchor='lm')
    d.line([(cx-300, top+height), (cx+300, top+height)], fill=(246, 173, 85), width=3)
    d.text((cx+318, top+height), '3.3H', font=font(30), fill=(246, 197, 120), anchor='lm')

def sheet_subjek():
    img = sheet_bg(title='SUBJEK UTAMA — “KAMU”',
                   subtitle='Parka biru malam #1F3247 · wajah gading #EAE6DF · 3.3H · lengan/kaki satu garis 0.042H')
    # front + 3/4 full body
    panel(img, [56, 196, 700, 1470]); panel(img, [736, 196, 1290, 1470])
    prop_guides(img, 378, 300, 1010)
    subject(img, 378, 1310, 1010, expr='netral', view=0, wound='fresh')
    caption(img, 378, 1406, 'DEPAN — luka dua titik #9E1B24', 29)
    subject(img, 1013, 1310, 1010, expr='netral', view=1, gaze=(0.7, 0.1), wound='healed')
    caption(img, 1013, 1406, '3/4 — luka sembuh samar', 29)
    # expressions
    panel(img, [1326, 196, 1992, 760])
    caption(img, 1659, 248, 'EKSPRESI', 34, (246, 197, 120))
    for i, (expr, lab) in enumerate([('netral', 'NETRAL'), ('panik', 'PANIK'), ('lega', 'LEGA')]):
        cx = 1452+i*212
        ov, d = overlay(img)
        head(d, cx, 470, 205, expr, sweat=6 if expr == 'panik' else 0,
             gaze=(0, 0.2) if expr == 'panik' else (0, 0))
        paste_ov(img, ov)
        caption(img, cx, 690, lab, 30)
    # hands
    panel(img, [1326, 796, 1992, 1470])
    caption(img, 1659, 848, 'TANGAN KECIL SEDERHANA', 34, (246, 197, 120))
    for i, (kind, lab) in enumerate([('drop', 'RILEKS\ntetesan 0.11H'),
                                     ('open', 'TERBUKA'),
                                     ('C', 'C-GRIP\nmemeluk objek')]):
        cx = 1452+i*212
        ov, d = overlay(img)
        limb(d, (cx, 940), (cx-14, 1040), (cx, 1130), 26)
        if kind == 'C':  # mini glass in grip
            d.rounded_rectangle([cx-52, 1080, cx+52, 1250], radius=12,
                                fill=(150, 205, 232, 130), outline=(220, 242, 252, 255), width=5)
            d.ellipse([cx-52, 1080-14, cx+52, 1080+14], fill=(190, 230, 248, 220))
        hand(d, (cx, 1150), 330, kind)
        paste_ov(img, ov)
        for j, line in enumerate(lab.split('\n')):
            caption(img, cx, 1330+j*42, line, 29)
    img = grain(img.resize((2048, 1536)), seed=201, amt=8) if False else img
    img.save(os.path.join(BASE, 'char_sheet_subjek.png'))
    return img

def sheet_medis():
    img = sheet_bg(title='TENAGA MEDIS — RUANG BIO-MEDIS',
                   subtitle='Scrub #194D54 · masker · sarung tangan #63B3ED · 3.3H · satu garis kontinu')
    panel(img, [56, 196, 700, 1470]); panel(img, [736, 196, 1290, 1470])
    prop_guides(img, 378, 300, 1010)
    medic(img, 378, 1310, 1010, view=0, handL='open', handR='drop')
    caption(img, 378, 1406, 'DEPAN', 30)
    medic(img, 1013, 1310, 1010, view=1, gaze=(-0.8, 0.3),
          wristR=(872, 806), wristL=(880, 980), handR='C', handL='open',
          elbowR=(1120, 960), elbowL=(1010, 1080))
    # syringe in C-grip hand
    from scenes_v6 import syringe
    syringe(img, (742, 800), angle_deg=180, size=0.95)  # barrel socket at wristR
    caption(img, 1013, 1406, '3/4 — spuit di socket genggaman', 29)
    # mask/glove detail + hands
    panel(img, [1326, 196, 1992, 860])
    caption(img, 1659, 248, 'DETAIL MASKER + SARUNG TANGAN', 32, (246, 197, 120))
    ov, d = overlay(img)
    head(d, 1659, 560, 430, 'netral', hair=(42, 36, 34, 255), rim=(190, 230, 240))
    mw, mh, my = 0.34*430, 0.30*430, 560+0.16*430
    d.rounded_rectangle([1659-mw, my, 1659+mw, my+mh], radius=42,
                        fill=(214, 233, 236, 255), outline=(120, 160, 170, 255), width=4)
    for i in range(3):
        yy = my+mh*(0.3+0.22*i)
        d.line([(1659-mw+10, yy), (1659+mw-10, yy)], fill=(160, 195, 205, 255), width=4)
    for s in (-1, 1):
        d.line([(1659+s*mw, my+mh*0.3), (1659+s*0.48*430, 560+0.05*430)],
               fill=(214, 233, 236, 255), width=7)
    paste_ov(img, ov)
    panel(img, [1326, 896, 1992, 1470])
    caption(img, 1659, 948, 'TANGAN BERSARUNG #63B3ED', 32, (246, 197, 120))
    for i, (kind, lab) in enumerate([('drop', 'RILEKS'), ('open', 'TERBUKA'), ('C', 'C-GRIP')]):
        cx = 1452+i*212
        ov, d = overlay(img)
        limb(d, (cx, 1030), (cx-14, 1120), (cx, 1200), 26)
        if kind == 'C':
            d.rounded_rectangle([cx-46, 1150, cx+46, 1300], radius=10,
                                fill=(210, 238, 248, 230), outline=(120, 160, 185, 255), width=4)
            d.rectangle([cx-46, 1210, cx+46, 1252], fill=(0, 200, 190, 255))
        hand(d, (cx, 1222), 330, kind, color=hx('#63B3ED')+(255,))
        paste_ov(img, ov)
        caption(img, cx, 1396, lab, 30)
    img.save(os.path.join(BASE, 'char_sheet_medis.png'))
    return img

def sheet_entity():
    img = sheet_bg(title='ENTITAS BIOLOGIS — VIRUS · SEL IMUN · OTAK · ANJING LIAR',
                   subtitle='Virus peluru ungu #3B185F inti magenta #FF2A6D · otak dua hemisfer menyatu + sulcus + batang otak')
    # virus panel
    panel(img, [56, 196, 760, 900], fill=(18, 10, 34))
    caption(img, 408, 248, 'VIRUS RABIES (LYSSAVIRUS)', 34, (255, 170, 200))
    virus(img, 408, 535, 430, angle=-16, pulse=0.5)
    caption(img, 408, 822, 'peluru · paku glikoprotein · inti magenta', 27)
    # immune panel
    panel(img, [796, 196, 1330, 900], fill=(30, 10, 20))
    caption(img, 1063, 248, 'SEL IMUN', 34, (255, 205, 215))
    ov, d = overlay(img)
    d.rounded_rectangle([856, 320, 1270, 780], radius=120, fill=hx('#5E1224')+(255,),
                        outline=(150, 44, 66, 255), width=6)
    rnd = random.Random(5)
    for i in range(26):
        x, y = rnd.uniform(900, 1230), rnd.uniform(360, 740); r = rnd.uniform(18, 34)
        d.ellipse([x-r, y-r*0.72, x+r, y+r*0.72], fill=(178, 40, 58, 235),
                  outline=(120, 22, 40, 255), width=3)
    paste_ov(img, ov, blur=1)
    immune_cell(img, 1030, 540, 118, seed=7)
    immune_cell(img, 1180, 680, 72, seed=9)
    caption(img, 1063, 842, 'makrofag patroli darah', 27)
    # brain panel
    panel(img, [1366, 196, 1992, 900], fill=(16, 10, 30))
    caption(img, 1679, 248, 'OTAK + BATANG OTAK', 34, (255, 190, 215))
    brain(img, 1679, 520, 300, infection=0.45)
    caption(img, 1679, 842, 'hemisfer menyatu · sulcus · batang otak', 26)
    # dog panel wide bottom
    panel(img, [56, 936, 1330, 1470], fill=(14, 18, 28))
    caption(img, 693, 988, 'ANJING LIAR — clay #4A3B32 · mata #F6AD55', 31,
            (246, 197, 120))
    # alley hint stripes
    ov, d = overlay(img); rnd = random.Random(3)
    for i in range(12):
        x = 110+i*102
        d.line([(x, 1040), (x, 1400)], fill=(70, 90, 115, 90), width=4)
    d.ellipse([180, 1340, 1220, 1420], fill=(70, 110, 140, 90))
    paste_ov(img, ov, blur=2)
    dog(img, 660, 1235, 350, flip=1, lunge=0.7)
    # nerve mini panel
    panel(img, [1366, 936, 1992, 1470], fill=(8, 24, 30))
    caption(img, 1679, 988, 'JALUR SARAF (AXON HIGHWAY)', 31, (170, 255, 242))
    # horizontal nerve + virus + shield
    ov, d = overlay(img)
    d.rounded_rectangle([1420, 1160, 1940, 1252], radius=46, fill=(8, 60, 70, 255),
                        outline=(0, 245, 212, 230), width=5)
    for x in range(1480, 1930, 84):
        d.arc([x-40, 1160, x+40, 1252], start=90, end=270, fill=(140, 255, 240, 180), width=6)
    for i in range(3):
        rr = 66+i*32
        d.arc([1760-rr, 1206-rr, 1760+rr, 1206+rr], start=105, end=255,
              fill=(255, 209, 102, 240-i*55), width=10-i*2)
    paste_ov(img, ov, blur=1)
    virus(img, 1565, 1206, 190, angle=0, pulse=0.3)
    caption(img, 1679, 1396, 'cyan #00F5D4 · perisai antibodi emas', 27)
    img.save(os.path.join(BASE, 'entity_virus_brain.png'))
    return img

def _still_job(n):
    img = SCENES[n](PEAK_T[n])
    img.save(os.path.join(BASE, 'stills', f'S{n:02d}.png'))
    return n

def stills():
    os.makedirs(os.path.join(BASE, 'stills'), exist_ok=True)
    with Pool(4) as pool:
        results = pool.map(_still_job, range(1, 19))
    thumbs = [(n, Image.open(os.path.join(BASE, 'stills', f'S{n:02d}.png')).resize((360, 640), Image.LANCZOS)) for n in range(1, 19)]
    print('stills done', results)
    # contact sheet 6x3
    cw, ch, pad, lab = 360, 640, 18, 44
    sheet = Image.new('RGB', (6*cw+7*pad, 3*(ch+lab)+4*pad), (10, 14, 22))
    d = ImageDraw.Draw(sheet)
    for i, (n, th) in enumerate(thumbs):
        x = pad+(i % 6)*(cw+pad); y = pad+(i//6)*(ch+lab+pad)
        sheet.paste(th, (x, y))
        d.text((x+cw/2, y+ch+lab/2), f'S{n:02d}', font=font(30), fill=(240, 246, 252),
               anchor='mm')
    sheet.save(os.path.join(BASE, 'contact-sheet-18.jpg'), quality=90)
    print('contact sheet done', sheet.size)

# Babak 1 timing VO terukur (VO final 113,360 dtk): 21,800 dtk = 654 frame
# S01 F0000-F0186 (187f, 0-6,22s) S02 F0187-F0305 (119f, 6,22-10,20s)
# S03 F0306-F0504 (199f, 10,20-16,82s) S04 F0505-F0653 (149f, 16,82-21,80s)
BABAK1 = [(1, 187), (2, 119), (3, 199), (4, 149)]

def _frame_job(args):
    idx, shot, t = args
    img = SCENES[shot](t)
    path = os.path.join(BASE, 'preview-frames', f'F{idx:04d}.jpg')
    img.save(path, quality=92)
    return idx

def preview_frames():
    os.makedirs(os.path.join(BASE, 'preview-frames'), exist_ok=True)
    jobs = []; idx = 0
    for shot, count in BABAK1:
        for i in range(count):
            jobs.append((idx, shot, i/max(1, count-1)))
            idx += 1
    assert idx == 654, idx
    with Pool(4) as pool:
        for done, _ in enumerate(pool.imap_unordered(_frame_job, jobs), 1):
            if done % 60 == 0 or done == 654:
                print(f'preview frames {done}/654', flush=True)
    print('preview frames complete: 654')

# Full timeline 3402 frame (VO 113.360s): shot starts from sentence timings.
FULL_STARTS = {1:0,2:187,3:306,4:505,5:654,6:781,7:898,8:1048,9:1352,10:1562,
               11:1702,12:1908,13:2094,14:2365,15:2561,16:2751,17:3021,18:3226}
FULL_END = 3402
def full_count(shot):
    nxt = FULL_STARTS.get(shot+1, FULL_END)
    return nxt - FULL_STARTS[shot]
def _full_frame_job(args):
    idx, shot, t = args
    img = SCENES[shot](t)
    path = os.path.join(BASE, 'full-frames', f'F{idx:04d}.jpg')
    img.save(path, quality=92)
    return idx
def full_shot(shot):
    os.makedirs(os.path.join(BASE, 'full-frames'), exist_ok=True)
    count = full_count(shot); start = FULL_STARTS[shot]
    jobs = [(start+i, shot, i/max(1, count-1)) for i in range(count)]
    with Pool(4) as pool:
        list(pool.imap_unordered(_full_frame_job, jobs))
    print('full shot', shot, 'frames', count, 'start', start, flush=True)

if __name__ == '__main__':
    what = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if what in ('sheets', 'all'):
        sheet_subjek(); print('sheet subjek')
        sheet_medis(); print('sheet medis')
        sheet_entity(); print('sheet entity')
    if what in ('stills', 'all'):
        stills()
    if what in ('preview', 'all'):
        preview_frames()
    if what == 'still-one':
        n=int(sys.argv[2]); os.makedirs(os.path.join(BASE,'stills'),exist_ok=True); print('still',_still_job(n))
    if what == 'full-shot':
        full_shot(int(sys.argv[2]))
    if what == 'preview-shot':
        shot=int(sys.argv[2]); os.makedirs(os.path.join(BASE,'preview-frames'),exist_ok=True)
        starts={1:0,2:187,3:306,4:505}; counts=dict(BABAK1); jobs=[]
        for i in range(counts[shot]): jobs.append((starts[shot]+i,shot,i/max(1,counts[shot]-1)))
        with Pool(4) as pool: list(pool.imap_unordered(_frame_job,jobs))
        print('preview shot',shot,'frames',len(jobs))

