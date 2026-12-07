"""Macro / graphic kit: brain, organs, skin layers, nerve, blood, body map."""
import math, random
from PIL import Image, ImageDraw, ImageFilter
from core import *
from chars import draw_virus

def particles(img,t,n=60,col=(255,220,200),seed=3,box=None):
    d=ImageDraw.Draw(img,'RGBA'); rng=random.Random(seed)
    box=box or (0,0,SW,SH)
    for i in range(n):
        x=box[0]+(rng.uniform(0,box[2]-box[0])+t*rng.uniform(8,30))%(box[2]-box[0])
        y=box[1]+(rng.uniform(0,box[3]-box[1])-t*rng.uniform(6,22))%(box[3]-box[1])
        r=rng.uniform(2,7); a=rng.randint(50,170)
        ellipse(d,(x,y),r,r,fill=col+(a,))
def brain(img,c,R,t=0,infect=0.0,mint=True):
    """One hemisphere-ish brain with gyri, cerebellum, brainstem."""
    d=ImageDraw.Draw(img,'RGBA'); x,y=c
    base=mix((150,235,205) if mint else (217,160,166),(190,80,90),infect)
    dark=mix(shade(base,0.62),(110,30,44),infect)
    glow(img,c,int(R*1.5),mix((80,230,190),(255,70,80),infect),90)
    d=ImageDraw.Draw(img,'RGBA')
    # brainstem first (behind, lower center)
    stem=[(x-0.16*R,y+0.52*R),(x+0.20*R,y+0.52*R),(x+0.10*R,y+1.28*R),(x-0.08*R,y+1.28*R)]
    d.polygon(stem,fill=shade(base,0.9)+(255,)); d.line(stem+[stem[0]],fill=dark+(255,),width=6,joint="curve")
    for i in range(4):
        yy=y+(0.68+i*0.16)*R; d.line([(x-0.12*R,yy),(x+0.15*R,yy)],fill=dark+(180,),width=5)
    # cerebellum lower right with horizontal stripes
    ellipse(d,(x+0.52*R,y+0.66*R),0.42*R,0.30*R,fill=shade(base,0.94)+(255,),outline=dark+(255,),width=6)
    for i in range(5):
        yy=y+(0.48+i*0.10)*R
        d.arc([x+0.14*R,yy-0.10*R,x+0.90*R,yy+0.16*R],start=15,end=165,fill=dark+(200,),width=5)
    # main blob (slightly flattened, temporal lobe bulge)
    pts=[]
    for i in range(72):
        ang=i/72*2*math.pi
        rr=R*(1+0.05*math.sin(ang*5+1.2)+0.03*math.sin(ang*9))
        px=x+math.cos(ang)*rr*1.02; py=y+math.sin(ang)*rr*0.84
        if math.sin(ang)>0.55: py+=0.10*R*math.sin(ang)  # lower bulge
        pts.append((px,py))
    d.polygon(pts,fill=base+(255,)); d.line(pts+[pts[0]],fill=dark+(255,),width=8,joint="curve")
    # longitudinal fissure
    d.line(bez3((x-0.06*R,y-0.80*R),(x+0.10*R,y-0.34*R),(x-0.10*R,y+0.16*R),(x+0.02*R,y+0.62*R),30),fill=dark+(255,),width=int(R*0.045))
    # gyri: wandering ridges clipped roughly by radius check
    rng=random.Random(17)
    for i in range(46):
        ang=rng.uniform(0,2*math.pi); rr=rng.uniform(0.18,0.82)*R
        gx,gy=x+math.cos(ang)*rr,y+math.sin(ang)*rr*0.8
        if abs(gx-x)<0.10*R: gx+=0.16*R
        length=rng.uniform(0.20,0.42)*R; a0=rng.uniform(0,2*math.pi)
        p=[(gx,gy)]
        for s in range(5):
            a0+=rng.uniform(-0.9,0.9)
            p.append((p[-1][0]+math.cos(a0)*length/5,p[-1][1]+math.sin(a0)*length/5*0.8))
        # keep inside
        p=[(px,py) for px,py in p if ((px-x)/R)**2+((py-y)/(R*0.84))**2<0.92]
        if len(p)>2:
            stroke(d,p,R*0.040,R*0.040,dark+(185,))
            stroke(d,[(px-3,py-5) for px,py in p],R*0.026,R*0.026,shade(base,1.22)+(200,))
    # wet specular
    ellipse(d,(x-0.42*R,y-0.46*R),0.20*R,0.10*R,fill=(255,255,255,64))
    # infection filaments from brainstem upward
    if infect>0:
        rng=random.Random(23)
        for i in range(int(26*infect)+4):
            ang=-math.pi/2+rng.uniform(-1.25,1.25)
            length=R*rng.uniform(0.4,1.15)*infect
            sx,sy=x+0.02*R,y+0.72*R
            pts=[(sx,sy)]
            for s in range(6):
                tt=(s+1)/6
                pts.append((sx+math.cos(ang)*length*tt+math.sin(tt*9+i)*R*0.05,
                            sy+math.sin(ang)*length*tt))
            stroke(d,pts,7,2,(220,40,52,235))
            ellipse(d,pts[-1],7,7,fill=(255,90,95,255))
    return (x+0.02*R,y+0.86*R)  # brainstem point
