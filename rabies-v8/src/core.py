"""Rabies V8 core drawing helpers. All assets procedural, from scratch."""
import math, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import numpy as np

W,H=1080,1920
SW,SH=1296,2304  # scene canvas 1.2x for camera crop
OX,OY=(SW-W)//2,(SH-H)//2
INK=(21,21,27); SKIN=(247,244,238)
FONT_B="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_R="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_S="/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
_fonts={}
def font(size,bold=True,serif=False):
    k=(size,bold,serif)
    if k not in _fonts:
        _fonts[k]=ImageFont.truetype(FONT_S if serif else (FONT_B if bold else FONT_R),size)
    return _fonts[k]
def clamp(v,a=0.0,b=1.0): return a if v<a else b if v>b else v
def lerp(a,b,t): return a+(b-a)*t
def ease(t): t=clamp(t); return t*t*(3-2*t)
def easeo(t): t=clamp(t); return 1-(1-t)**3
def seg(t,a,b): return clamp((t-a)/(b-a)) if b>a else (1.0 if t>=b else 0.0)
def mix(c1,c2,t): return tuple(int(lerp(c1[i],c2[i],clamp(t))) for i in range(3))
def shade(c,f): return tuple(max(0,min(255,int(v*f))) for v in c)
def alpha(c,a): return (c[0],c[1],c[2],int(a))
def layer(): return Image.new("RGBA",(SW,SH),(0,0,0,0))
def bez(p0,p1,p2,n=24):
    pts=[]
    for i in range(n+1):
        t=i/n; u=1-t
        pts.append((u*u*p0[0]+2*u*t*p1[0]+t*t*p2[0], u*u*p0[1]+2*u*t*p1[1]+t*t*p2[1]))
    return pts
def bez3(p0,p1,p2,p3,n=32):
    pts=[]
    for i in range(n+1):
        t=i/n; u=1-t
        pts.append((u**3*p0[0]+3*u*u*t*p1[0]+3*u*t*t*p2[0]+t**3*p3[0],
                    u**3*p0[1]+3*u*u*t*p1[1]+3*u*t*t*p2[1]+t**3*p3[1]))
    return pts
def stroke(d,pts,w0,w1=None,col=INK):
    """Tapered round stroke along pts."""
    if w1 is None: w1=w0
    n=len(pts)-1
    for i in range(n):
        t=i/max(1,n-1); w=lerp(w0,w1,t)
        d.line([pts[i],pts[i+1]],fill=col,width=max(1,int(w)))
        r=w/2; x,y=pts[i]; d.ellipse([x-r,y-r,x+r,y+r],fill=col)
    r=w1/2; x,y=pts[-1]; d.ellipse([x-r,y-r,x+r,y+r],fill=col)
def limb(d,p0,p2,bend,w0,w1,col=INK,side=1):
    mx,my=(p0[0]+p2[0])/2,(p0[1]+p2[1])/2
    dx,dy=p2[0]-p0[0],p2[1]-p0[1]; L=math.hypot(dx,dy) or 1
    px,py=-dy/L,dx/L
    p1=(mx+px*bend*L*side,my+py*bend*L*side)
    stroke(d,bez(p0,p1,p2,20),w0,w1,col)
    return p1
def ik(p0,target,l1,l2,bend_side=1):
    dx,dy=target[0]-p0[0],target[1]-p0[1]; dist=math.hypot(dx,dy) or 1
    maxd=(l1+l2)*0.999
    if dist>maxd:
        dx,dy=dx/dist*maxd,dy/dist*maxd; dist=maxd; target=(p0[0]+dx,p0[1]+dy)
    a=(l1*l1-l2*l2+dist*dist)/(2*dist); h=math.sqrt(max(0,l1*l1-a*a))
    ux,uy=dx/dist,dy/dist
    mid=(p0[0]+ux*a,p0[1]+uy*a)
    joint=(mid[0]-uy*h*bend_side,mid[1]+ux*h*bend_side)
    return joint,target
