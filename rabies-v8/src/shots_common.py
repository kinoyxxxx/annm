import math, random
from PIL import Image, ImageDraw, ImageFilter
from core import *
from chars import *
from sets import *
from macro import *

def blink(t,seed=0):
    ph=(t*30+seed*37)%127
    return 1.0 if ph<3 else 0.0
def walk_pose(t,facing=-1,expr='netral',speed=1.0,carry=False,wound=0.0,arm_swing=0.34):
    ph=t*2*math.pi*1.55*speed  # ~30f cycle at 30fps: 1 cycle/sec
    f=facing
    s1,s2=math.sin(ph),math.sin(ph+math.pi)
    legF=(f*0.52*s1, 1.16-max(0,math.cos(ph))*0.20)
    legB=(f*0.52*s2, 1.16-max(0,math.cos(ph+math.pi))*0.20)
    armF=(f*arm_swing*s2+0.10*f,0.80-abs(s2)*0.06)
    armB=(f*arm_swing*s1-0.10*f,0.80-abs(s1)*0.06)
    if carry: armB=(0.28*f,0.18)  # hand up holding bundle on shoulder
    return dict(facing=facing,expr=expr,lean=6,legF=legF,legB=legB,armF=armF,armB=armB,
                handF='relax',handB='grip' if carry else 'relax',carry=carry,wound=wound,
                breath=t*2*math.pi*0.25,blink=blink(t),sarung_sway=math.sin(ph)*0.05,hair_sway=math.sin(ph)*0.05)
def run_pose(t,facing=-1,expr='berani'):
    ph=t*2*math.pi*2.6
    f=facing; s1,s2=math.sin(ph),math.sin(ph+math.pi)
    return dict(facing=facing,expr=expr,lean=13,
        legF=(f*0.62*s1,0.82-max(0,math.cos(ph))*0.30),
        legB=(f*0.62*s2,0.82-max(0,math.cos(ph+math.pi))*0.30),
        armF=(f*0.44*s2+0.16*f,0.52-abs(s2)*0.10),
        armB=(f*0.44*s1-0.06*f,0.52-abs(s1)*0.10),
        handF='grip',handB='grip',breath=t*2*math.pi*0.5,blink=blink(t,3),hair_sway=math.sin(ph)*0.08)
def sit_pose(facing=0,expr='netral',armF=None,armB=None,handF='relax',handB='relax',lean=4,**kw):
    f=facing if facing else 1
    p=dict(facing=facing,expr=expr,lean=lean,sit=1,
        legF=(0.52*f,0.86),legB=(0.30*f,0.92),
        armF=armF or (0.38*f,0.72),armB=armB or (-0.36*f,0.72),
        handF=handF,handB=handB,breath=kw.pop('breath',0),blink=kw.pop('blink',0))
    p.update(kw); return p
def cam(zoom=1.0,dx=0,dy=0): return (zoom,dx,dy)
def cam_move(t,z0,z1,dx0=0,dx1=0,dy0=0,dy1=0):
    e=ease(t); return (lerp(z0,z1,e),lerp(dx0,dx1,e),lerp(dy0,dy1,e))
def dust_fg(t,n=26,seed=5,col=(255,230,190)):
    lay=layer(); d=ImageDraw.Draw(lay,'RGBA'); rng=random.Random(seed)
    for i in range(n):
        x=(rng.uniform(0,SW)+t*rng.uniform(20,70))%SW
        y=rng.uniform(200,SH-200)+math.sin(t*1.4+i)*22
        r=rng.uniform(3,11)
        ellipse(d,(x,y),r,r,fill=col+(rng.randint(36,110),))
    return lay.filter(ImageFilter.GaussianBlur(3))
def rain_fg(t,n=90):
    lay=layer(); d=ImageDraw.Draw(lay,'RGBA'); rng=random.Random(99)
    for i in range(n):
        x=(rng.uniform(0,SW)-t*260)%SW; y=(rng.uniform(0,SH)+t*1500)%SH
        d.line([(x,y),(x-16,y+74)],fill=(190,220,245,120),width=4)
    return lay.filter(ImageFilter.GaussianBlur(2))