def organ_heart(d,c,s,t=0):
    x,y=c; beat=1+0.07*max(0,math.sin(t*7.4))
    pts=bez3((x,y+0.72*s*beat),(x-1.05*s*beat,y-0.05*s),(x-0.72*s,y-0.78*s),(x-0.30*s,y-0.62*s),24)
    pts+=bez3((x-0.30*s,y-0.62*s),(x-0.10*s,y-0.42*s),(x+0.10*s,y-0.42*s),(x+0.30*s,y-0.62*s),14)
    pts+=bez3((x+0.30*s,y-0.62*s),(x+0.72*s,y-0.78*s),(x+1.05*s*beat,y-0.05*s),(x,y+0.72*s*beat),24)
    d.polygon(pts,fill=(214,52,64,255)); d.line(pts+[pts[0]],fill=(120,20,32,255),width=int(s*0.07),joint="curve")
    d.line(bez((x-0.34*s,y-0.34*s),(x-0.52*s,y+0.06*s),(x-0.20*s,y+0.42*s),16),fill=(255,170,170,220),width=int(s*0.11))
    for dx,col in [(-0.34,(190,44,58)),(0.0,(226,80,86)),(0.34,(190,44,58))]:
        d.rectangle([x+dx*s-0.11*s,y-1.02*s,x+dx*s+0.11*s,y-0.58*s],fill=col+(255,),outline=(120,20,32,255),width=4)
def organ_lungs(d,c,s,t=0):
    x,y=c; br=1+0.05*math.sin(t*2.4)
    for side in (-1,1):
        pts=bez3((x+side*0.18*s,y-0.78*s),(x+side*1.02*s*br,y-0.62*s),(x+side*1.06*s*br,y+0.42*s),(x+side*0.62*s,y+0.82*s),24)
        pts+=bez3((x+side*0.62*s,y+0.82*s),(x+side*0.24*s,y+0.72*s),(x+side*0.16*s,y+0.1*s),(x+side*0.18*s,y-0.78*s),20)
        d.polygon(pts,fill=(238,150,158,255)); d.line(pts+[pts[0]],fill=(160,74,88,255),width=int(s*0.06),joint="curve")
        for i in range(4):
            yy=y+(-0.4+i*0.32)*s
            d.line(bez((x+side*0.30*s,yy),(x+side*0.66*s,yy+0.08*s),(x+side*0.88*s,yy-0.04*s),12),fill=(200,104,118,220),width=int(s*0.05))
    d.line([(x,y-1.0*s),(x,y-0.3*s)],fill=(220,190,180,255),width=int(s*0.20))
    d.line([(x,y-0.34*s),(x-0.4*s,y-0.02*s)],fill=(220,190,180,255),width=int(s*0.12))
    d.line([(x,y-0.34*s),(x+0.4*s,y-0.02*s)],fill=(220,190,180,255),width=int(s*0.12))