def ellipse(d,c,rx,ry,**kw): d.ellipse([c[0]-rx,c[1]-ry,c[0]+rx,c[1]+ry],**kw)
def rrect(d,box,r,**kw): d.rounded_rectangle(box,radius=r,**kw)
def grad(w,h,top,bottom):
    t=np.linspace(0,1,h)[:,None]
    arr=np.zeros((h,w,3),dtype=np.uint8)
    for i in range(3): arr[:,:,i]=(top[i]*(1-t)+bottom[i]*t).astype(np.uint8)
    return Image.fromarray(arr,"RGB").convert("RGBA")
def radial_glow(size,col,a=160):
    y,x=np.mgrid[0:size,0:size]; c=size/2
    r=np.sqrt((x-c)**2+(y-c)**2)/c
    al=np.clip(1-r,0,1)**2*a
    arr=np.zeros((size,size,4),dtype=np.uint8)
    arr[:,:,0],arr[:,:,1],arr[:,:,2]=col; arr[:,:,3]=al.astype(np.uint8)
    return Image.fromarray(arr,"RGBA")
_glows={}
def glow(img,c,r,col,a=140):
    k=(r,col,a)
    if k not in _glows: _glows[k]=radial_glow(r*2,col,a)
    img.alpha_composite(_glows[k],(int(c[0]-r),int(c[1]-r)))
def vignette(img,strength=0.45):
    y,x=np.mgrid[0:SH,0:SW]
    r=np.sqrt(((x-SW/2)/(SW*0.72))**2+((y-SH/2)/(SH*0.62))**2)
    al=np.clip(r-0.55,0,1)**1.5*255*strength
    arr=np.zeros((SH,SW,4),dtype=np.uint8); arr[:,:,3]=al.astype(np.uint8)
    img.alpha_composite(Image.fromarray(arr,"RGBA"),(0,0))