def organ_liver(d,c,s,t=0):
    x,y=c
    pts=bez3((x-1.05*s,y-0.3*s),(x-0.5*s,y-0.78*s),(x+0.7*s,y-0.66*s),(x+1.05*s,y-0.1*s),24)
    pts+=bez3((x+1.05*s,y-0.1*s),(x+0.6*s,y+0.52*s),(x-0.6*s,y+0.62*s),(x-1.05*s,y-0.3*s),24)
    d.polygon(pts,fill=(156,72,58,255)); d.line(pts+[pts[0]],fill=(96,40,34,255),width=int(s*0.07),joint="curve")
    d.line(bez((x-0.7*s,y-0.34*s),(x,y-0.56*s),(x+0.66*s,y-0.36*s),18),fill=(220,150,130,220),width=int(s*0.10))
    ellipse(d,(x+0.34*s,y+0.36*s),0.20*s,0.30*s,fill=(110,170,90,255),outline=(70,110,56,255),width=4)
def organ_kidneys(d,c,s,t=0):
    x,y=c
    for side in (-1,1):
        pts=[]
        for i in range(40):
            ang=i/40*2*math.pi
            rr=0.62*s*(1-0.28*math.cos(ang)*side)
            pts.append((x+side*0.72*s+math.cos(ang)*rr*0.72,y+math.sin(ang)*rr))
        d.polygon(pts,fill=(172,58,72,255)); d.line(pts+[pts[0]],fill=(110,30,44,255),width=int(s*0.06),joint="curve")
        ellipse(d,(x+side*0.66*s,y),0.20*s,0.34*s,fill=(226,150,150,255))
    d.line([(x,y-0.9*s),(x,y+0.9*s)],fill=(214,52,64,255),width=int(s*0.16))
    d.line([(x+0.22*s,y-0.9*s),(x+0.22*s,y+0.9*s)],fill=(70,110,200,255),width=int(s*0.14))
def body_silhouette(img,c,H,alpha_v=120,outline=(190,240,230),fill=(70,120,140)):
    """Front body outline (head+torso+arms+legs) translucent."""
    lay=layer(); d=ImageDraw.Draw(lay,'RGBA'); x,y=c  # y = head center
    pts=[]
    # outline path clockwise starting head top
    ellipse(d,(x,y),0.5*H,0.52*H,fill=fill+(alpha_v,),outline=outline+(255,),width=7)
    torso=[(x-0.42*H,y+0.44*H),(x+0.42*H,y+0.44*H),(x+0.34*H,y+1.72*H),(x-0.34*H,y+1.72*H)]
    d.polygon(torso,fill=fill+(alpha_v,)); d.line(torso+[torso[0]],fill=outline+(255,),width=7,joint="curve")
    for side in (-1,1):
        arm=bez3((x+side*0.42*H,y+0.56*H),(x+side*0.72*H,y+1.05*H),(x+side*0.66*H,y+1.62*H),(x+side*0.58*H,y+1.98*H),20)
        stroke(d,arm,0.30*H,0.22*H,fill+(alpha_v,))
        stroke(d,arm,0.30*H,0.22*H,outline+(0,)) if False else None
        leg=bez3((x+side*0.20*H,y+1.70*H),(x+side*0.30*H,y+2.35*H),(x+side*0.27*H,y+2.95*H),(x+side*0.30*H,y+3.42*H),20)
        stroke(d,leg,0.36*H,0.24*H,fill+(alpha_v,))
        ellipse(d,(x+side*0.38*H,y+3.48*H),0.24*H,0.10*H,fill=fill+(alpha_v,),outline=outline+(255,),width=5)
    img.alpha_composite(lay,(0,0))
    return lay
def skin_layers(img,t=0,focus_y=0.5):
    """Cross-section: epidermis/dermis/fat/muscle/nerve bands with texture."""
    d=ImageDraw.Draw(img,'RGBA')
    bands=[(0.00,0.16,(232,199,166),'EPIDERMIS'),(0.16,0.42,(238,158,152),'DERMIS'),
           (0.42,0.62,(246,214,120),'LEMAK'),(0.62,1.00,(196,72,72),'OTOT')]
    rng=random.Random(31)
    for y0f,y1f,col,name in bands:
        y0,y1=y0f*SH,y1f*SH
        # wavy boundary
        pts=[(i*SW/24,y0+math.sin(i*1.3+y0f*20)*16) for i in range(25)]
        pts+=[(SW,y1),(0,y1)]
        d.polygon(pts,fill=col+(255,))
        # texture per band
        if name=='EPIDERMIS':
            for _ in range(240):
                x=rng.uniform(0,SW); y=rng.uniform(y0+8,y1-8)
                ellipse(d,(x,y),rng.uniform(3,7),rng.uniform(2,4),fill=shade(col,0.86)+(200,))
            for _ in range(46):  # hairs
                x=rng.uniform(0,SW); y=y0+math.sin(x/SW*24*1.3)*16
                d.line(bez((x,y+26),(x+16,y-40),(x+44,y-96),12),fill=(70,52,40,255),width=6)
            # scar mark top center
            for off in (-26,20):
                d.line([(SW/2-70,y0+96+off),(SW/2+70,y0+126+off)],fill=(196,90,90,255),width=11)
        elif name=='DERMIS':
            for _ in range(90):
                x,y=rng.uniform(0,SW),rng.uniform(y0+16,y1-16)
                pts2=bez((x-70,y),(x,y+rng.uniform(-36,36)),(x+70,y+rng.uniform(-20,20)),14)
                d.line(pts2,fill=(255,205,198,190),width=7)
            for _ in range(16):  # capillaries
                x,y=rng.uniform(0,SW),rng.uniform(y0+30,y1-30)
                d.line(bez((x,y),(x+50,y+44),(x+18,y+96),12),fill=(206,52,64,220),width=9)
        elif name=='LEMAK':
            for _ in range(120):
                x,y=rng.uniform(0,SW),rng.uniform(y0+20,y1-20); r=rng.uniform(24,58)
                ellipse(d,(x,y),r,r*0.8,fill=(252,230,150,255),outline=(222,186,96,255),width=5)
                ellipse(d,(x-r*0.3,y-r*0.3),r*0.3,r*0.2,fill=(255,250,220,200))
        else:
            for i in range(26):
                yy=y0+26+i*(y1-y0-40)/25
                pts2=[(j*SW/20,yy+math.sin(j*1.1+i)*13) for j in range(21)]
                d.line(pts2,fill=(226,110,104,220) if i%2 else (168,50,54,220),width=13)
            for _ in range(24):
                x,y=rng.uniform(0,SW),rng.uniform(y0+30,y1-30)
                ellipse(d,(x,y),rng.uniform(8,20),rng.uniform(5,10),fill=(240,150,142,180))
    # nerve cord running through muscle (beaded)
    pts=bez3((-60,SH*0.86),(SW*0.34,SH*0.74),(SW*0.66,SH*0.90),(SW+60,SH*0.78),40)
    stroke(d,pts,64,64,(246,238,200,255))
    for i in range(0,len(pts),2):
        ellipse(d,pts[i],40,34,fill=(252,246,216,255),outline=(214,196,140,255),width=5)
    stroke(d,pts,14,14,(190,170,110,255))
    # labels right side small
    for y0f,y1f,col,name in bands:
        yy=(y0f+y1f)/2*SH
        rrect(d,[SW-420,yy-34,SW-150,yy+34],14,fill=(20,20,28,168))
        text_c(d,(SW-285,yy),name,34,(255,244,230))
def nerve_tunnel(img,t=0,prog=0.0):
    """Perspective tunnel of myelin beads."""
    img.alpha_composite(grad(SW,SH,(24,34,58),(12,18,34)),(0,0))
    cx,cy=SW/2,SH*0.46
    glow(img,(cx,cy),520,(120,200,255),110)
    d=ImageDraw.Draw(img,'RGBA')
    for i in range(15):
        tt=i/14; r=lerp(760,120,tt**1.25)
        offx=math.sin(tt*4+t*0.7)*70*(1-tt); offy=math.cos(tt*3)*40*(1-tt)
        col=mix((246,238,200),(150,190,230),tt)
        d.ellipse([cx+offx-r,cy+offy-r*0.92,cx+offx+r,cy+offy+r*0.92],outline=col+(255,),width=int(lerp(64,16,tt)))
        # bead bumps
        for a in range(10):
            ang=a*2*math.pi/10+tt*2
            bx,by=cx+offx+math.cos(ang)*r,cy+offy+math.sin(ang)*r*0.92
            ellipse(d,(bx,by),lerp(54,14,tt),lerp(44,12,tt),fill=col+(235,),outline=shade(col,0.72)+(255,),width=4)
    glow(img,(cx,cy),300,(190,230,255),150)
    particles(img,t,80,(170,220,255),seed=37)