def grain(img,amt=10,seed=7):
    rng=np.random.default_rng(seed)
    n=rng.integers(-amt,amt+1,(SH//2,SW//2,1)).astype(np.int16)
    base=np.asarray(img.convert("RGB")).astype(np.int16)
    n=np.repeat(np.repeat(n,2,0),2,1)[:SH,:SW]
    out=np.clip(base+n,0,255).astype(np.uint8)
    return Image.fromarray(out,"RGB").convert("RGBA")
def shadow(d,c,rx,ry,a=110):
    ellipse(d,c,rx,ry,fill=(0,0,0,a))
def text_c(d,c,s,size,col=(255,255,255),bold=True,serif=False,stroke_w=0,stroke_col=(10,10,14),anchor="mm"):
    d.text(c,s,font=font(size,bold,serif),fill=col,anchor=anchor,stroke_width=stroke_w,stroke_fill=stroke_col)
def wrap_text(d,c,s,size,maxw,col=(255,255,255),lh=1.15):
    words=s.split(); lines=[]; cur=""
    for wd in words:
        t=(cur+" "+wd).strip()
        if d.textlength(t,font=font(size))<=maxw: cur=t
        else: lines.append(cur); cur=wd
    if cur: lines.append(cur)
    y=c[1]-(len(lines)-1)*size*lh/2
    for ln in lines:
        text_c(d,(c[0],y),ln,size,col); y+=size*lh
    return lines
# ---------- procedural textures (cached tiles) ----------
_tex={}
def wood_tile(base=(122,84,50),w=512,h=512,plank=86,vertical=True,seed=3):
    k=("wood",base,plank,vertical,seed)
    if k in _tex: return _tex[k]
    rng=random.Random(seed); img=Image.new("RGBA",(w,h),base+(255,)); d=ImageDraw.Draw(img)
    n=(w//plank+1) if vertical else (h//plank+1)
    for i in range(n):
        f=0.82+rng.random()*0.36; col=shade(base,f)
        if vertical: d.rectangle([i*plank,0,(i+1)*plank,h],fill=col+(255,))
        else: d.rectangle([0,i*plank,w,(i+1)*plank],fill=col+(255,))
        for _ in range(26):
            off=rng.random()*plank; dark=shade(base,f*0.72); light=shade(base,f*1.18)
            pts=[]
            for s in range(9):
                wav=math.sin(s*1.7+i)*3+rng.uniform(-2,2)
                if vertical: pts.append((i*plank+off+wav,s*h/8))
                else: pts.append((s*w/8,i*plank+off+wav))
            d.line(pts,fill=(dark if rng.random()<0.6 else light)+(90,),width=2)
        for _ in range(2):
            kx=i*plank+rng.random()*plank; ky=rng.random()*h
            if not vertical: kx,ky=ky,kx
            for r in (9,6,3): ellipse(d,(kx,ky),r,r*0.7,outline=shade(base,0.55)+(160,),width=2)
        if vertical: d.line([(i*plank,0),(i*plank,h)],fill=(30,18,10,255),width=4)
        else: d.line([(0,i*plank),(w,i*plank)],fill=(30,18,10,255),width=4)
    _tex[k]=img; return img
def brick_tile(base=(156,84,62),w=512,h=512,bw=128,bh=54,seed=5,herring=False):
    k=("brick",base,bw,bh,seed,herring)
    if k in _tex: return _tex[k]
    rng=random.Random(seed); img=Image.new("RGBA",(w,h),(96,82,70,255)); d=ImageDraw.Draw(img)
    if herring:
        s=64
        for yy in range(-1,h//s+2):
            for xx in range(-1,w//s+2):
                cx,cy=xx*s+(s//2 if yy%2 else 0),yy*s
                col=shade(base,0.8+rng.random()*0.45)
                if (xx+yy)%2==0: d.rectangle([cx-s//2+2,cy-25,cx+s//2-2,cy+25],fill=col+(255,))
                else: d.rectangle([cx-25,cy-s//2+2,cx+25,cy+s//2-2],fill=col+(255,))
                if rng.random()<0.25: ellipse(d,(cx+rng.uniform(-20,20),cy+rng.uniform(-14,14)),rng.uniform(8,22),rng.uniform(5,12),fill=(70,96,58,110))
    else:
        row=0; y=0
        while y<h:
            off=(bw//2) if row%2 else 0; x=-off
            while x<w:
                col=shade(base,0.78+rng.random()*0.5)
                d.rectangle([x+3,y+3,x+bw-3,y+bh-3],fill=col+(255,))
                for _ in range(14):
                    d.point((x+rng.random()*bw,y+rng.random()*bh),fill=shade(col,0.7)+(255,))
                if rng.random()<0.18:
                    ellipse(d,(x+rng.random()*bw,y+rng.random()*bh),rng.uniform(10,30),rng.uniform(6,14),fill=(210,200,180,90))
                x+=bw
            y+=bh; row+=1
    _tex[k]=img; return img
def tile_tile(base=(232,228,216),w=512,h=512,tw=128,seed=9,grout=(150,148,140)):
    k=("tile",base,tw,seed)
    if k in _tex: return _tex[k]
    rng=random.Random(seed); img=Image.new("RGBA",(w,h),grout+(255,)); d=ImageDraw.Draw(img)
    for yy in range(0,h,tw):
        for xx in range(0,w,tw):
            col=shade(base,0.94+rng.random()*0.1)
            d.rectangle([xx+3,yy+3,xx+tw-3,yy+tw-3],fill=col+(255,))
            d.line([(xx+6,yy+tw-8),(xx+tw-8,yy+6)],fill=(255,255,255,46),width=10)
            for _ in range(8): d.point((xx+rng.random()*tw,yy+rng.random()*tw),fill=shade(col,0.85)+(255,))
    _tex[k]=img; return img
def woven_tile(c1=(196,164,106),c2=(150,116,70),w=384,h=384,s=32,seed=4):
    k=("woven",c1,c2,s)
    if k in _tex: return _tex[k]
    img=Image.new("RGBA",(w,h),c1+(255,)); d=ImageDraw.Draw(img)
    for yy in range(0,h,s):
        for xx in range(0,w,s):
            col=c1 if ((xx//s)+(yy//s))%2==0 else c2
            d.rectangle([xx,yy,xx+s,yy+s],fill=col+(255,))
            for i in range(3):
                if ((xx//s)+(yy//s))%2==0: d.line([(xx,yy+6+i*10),(xx+s,yy+6+i*10)],fill=shade(col,0.8)+(140,),width=3)
                else: d.line([(xx+6+i*10,yy),(xx+6+i*10,yy+s)],fill=shade(col,0.8)+(140,),width=3)
    _tex[k]=img; return img
def plaid_tile(c1=(30,58,95),c2=(210,190,150),w=384,h=384,s=64):
    k=("plaid",c1,c2,s)
    if k in _tex: return _tex[k]
    img=Image.new("RGBA",(w,h),c1+(255,)); d=ImageDraw.Draw(img)
    for x in range(0,w,s):
        d.rectangle([x,0,x+14,h],fill=c2+(200,)); d.rectangle([x+22,0,x+27,h],fill=(180,60,60,180))
    for y in range(0,h,s):
        d.rectangle([0,y,w,y+14],fill=c2+(150,)); d.rectangle([0,y+22,w,y+27],fill=(180,60,60,140))
    _tex[k]=img; return img
def batik_tile(base=(92,58,84),w=384,h=384,seed=6):
    k=("batik",base,seed)
    if k in _tex: return _tex[k]
    rng=random.Random(seed); img=Image.new("RGBA",(w,h),base+(255,)); d=ImageDraw.Draw(img)
    for yy in range(0,h,96):
        for xx in range(0,w,96):
            cx,cy=xx+48,yy+48
            for r,col in [(34,(214,178,120)),(24,shade(base,1.35)),(13,(214,178,120))]:
                ellipse(d,(cx,cy),r,r,outline=col+(200,),width=4)
            for a in range(8):
                ang=a*math.pi/4
                ellipse(d,(cx+math.cos(ang)*40,cy+math.sin(ang)*40),6,6,fill=(230,210,170,180))
    for _ in range(300): d.point((rng.random()*w,rng.random()*h),fill=(255,240,210,120))
    _tex[k]=img; return img
def fill_poly(img,pts,tile,outline=INK,ow=5,alpha_v=255):
    mask=Image.new("L",(SW,SH),0); md=ImageDraw.Draw(mask); md.polygon(pts,fill=alpha_v)
    tiled=Image.new("RGBA",(SW,SH))
    for yy in range(0,SH,tile.height):
        for xx in range(0,SW,tile.width): tiled.alpha_composite(tile,(xx,yy))
    img.paste(tiled,(0,0),mask)
    if outline: ImageDraw.Draw(img).line(pts+[pts[0]],fill=outline+(255,),width=ow,joint="curve")
def fill_rect(img,box,tile,outline=None,ow=4):
    x0,y0,x1,y1=[int(v) for v in box]
    for yy in range(y0,y1,tile.height):
        for xx in range(x0,x1,tile.width):
            crop=tile.crop((0,0,min(tile.width,x1-xx),min(tile.height,y1-yy)))
            img.alpha_composite(crop,(xx,yy))
    if outline: ImageDraw.Draw(img).rectangle(box,outline=outline+(255,),width=ow)
def speckle(d,box,n,col,a=90,seed=1,r=(1,3)):
    rng=random.Random(seed)
    for _ in range(n):
        x=rng.uniform(box[0],box[2]); y=rng.uniform(box[1],box[3]); rr=rng.uniform(r[0],r[1])
        ellipse(d,(x,y),rr,rr,fill=col+(a,))