def blood_vessel(img,t=0):
    img.alpha_composite(grad(SW,SH,(92,24,34),(52,12,22)),(0,0))
    d=ImageDraw.Draw(img,'RGBA')
    # vessel walls top/bottom wavy
    for side,base in [(0,240),(1,SH-240)]:
        pts=[(i*SW/24,base+math.sin(i*1.2+t)*34*(1 if side==0 else -1)) for i in range(25)]
        pts2=[(SW,0 if side==0 else SH),(0,0 if side==0 else SH)]
        d.polygon(pts+pts2,fill=(150,52,62,255))
        d.line(pts,fill=(226,130,138,255),width=14)
        for i in range(18):
            x=i*SW/17; y=base+( -70 if side==0 else 70)+math.sin(i*2.1)*26
            ellipse(d,(x,y),52,30,fill=(176,74,86,255),outline=(120,40,52,255),width=4)
    # RBC stream
    rng=random.Random(43)
    for i in range(64):
        speed=rng.uniform(160,340); x=(rng.uniform(0,SW)+t*speed)%(SW+240)-120
        y=SH*0.5+rng.uniform(-560,560); r=rng.uniform(42,86)
        if abs(y-SH*0.5)<130 and rng.random()<0.6: continue
        ellipse(d,(x,y),r,r*0.78,fill=(206,52,64,255),outline=(140,28,40,255),width=5)
        ellipse(d,(x,y),r*0.46,r*0.34,fill=(238,130,132,255))
        ellipse(d,(x-r*0.3,y-r*0.3),r*0.24,r*0.13,fill=(255,190,190,200))
    for i in range(20):  # platelets
        x=(rng.uniform(0,SW)+t*220)%SW; y=rng.uniform(420,SH-420)
        ellipse(d,(x,y),17,13,fill=(250,214,150,255),outline=(210,170,100,255),width=3)
    particles(img,t,40,(255,180,170),seed=47)
def immune_cell(img,c,R,t=0,angle=0):
    d=ImageDraw.Draw(img,'RGBA'); x,y=c
    shadow(d,(x,y+R*0.92),R*0.8,R*0.18,80)
    # wobbly blob
    pts=[]
    for i in range(44):
        ang=i/44*2*math.pi; rr=R*(1+0.07*math.sin(ang*5+t*4))
        pts.append((x+math.cos(ang)*rr,y+math.sin(ang)*rr*0.92))
    d.polygon(pts,fill=(248,248,244,255)); d.line(pts+[pts[0]],fill=(150,160,170,255),width=6,joint="curve")
    ellipse(d,(x-R*0.16,y+R*0.10),R*0.40,R*0.34,fill=(196,170,226,255))  # nucleus
    ellipse(d,(x+R*0.30,y-R*0.28),R*0.18,R*0.15,fill=(226,214,246,255))
    # cap
    d.pieslice([x-R*0.72,y-R*1.12,x+R*0.72,y-R*0.06],start=180,end=360,fill=(36,70,120,255),outline=INK+(255,),width=5)
    d.rectangle([x-R*0.86,y-R*0.62,x+R*0.86,y-R*0.46],fill=(24,50,90,255),outline=INK+(255,),width=4)
    ellipse(d,(x,y-R*0.86),R*0.16,R*0.16,fill=(250,200,60,255),outline=INK+(255,),width=3)
    # eyes looking angle
    for dx in (-0.24,0.24):
        ellipse(d,(x+dx*R,y-R*0.10),R*0.10,R*0.12,fill=(255,255,255,255),outline=INK+(255,),width=3)
        ellipse(d,(x+dx*R+math.cos(angle)*R*0.05,y-R*0.10+math.sin(angle)*R*0.05),R*0.045,R*0.045,fill=INK+(255,))
    # flashlight + beam (drawn by caller for layering; here small)
    hx,hy=x+R*0.86,y+R*0.34
    d.polygon([(hx-14,hy-30),(hx+52,hy-16),(hx+52,hy+30),(hx-14,hy+40)],fill=(60,64,72,255),outline=INK+(255,))
    ellipse(d,(hx+56,hy+7),16,26,fill=(255,240,180,255),outline=INK+(255,),width=3)
    return (hx+60,hy+7)
def flashlight_beam(img,src,angle,length=760,spread=0.30,a=110):
    lay=layer(); d=ImageDraw.Draw(lay,'RGBA')
    p1=(src[0]+math.cos(angle-spread)*length,src[1]+math.sin(angle-spread)*length)
    p2=(src[0]+math.cos(angle+spread)*length,src[1]+math.sin(angle+spread)*length)
    d.polygon([src,p1,p2],fill=(255,236,170,a))
    lay=lay.filter(ImageFilter.GaussianBlur(26))
    img.alpha_composite(lay,(0,0))
def antibody(img,c,s,t=0,angle=0):
    """Y-shaped hansip antibody with cap."""
    lay=Image.new("RGBA",(int(s*3),int(s*3)),(0,0,0,0)); d=ImageDraw.Draw(lay,'RGBA')
    cx,cy=s*1.5,s*1.5
    col=(56,214,176)
    stroke(d,[(cx,cy+s*0.85),(cx,cy)],s*0.34,s*0.30,col+(255,))
    stroke(d,[(cx,cy),(cx-s*0.62,cy-s*0.72)],s*0.30,s*0.24,col+(255,))
    stroke(d,[(cx,cy),(cx+s*0.62,cy-s*0.72)],s*0.30,s*0.24,col+(255,))
    for ex,ey in [(cx-s*0.62,cy-s*0.72),(cx+s*0.62,cy-s*0.72)]:
        ellipse(d,(ex,ey),s*0.20,s*0.20,fill=(255,240,180,255),outline=INK+(255,),width=4)
    # cap at junction + eyes
    d.pieslice([cx-s*0.34,cy-s*0.52,cx+s*0.34,cy+s*0.10],start=180,end=360,fill=(36,70,120,255),outline=INK+(255,),width=4)
    for dx in (-0.13,0.13): ellipse(d,(cx+dx*s,cy+s*0.10),s*0.05,s*0.05,fill=INK+(255,))
    lay=lay.rotate(-angle,expand=False,resample=Image.BICUBIC)
    img.alpha_composite(lay,(int(c[0]-s*1.5),int(c[1]-s*1.5)))
def calf_insert(img,c,H,t=0,wound=1.0,glow_w=False,shoe_col=(58,140,74),sock=False,skin=(241,228,211)):
    """Detailed calf plate: skin leg diagonal, two scratches left calf."""
    d=ImageDraw.Draw(img,'RGBA'); x,y=c
    # leg capsule diagonal
    pts=bez3((x-0.38*H,y-1.5*H),(x+0.52*H,y-0.9*H),(x+0.46*H,y+0.7*H),(x+0.24*H,y+1.35*H),26)
    pts+=bez3((x-0.34*H,y+1.35*H),(x-0.54*H,y+0.6*H),(x-0.58*H,y-0.7*H),(x-0.38*H,y-1.5*H),26)
    d.polygon(pts,fill=skin+(255,)); d.line(pts+[pts[0]],fill=INK+(255,),width=int(H*0.035),joint="curve")
    # calf muscle shading + pores + hair
    ellipse(d,(x+0.18*H,y-0.55*H),0.34*H,0.62*H,fill=shade(skin,0.93)+(255,))
    rng=random.Random(53)
    for _ in range(90):
        px,py=x+rng.uniform(-0.55,0.55)*H,y+rng.uniform(-1.3,1.1)*H
        ellipse(d,(px,py),4,3,fill=shade(skin,0.82)+(160,))
    for _ in range(26):
        px,py=x+rng.uniform(-0.5,0.5)*H,y+rng.uniform(-1.2,0.9)*H
        d.line([(px,py),(px+14,py-30)],fill=(90,70,56,190),width=4)
    if sock:
        d.polygon([(x-0.52*H,y+0.92*H),(x+0.48*H,y+0.86*H),(x+0.38*H,y+1.38*H),(x-0.44*H,y+1.38*H)],fill=(250,250,248,255),outline=INK+(255,))
        d.line([(x-0.52*H,y+1.02*H),(x+0.48*H,y+0.96*H)],fill=(215,38,61,255),width=int(H*0.05))
    # shoe at bottom
    d.polygon([(x-0.46*H,y+1.34*H),(x+0.34*H,y+1.30*H),(x+0.86*H,y+1.52*H),(x+0.84*H,y+1.72*H),(x-0.48*H,y+1.72*H)],fill=shoe_col+(255,),outline=INK+(255,))
    d.rectangle([x-0.48*H,y+1.60*H,x+0.84*H,y+1.72*H],fill=(250,250,248,255),outline=INK+(255,))
    # scratches
    if glow_w: glow(img,(x,y+0.55*H),int(0.62*H),(255,70,80),130); d=ImageDraw.Draw(img,'RGBA')
    a=int(255*wound)
    for off in (-0.10,0.10):
        pts2=bez((x-0.30*H,y+(0.48+off)*H),(x,y+(0.60+off)*H),(x+0.32*H,y+(0.52+off)*H),16)
        stroke(d,pts2,H*0.055,H*0.04,(200,44,54,a))
        stroke(d,[(px,py-8) for px,py in pts2],H*0.02,H*0.02,(255,170,170,a))
    if glow_w:
        rng=random.Random(int(t*9)%71)
        for i in range(26):
            ang=rng.uniform(0,2*math.pi); rr=rng.uniform(0.2,0.62)*H
            px,py=x+math.cos(ang)*rr,y+0.55*H+math.sin(ang)*rr*0.7
            d.line([(px-12,py),(px+12,py)],fill=(255,220,120,230),width=5)
            d.line([(px,py-12),(px,py+12)],fill=(255,220,120,230),width=5)
def body_map(img,t=0,prog=0.5,blocked=False):
    """Silhouette map with glowing nerve path calf->brain, ruler marks."""
    img.alpha_composite(grad(SW,SH,(20,34,52),(14,24,40)),(0,0))
    particles(img,t,50,(140,220,210),seed=59)
    cx,top=SW/2-40,330; H=430
    body_silhouette(img,(cx,top),H,alpha_v=110)
    d=ImageDraw.Draw(img,'RGBA')
    # brain mint in head
    brain(img,(cx,top),150,t,infect=0 if blocked else prog*0.4)
    d=ImageDraw.Draw(img,'RGBA')
    # nerve path points: left calf (screen right? anatomical left = viewer's right when facing) -> knee->hip->spine->brain
    # Plan: wound left calf; in front view left leg is viewer right. Path on viewer-right leg.
    path=[(cx+0.30*H,top+3.18*H),(cx+0.28*H,top+2.55*H),(cx+0.20*H,top+1.78*H),
          (cx+0.05*H,top+1.30*H),(cx,top+0.85*H),(cx,top+0.42*H),(cx,top+0.16*H)]
    # full faint path
    pts=[]
    for i in range(len(path)-1):
        pts+=bez(path[i],((path[i][0]+path[i+1][0])/2+24,(path[i][1]+path[i+1][1])/2),path[i+1],18)
    stroke(d,pts,17,17,(120,200,220,150))
    # traveled portion
    n=int(len(pts)*clamp(prog))
    if n>2:
        stroke(d,pts[:n],21,21,(255,90,95,255))
        glow(img,pts[n-1],120,(255,80,90),150); d=ImageDraw.Draw(img,'RGBA')
    # ruler right side with 2CM ticks
    rx=cx+0.78*H
    d.line([(rx,top+0.2*H),(rx,top+3.3*H)],fill=(240,230,200,255),width=10)
    for i in range(13):
        yy=top+0.2*H+i*(3.1*H/12); long=i%3==0
        d.line([(rx,yy),(rx+(64 if long else 36),yy)],fill=(240,230,200,255),width=7)
    rrect(d,[rx-256,top+1.28*H,rx-6,top+1.66*H],16,fill=(196,48,52,255),outline=INK+(255,),width=5)
    text_c(d,(rx-131,top+1.47*H),"2 CM/HARI",42,(255,255,255))
    # calendar ticks left
    for i in range(3):
        yy=top+0.7*H+i*0.72*H
        rrect(d,[150,yy,340,yy+150],14,fill=(250,248,240,255),outline=INK+(255,),width=5)
        d.rectangle([150,yy,340,yy+46],fill=(196,48,52,255))
        text_c(d,(245,yy+96),f"BULAN {i+1}",38,(30,30,38))
    return pts[min(n,len(pts)-1)] if pts else (cx,top)
