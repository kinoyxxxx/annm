"""Set painters: rich textured locations, plan section 7. Scene canvas 1296x2304."""
import math, random
from PIL import Image, ImageDraw, ImageFilter
from core import *
from chars import glass

def lantern(img,c,s=1.0,flame=1.0,t=0,hang=False):
    d=ImageDraw.Draw(img,'RGBA'); x,y=c; w,h=120*s,190*s
    if hang: d.line([(x,0),(x,y-h/2)],fill=(30,26,22,255),width=int(6*s))
    glow(img,c,int(300*s*max(0.25,flame)),(255,180,90),int(150*flame))
    d=ImageDraw.Draw(img,'RGBA')
    # cap + base
    d.polygon([(x-w*0.42,y-h/2),(x+w*0.42,y-h/2),(x+w*0.28,y-h/2-46*s),(x-w*0.28,y-h/2-46*s)],fill=(52,58,54,255),outline=INK+(255,))
    ellipse(d,(x,y-h/2-52*s),16*s,16*s,outline=(52,58,54,255),width=int(7*s))
    rrect(d,[x-w/2,y-h/2,x+w/2,y+h/2],int(18*s),fill=(255,214,150,int(70+120*flame)),outline=(40,44,42,255),width=int(8*s))
    # flame
    fh=h*0.42*flame; flick=math.sin(t*13)*6*s
    pts=[(x,y+h*0.28),(x-w*0.20,y+h*0.10),(x-w*0.10+flick,y-h*0.05),(x+flick,y+h*0.28-fh),(x+w*0.12+flick,y-h*0.02),(x+w*0.20,y+h*0.12)]
    d.polygon(pts,fill=(255,170,60,255))
    ellipse(d,(x+flick*0.5,y+h*0.16),w*0.11,h*0.13*flame,fill=(255,240,190,255))
    if flame<0.35: ellipse(d,(x,y+h*0.24),w*0.07,h*0.05,fill=(120,180,255,255))
    for dx in (-w/2,w/2): d.line([(x+dx,y-h/2),(x+dx,y+h/2)],fill=(40,44,42,255),width=int(8*s))
    rrect(d,[x-w*0.58,y+h/2,x+w*0.58,y+h/2+34*s],int(10*s),fill=(52,58,54,255),outline=INK+(255,),width=int(5*s))
    d.line([(x-w*0.58,y+h/2+17*s),(x+w*0.58,y+h/2+17*s)],fill=(150,160,150,255),width=int(4*s))
def wall_clock(img,c,r=95,hour=9,minute=10,second=None,frame=(58,140,90)):
    d=ImageDraw.Draw(img,'RGBA'); x,y=c
    shadow(d,(x+10,y+14),r,r,70)
    ellipse(d,c,r,r,fill=frame+(255,),outline=INK+(255,),width=6)
    ellipse(d,c,r*0.86,r*0.86,fill=(248,246,238,255),outline=INK+(255,),width=3)
    for i in range(12):
        a=i*math.pi/6; r1=r*0.70 if i%3==0 else r*0.76
        d.line([(x+math.sin(a)*r1,y-math.cos(a)*r1),(x+math.sin(a)*r*0.82,y-math.cos(a)*r*0.82)],fill=INK+(255,),width=6 if i%3==0 else 3)
    for val,ang in [(hour%12/12*2*math.pi+minute/60*math.pi/6,0.48),(minute/60*2*math.pi,0.72)]:
        d.line([(x,y),(x+math.sin(val)*r*ang,y-math.cos(val)*r*ang)],fill=INK+(255,),width=9)
    if second is not None:
        a=second/60*2*math.pi
        d.line([(x,y),(x+math.sin(a)*r*0.78,y-math.cos(a)*r*0.78)],fill=(210,50,55,255),width=4)
    ellipse(d,c,r*0.09,r*0.09,fill=(210,50,55,255),outline=INK+(255,),width=3)
def calendar(img,box,month="MEI",day="12",tear=0.0):
    d=ImageDraw.Draw(img,'RGBA'); x0,y0,x1,y1=box
    shadow(d,((x0+x1)/2+8,(y0+y1)/2+12),(x1-x0)/2,(y1-y0)/2,60)
    rrect(d,box,10,fill=(250,248,240,255),outline=INK+(255,),width=5)
    d.rectangle([x0,y0,x1,y0+(y1-y0)*0.30],fill=(196,48,52,255))
    text_c(d,((x0+x1)/2,y0+(y1-y0)*0.15),month,int((y1-y0)*0.17),(255,255,255))
    text_c(d,((x0+x1)/2,y0+(y1-y0)*0.60),day,int((y1-y0)*0.42),(30,30,38))
    text_c(d,((x0+x1)/2,y0+(y1-y0)*0.88),"TOKO BERKAH",int((y1-y0)*0.09),(120,110,90))
    for i in range(3):
        xx=x0+(i+0.5)*(x1-x0)/3; ellipse(d,(xx,y0+8),9,9,fill=(90,90,96,255),outline=INK+(255,),width=2)
    if tear>0:
        d.polygon([(x1,y1),(x1-(x1-x0)*tear,y1),(x1,y1-(y1-y0)*tear)],fill=(220,214,198,255),outline=INK+(255,))
def poster(img,box,kind='wash'):
    d=ImageDraw.Draw(img,'RGBA'); x0,y0,x1,y1=box; w,h=x1-x0,y1-y0
    rrect(d,box,8,fill=(250,250,244,255),outline=INK+(255,),width=4)
    if kind=='wash':
        d.rectangle([x0,y0,x1,y0+h*0.20],fill=(47,163,154,255))
        text_c(d,((x0+x1)/2,y0+h*0.10),"CUCI TANGAN",int(h*0.11),(255,255,255))
        for i in range(6):
            cx=x0+w*(0.22+0.28*(i%3)); cy=y0+h*(0.38+0.34*(i//3))
            ellipse(d,(cx,cy),w*0.11,w*0.11,fill=(220,242,248,255),outline=(47,163,154,255),width=4)
            # hand blob + bubbles
            ellipse(d,(cx,cy+w*0.02),w*0.055,w*0.07,fill=(247,244,238,255),outline=INK+(255,),width=3)
            for dx,dy in [(-0.05,-0.05),(0.05,-0.04),(0,-0.09)]:
                ellipse(d,(cx+dx*w,cy+dy*w),w*0.025,w*0.025,outline=(90,170,220,255),width=3)
            text_c(d,(cx,cy+w*0.16),str(i+1),int(h*0.07),(47,120,114))
    elif kind=='dog':
        d.rectangle([x0,y0,x1,y0+h*0.20],fill=(196,48,52,255))
        text_c(d,((x0+x1)/2,y0+h*0.10),"WASPADA RABIES",int(h*0.095),(255,255,255))
        cx,cy=(x0+x1)/2,y0+h*0.52
        ellipse(d,(cx,cy),w*0.26,w*0.20,fill=(201,154,91,255),outline=INK+(255,),width=4)
        ellipse(d,(cx+w*0.30,cy-w*0.10),w*0.15,w*0.13,fill=(201,154,91,255),outline=INK+(255,),width=4)
        d.polygon([(cx+w*0.22,cy-w*0.22),(cx+w*0.10,cy-w*0.02),(cx+w*0.26,cy)],fill=(140,96,52,255))
        ellipse(d,(cx+w*0.42,cy-w*0.06),w*0.035,w*0.035,fill=INK+(255,))
        for dx in (-0.16,0.16): d.line([(cx+dx*w,cy+w*0.16),(cx+dx*w,cy+w*0.34)],fill=INK+(255,),width=7)
        text_c(d,(cx,y0+h*0.90),"GIGIT? CUCI + VAKSIN",int(h*0.08),(160,40,44))
    elif kind=='sched':
        d.rectangle([x0,y0,x1,y0+h*0.20],fill=(56,150,190,255))
        text_c(d,((x0+x1)/2,y0+h*0.10),"JADWAL VAKSIN",int(h*0.10),(255,255,255))
        for i in range(5):
            yy=y0+h*(0.32+i*0.13)
            d.line([(x0+w*0.12,yy),(x1-w*0.12,yy)],fill=(170,190,205,255),width=5)
            ellipse(d,(x0+w*0.12,yy),7,7,fill=(56,214,176,255))
def teko(img,c,s=1.0):
    d=ImageDraw.Draw(img,'RGBA'); x,y=c
    shadow(d,(x,y+86*s),86*s,16*s,80)
    pts=bez3((x-72*s,y+80*s),(x-96*s,y-10*s),(x-50*s,y-78*s),(x-18*s,y-88*s),20)+bez3((x+18*s,y-88*s),(x+56*s,y-76*s),(x+96*s,y-6*s),(x+72*s,y+80*s),20)
    d.polygon(pts,fill=(246,244,238,255)); d.line(pts+[pts[0]],fill=INK+(255,),width=int(5*s),joint="curve")
    d.polygon([(x+62*s,y-52*s),(x+128*s,y-88*s),(x+132*s,y-58*s),(x+76*s,y-14*s)],fill=(246,244,238,255),outline=INK+(255,))
    d.arc([x-128*s,y-70*s,x-52*s,y+40*s],start=95,end=275,fill=INK+(255,),width=int(11*s))
    ellipse(d,(x,y-92*s),34*s,14*s,fill=(52,90,160,255),outline=INK+(255,),width=int(4*s))
    # blue flowers
    for fx,fy in [(-34,6),(26,-26),(8,40)]:
        for a in range(5):
            ang=a*2*math.pi/5
            ellipse(d,(x+(fx+math.cos(ang)*15)*s,y+(fy+math.sin(ang)*15)*s),11*s,11*s,fill=(70,110,190,220))
        ellipse(d,(x+fx*s,y+fy*s),8*s,8*s,fill=(242,194,48,255))
    d.line([(x-66*s,y+66*s),(x+66*s,y+66*s)],fill=(52,90,160,255),width=int(7*s))
def radio(img,c,s=1.0):
    d=ImageDraw.Draw(img,'RGBA'); x,y=c
    d.line([(x+60*s,y-60*s),(x+170*s,y-190*s)],fill=(170,175,180,255),width=int(6*s))
    ellipse(d,(x+170*s,y-190*s),9*s,9*s,fill=(210,50,55,255))
    rrect(d,[x-120*s,y-66*s,x+120*s,y+66*s],int(16*s),fill=(150,96,54,255),outline=INK+(255,),width=int(6*s))
    rrect(d,[x-104*s,y-50*s,x-6*s,y+50*s],int(10*s),fill=(214,182,130,255),outline=INK+(255,),width=int(4*s))
    for i in range(6): d.line([(x-96*s,y-38*s+i*16*s),(x-14*s,y-38*s+i*16*s)],fill=(120,84,48,255),width=int(5*s))
    rrect(d,[x+10*s,y-50*s,x+104*s,y-12*s],int(8*s),fill=(246,238,210,255),outline=INK+(255,),width=int(4*s))
    for i in range(5): d.line([(x+(24+i*17)*s,y-42*s),(x+(24+i*17)*s,y-20*s)],fill=(120,110,90,255),width=int(3*s))
    d.line([(x+58*s,y-50*s),(x+58*s,y-12*s)],fill=(210,50,55,255),width=int(5*s))
    for dx in (34,80): ellipse(d,(x+dx*s,y+28*s),19*s,19*s,fill=(60,44,30,255),outline=INK+(255,),width=int(4*s))
def bed(img,box,blanket=(70,110,170),pillow=True,person_y=None):
    d=ImageDraw.Draw(img,'RGBA'); x0,y0,x1,y1=box
    # iron frame
    for xx in (x0+16,x1-16):
        d.line([(xx,y0-120),(xx,y1+90)],fill=(70,86,92,255),width=14)
        ellipse(d,(xx,y0-132),17,17,fill=(70,86,92,255),outline=INK+(255,),width=4)
    for i in range(5):
        xx=x0+30+i*(x1-x0-60)/4
        d.line([(xx,y0-104),(xx,y0+6)],fill=(110,128,134,255),width=8)
    d.line([(x0,y0-104),(x1,y0-104)],fill=(70,86,92,255),width=12)
    shadow(d,((x0+x1)/2,y1+104),(x1-x0)/2,26,90)
    # mattress woven striped sheet
    rrect(d,[x0,y0,x1,y1],22,fill=(244,246,244,255),outline=INK+(255,),width=6)
    for i in range(9):
        xx=x0+30+i*(x1-x0-60)/8
        d.line([(xx,y0+8),(xx,y1-8)],fill=(120,165,205,150),width=9)
    for i in range(4):
        yy=y0+24+i*(y1-y0-40)/3
        d.line([(x0+10,yy),(x1-10,yy+14)],fill=(190,200,205,120),width=5)
    speckle(d,(x0+40,y0+30,x1-40,y1-20),26,(170,160,130),70,seed=21,r=(4,14))
    if pillow:
        rrect(d,[x0+34,y0-58,x0+300,y0+52],34,fill=(250,248,240,255),outline=INK+(255,),width=5)
        d.arc([x0+52,y0-44,x0+282,y0+40],start=10,end=170,fill=(205,200,185,255),width=5)
    # blanket folded lower half
    by=y0+(y1-y0)*0.46
    pts=[(x0+6,by),(x1-6,by-16),(x1-6,y1-8),(x0+6,y1-8)]
    d.polygon(pts,fill=blanket+(255,))
    for i in range(7):
        xx=x0+50+i*(x1-x0-100)/6
        d.line(bez((xx,by+6),(xx+26,(by+y1)/2),(xx-8,y1-16),14),fill=shade(blanket,0.72)+(200,),width=9)
    d.line([(x0+6,by),(x1-6,by-16)],fill=shade(blanket,1.25)+(255,),width=12)
    d.line(pts+[pts[0]],fill=INK+(255,),width=5,joint="curve")
def table_round(img,c,rx=330,ry=74,leg_h=300,wood=(122,84,50)):
    d=ImageDraw.Draw(img,'RGBA'); x,y=c
    shadow(d,(x,y+leg_h+24),rx*0.92,30,95)
    for dx in (-rx*0.72,-rx*0.24,rx*0.24,rx*0.72):
        d.polygon([(x+dx-20,y+10),(x+dx+20,y+10),(x+dx*1.14+16,y+leg_h),(x+dx*1.14-16,y+leg_h)],fill=shade(wood,0.72)+(255,),outline=INK+(255,))
    d.line([(x-rx*0.82,y+leg_h*0.72),(x+rx*0.82,y+leg_h*0.72)],fill=shade(wood,0.6)+(255,),width=16)
    ellipse(d,c,rx,ry,fill=wood+(255,),outline=INK+(255,),width=7)
    for rr in (0.78,0.55,0.32):
        d.ellipse([x-rx*rr,y-ry*rr,x+rx*rr,y+ry*rr],outline=shade(wood,0.68)+(190,),width=5)
    for a in range(10):
        ang=a*2*math.pi/10+0.3
        d.line([(x,y),(x+math.cos(ang)*rx*0.96,y+math.sin(ang)*ry*0.96)],fill=shade(wood,0.8)+(120,),width=4)
    ellipse(d,c,rx,ry,outline=shade(wood,1.3)+(255,),width=5)
def chair(img,c,s=1.0,wood=(110,76,46)):
    d=ImageDraw.Draw(img,'RGBA'); x,y=c
    shadow(d,(x,y+300*s),150*s,24*s,85)
    for dx in (-105,105):
        d.line([(x+dx*s,y),(x+dx*1.12*s,y+300*s)],fill=shade(wood,0.7)+(255,),width=int(20*s))
        d.line([(x+dx*s,y-330*s),(x+dx*s,y+10*s)],fill=wood+(255,),width=int(20*s))
    for i,yy in enumerate([-300,-218,-136]):
        rrect(d,[x-118*s,y+yy*s,x+118*s,y+(yy+52)*s],int(14*s),fill=shade(wood,1.05-0.08*i)+(255,),outline=INK+(255,),width=int(5*s))
    pts=[(x-150*s,y),(x+150*s,y),(x+128*s,y+56*s),(x-128*s,y+56*s)]
    d.polygon(pts,fill=wood+(255,)); d.line(pts+[pts[0]],fill=INK+(255,),width=int(6*s),joint="curve")
    for i in range(5):
        xx=x-110*s+i*55*s; d.line([(xx,y+6*s),(xx*0.99+x*0.01,y+50*s)],fill=shade(wood,0.7)+(255,),width=int(5*s))
def window_bars(img,box,night=True,rain=0,t=0,curtain=True):
    d=ImageDraw.Draw(img,'RGBA'); x0,y0,x1,y1=box
    rrect(d,[x0-18,y0-18,x1+18,y1+18],12,fill=(96,68,44,255),outline=INK+(255,),width=6)
    sky=grad(int(x1-x0),int(y1-y0),(16,32,58) if night else (120,180,220),(42,74,107) if night else (240,200,140))
    img.alpha_composite(sky,(int(x0),int(y0))); d=ImageDraw.Draw(img,'RGBA')
    if night:
        ellipse(d,(x1-90,y0+92),46,46,fill=(240,238,220,255))
        ellipse(d,(x1-112,y0+80),40,40,fill=(28,48,76,255))
        rng=random.Random(4)
        for _ in range(40): d.point((rng.uniform(x0+14,x1-14),rng.uniform(y0+14,y1-120)),fill=(255,255,240,220))
        # distant roofs + lit windows
        d.polygon([(x0,y1),(x0+120,y1-110),(x0+260,y1)],fill=(20,30,44,255))
        d.polygon([(x1-300,y1),(x1-140,y1-140),(x1,y1)],fill=(16,26,40,255))
        for wx,wy in [(x0+90,y1-52),(x1-170,y1-66),(x1-96,y1-40)]:
            d.rectangle([wx,wy,wx+30,wy+38],fill=(255,196,100,255))
    if rain:
        rng=random.Random(int(t*7)%97)
        for _ in range(int(70*rain)):
            x=rng.uniform(x0,x1); y=rng.uniform(y0,y1)
            d.line([(x,y),(x-9,y+42)],fill=(190,220,245,150),width=3)
            ellipse(d,(x,y+48),4,6,fill=(210,235,250,180))
    for i in range(1,4):
        xx=x0+i*(x1-x0)/4; d.line([(xx,y0),(xx,y1)],fill=(52,44,38,255),width=13)
    d.line([(x0,(y0+y1)/2),(x1,(y0+y1)/2)],fill=(52,44,38,255),width=13)
    if curtain:
        for side in (0,1):
            cx=x0+58 if side==0 else x1-58
            pts=[]
            for i in range(17):
                yy=y0+i*(y1-y0)/16; sway=math.sin(i*1.4+t*1.6)*16
                pts.append((cx-58+sway,yy))
            pts2=[(cx+58+math.sin(i*1.4+1+t*1.6)*16,y0+i*(y1-y0)/16) for i in range(16,-1,-1)]
            fill_poly(img,pts+pts2,batik_tile(),ow=4); d=ImageDraw.Draw(img,'RGBA')
    d.rectangle(box,outline=INK+(255,),width=6)
def shelf_cabinet(img,box,items='plates'):
    d=ImageDraw.Draw(img,'RGBA'); x0,y0,x1,y1=box
    shadow(d,((x0+x1)/2+12,(y0+y1)/2+16),(x1-x0)/2,(y1-y0)/2,60)
    rrect(d,box,12,fill=(104,72,44,255),outline=INK+(255,),width=7)
    rrect(d,[x0+22,y0+22,x1-22,y1-90],10,fill=(196,222,230,120),outline=INK+(255,),width=5)
    rng=random.Random(8)
    for row in range(3):
        yy=y0+70+row*((y1-y0-170)/2.4)
        d.line([(x0+26,yy+74),(x1-26,yy+74)],fill=(80,54,32,255),width=12)
        for i in range(4):
            cx=x0+80+i*((x1-x0-140)/3)
            if items=='plates':
                ellipse(d,(cx,yy+34),52,40,fill=(246,244,238,255),outline=INK+(255,),width=4)
                ellipse(d,(cx,yy+34),34,25,outline=(70,110,190,255),width=5)
            else:
                rrect(d,[cx-34,yy-6,cx+34,yy+72],10,fill=[(240,220,170),(190,220,200),(230,190,180),(200,215,240)][(i+row)%4]+(255,),outline=INK+(255,),width=4)
                d.rectangle([cx-34,yy+22,cx+34,yy+48],fill=(250,248,240,255))
    d.line([(x0+30,y1-70),(x1-30,y1-70)],fill=(80,54,32,255),width=10)
    ellipse(d,((x0+x1)/2,y1-44),16,16,fill=(210,180,110,255),outline=INK+(255,),width=4)
# ================= locations =================
def L1_house(t=0,light=1.0,cal_day="12",clock=(9,10),warm=True):
    """Pak Darto house night. Returns bg layer."""
    img=grad(SW,SH,(38,44,52),(24,26,34))
    # plank wall
    fill_rect(img,(0,0,SW,1560),wood_tile((104,74,48),plank=118,seed=3))
    d=ImageDraw.Draw(img,'RGBA')
    _wash=layer(); ImageDraw.Draw(_wash).rectangle([0,0,SW,1560],fill=(20,26,44,86)); img.alpha_composite(_wash,(0,0)); d=ImageDraw.Draw(img,'RGBA')
    # ceiling beams + seng
    for i in range(5): d.rectangle([i*300-40,0,i*300+26,150],fill=(58,40,26,255))
    d.rectangle([0,138,SW,176],fill=(70,50,32,255),outline=INK+(255,))
    # floor cement + cracks
    d.rectangle([0,1560,SW,SH],fill=(96,92,86,255))
    for i in range(7):
        yy=1600+i*104; d.line([(0,yy),(SW,yy-30)],fill=(70,66,60,160),width=5)
    rng=random.Random(12)
    for _ in range(16):
        x,y=rng.uniform(0,SW),rng.uniform(1580,SH-60); pts=[(x,y)]
        for s in range(4): x+=rng.uniform(-70,90); y+=rng.uniform(10,44); pts.append((x,y))
        d.line(pts,fill=(60,56,50,170),width=3)
    speckle(d,(0,1560,SW,SH),240,(60,56,50),70,seed=31,r=(1,4))
    # woven mat center
    fill_poly(img,[(250,1660),(1060,1660),(1200,2240),(90,2240)],woven_tile(),ow=6)
    d=ImageDraw.Draw(img,'RGBA')
    # window right with moon rim
    window_bars(img,(880,330,1230,900),night=True,t=t)
    d=ImageDraw.Draw(img,'RGBA')
    glow(img,(1050,620),430,(70,110,170),66)
    # calendar + clock + photo left wall
    calendar(img,(185,405,415,725),day=cal_day)
    wall_clock(img,(545,545),100,hour=clock[0],minute=clock[1],second=(t*30)%60)
    d=ImageDraw.Draw(img,'RGBA')
    rrect(d,[185,790,415,1010],10,fill=(70,50,32,255),outline=INK+(255,),width=6)
    rrect(d,[205,810,395,990],8,fill=(214,196,164,255),outline=INK+(255,),width=4)
    ellipse(d,(262,892),34,40,fill=(247,244,238,255),outline=INK+(255,),width=4)
    ellipse(d,(336,892),30,36,fill=(247,244,238,255),outline=INK+(255,),width=4)
    d.polygon([(224,990),(262,926),(300,990)],fill=(30,58,95,255))
    d.polygon([(302,990),(336,932),(372,990)],fill=(150,70,80,255))
    text_c(d,(298,972),"KELUARGA",22,(90,70,50))
    # cabinet left-mid, radio shelf, rice sack, sandals, thermos
    shelf_cabinet(img,(150,980,450,1560),'plates')
    d=ImageDraw.Draw(img,'RGBA')
    d.rectangle([760,1010,1240,1046],fill=(84,58,36,255),outline=INK+(255,))
    radio(img,(930,940),0.92)
    d=ImageDraw.Draw(img,'RGBA')
    # thermos green-red
    rrect(d,[1130,860,1210,1012],20,fill=(46,140,84,255),outline=INK+(255,),width=5)
    d.rectangle([1130,930,1210,972],fill=(196,48,52,255))
    ellipse(d,(1170,856),42,16,fill=(210,60,60,255),outline=INK+(255,),width=4)
    # rice sack
    pts=bez3((470,1560),(450,1360),(500,1290),(570,1296),18)+bez3((640,1302),(680,1390),(672,1490),(664,1560),18)
    d.polygon(pts,fill=(224,214,192,255)); d.line(pts+[pts[0]],fill=INK+(255,),width=5,joint="curve")
    d.rectangle([508,1386,632,1470],fill=(196,48,52,255))
    text_c(d,(570,1418),"BERAS",34,(255,255,255)); text_c(d,(570,1452),"25 kg",26,(255,235,200))
    d.line([(500,1310),(640,1318)],fill=(150,130,100,255),width=9)
    # hanging bulb left-top + warm glow
    d.line([(330,150),(330,330)],fill=(24,22,20,255),width=7)
    glow(img,(330,400),520,(255,190,110),int(120*light))
    d=ImageDraw.Draw(img,'RGBA')
    ellipse(d,(330,404),52,66,fill=(255,226,160,255),outline=INK+(255,),width=5)
    ellipse(d,(314,382),16,24,fill=(255,252,230,255))
    d.rectangle([306,322,354,348],fill=(60,60,66,255),outline=INK+(255,))
    # dipan bed right-back
    bed(img,(700,1240,1260,1480),blanket=(52,96,140))
    return img
def L2_alley(t=0,phase='golden',sign=None):
    """Village alley. phase golden/morning/noon/dusk."""
    skies={'golden':((250,178,106),(247,214,160)),'morning':((150,200,235),(250,230,190)),
           'noon':((110,190,240),(210,240,250)),'dusk':((90,90,150),(240,160,120))}
    top,bot=skies.get(phase,skies['golden'])
    img=grad(SW,SH,top,bot); d=ImageDraw.Draw(img,'RGBA')
    # sun + clouds
    sx,sy=(210,430) if phase!='noon' else (1020,330)
    glow(img,(sx,sy),420,(255,220,150),150); d=ImageDraw.Draw(img,'RGBA')
    ellipse(d,(sx,sy),86,86,fill=(255,240,200,255))
    rng=random.Random(6)
    for cx,cy,s in [(880,300,1.2),(420,240,0.9),(1120,520,0.8)]:
        for dx,dy,r in [(0,0,90),(-80,18,64),(84,16,70),(0,30,80)]:
            ellipse(d,(cx+dx*s,cy+dy*s),r*s,r*0.52*s,fill=(255,250,240,215))
    # distant rooftops + trees + birds
    for _x,_w,_h in [(430,240,150),(700,300,190),(1010,260,140)]:
        d.polygon([(_x,820),(_x+_w/2,820-_h),(_x+_w,820)],fill=(196,120,84,160))
        d.rectangle([_x+26,820,_x+_w-26,900],fill=(226,196,168,150))
    for _x,_y in [(520,520),(610,470),(700,540),(820,440)]:
        d.arc([_x-26,_y-14,_x,_y+14],start=200,end=340,fill=(90,60,50,220),width=5)
        d.arc([_x,_y-14,_x+26,_y+14],start=200,end=340,fill=(90,60,50,220),width=5)
    # distant pos kesehatan left with lit sign (direction cue)
    d.rectangle([30,760,430,1420],fill=(238,242,236,255),outline=INK+(255,),width=6)
    d.polygon([(-10,780),(230,640),(470,780)],fill=(150,70,52,255),outline=INK+(255,))
    d.rectangle([150,1040,310,1420],fill=(70,52,38,255),outline=INK+(255,),width=5)
    d.rectangle([176,1080,284,1240],fill=(255,214,140,255),outline=INK+(255,),width=4)
    rrect(d,[120,820,404,940],14,fill=(30,140,90,255),outline=INK+(255,),width=5)
    text_c(d,(262,862),"POS",44,(255,255,255)); text_c(d,(262,912),"KESEHATAN",33,(255,255,255))
    d.rectangle([212,700,248,772],fill=(255,255,255,255),outline=INK+(255,),width=3)
    d.rectangle([196,722,264,748],fill=(255,255,255,255),outline=INK+(255,),width=3)
    d.rectangle([218,706,242,766],fill=(30,160,80,255)); d.rectangle([202,728,258,742],fill=(30,160,80,255))
    glow(img,(230,1160),260,(255,200,120),80); d=ImageDraw.Draw(img,'RGBA')
    # houses right + roofs, plaster wall
    fill_rect(img,(820,700,SW,1460),brick_tile((196,150,120),bw=150,bh=64,seed=14))
    d=ImageDraw.Draw(img,'RGBA')
    pass # plaster wash removed (alpha bug)
    d.polygon([(770,720),(1060,560),(1330,720)],fill=(150,70,52,255),outline=INK+(255,))
    for i in range(7): d.line([(800+i*76,706),(1060,566+i*4)],fill=(110,50,38,200),width=6)
    window_bars(img,(920,860,1180,1180),night=False,t=t,curtain=True)
    d=ImageDraw.Draw(img,'RGBA')
    # banana tree right
    d.line(bez((1240,1460),(1210,1080),(1180,760),20),fill=(70,110,60,255),width=34)
    for i,a in enumerate([-2.6,-2.0,-1.4,-0.8,-0.2]):
        ex=1180+math.cos(a)*330; ey=760+math.sin(a)*230+90
        pts=bez3((1180,760),(1180+math.cos(a)*190,760+math.sin(a)*170-70),(ex,ey-40),(ex+math.cos(a)*70,ey+90),22)
        stroke(d,pts,54,10,(62,130,66,255))
        stroke(d,pts,10,4,(40,96,48,255))
    # utility pole + wires
    d.rectangle([560,420,596,1460],fill=(120,118,112,255),outline=INK+(255,))
    d.rectangle([470,500,690,532],fill=(90,88,84,255),outline=INK+(255,))
    for yy in (520,560,606):
        d.line(bez3((0,yy-90),(420,yy+70),(900,yy+40),(SW,yy-70),30),fill=(30,30,34,220),width=5)
    for dx in (-70,0,70): ellipse(d,(578+dx,492),13,20,fill=(220,230,235,255),outline=INK+(255,),width=3)
    # laundry line
    d.line(bez((600,700),(880,790),(1240,690),24),fill=(40,36,32,255),width=5)
    clothes=[(660,(30,58,95),'plaid'),(820,(242,194,48),'shirt'),(980,(220,120,130),'shirt'),(1120,(240,240,235),'shirt')]
    for cx,col,kind in clothes:
        sway=math.sin(t*1.8+cx)*10
        if kind=='plaid':
            fill_poly(img,[(cx-70,742),(cx+70,736),(cx+64+sway,950),(cx-64+sway,956)],plaid_tile(),ow=4)
            d=ImageDraw.Draw(img,'RGBA')
        else:
            pts=[(cx-66,748),(cx-30,724),(cx+30,724),(cx+66,748),(cx+52,812),(cx+44+sway,920),(cx-44+sway,920),(cx-52,812)]
            d.polygon(pts,fill=col+(255,)); d.line(pts+[pts[0]],fill=INK+(255,),width=4,joint="curve")
        for dx in (-48,48): d.rectangle([cx+dx-7,716,cx+dx+7,748],fill=(196,48,52,255),outline=INK+(255,))
    # ground herringbone brick perspective bands
    # perspective brick ground: rows grow toward viewer
    d=ImageDraw.Draw(img,'RGBA'); _rng=random.Random(17); _y=1420; _row=0
    while _y<SH:
        _rh=30+_row*_row*3+_row*10
        _x=-40-(_row%2)*90
        while _x<SW+40:
            _bw=132+_row*22
            _col=shade((172,96,68),0.80+_rng.random()*0.42)
            d.rectangle([_x+4,_y+4,_x+_bw-4,_y+_rh-4],fill=_col+(255,))
            if _rng.random()<0.22: ellipse(d,(_x+_bw/2,_y+_rh/2),_bw*0.22,_rh*0.26,fill=(86,116,66,120))
            _x+=_bw
        d.line([(0,_y),(SW,_y-14)],fill=(96,60,44,220),width=6)
        _y+=_rh; _row+=1
    d=ImageDraw.Draw(img,'RGBA')
    _gw=layer(); ImageDraw.Draw(_gw).polygon([(0,1420),(SW,1420),(SW,SH),(0,SH)],fill=(255,190,120,42)); img.alpha_composite(_gw,(0,0)); d=ImageDraw.Draw(img,'RGBA')
    for i in range(6):
        yy=1460+i*150; d.line([(0,yy),(SW,yy-44)],fill=(90,54,40,120),width=6)
    # grass tufts + stones
    rng=random.Random(19)
    for _ in range(46):
        x=rng.uniform(10,SW-10); y=rng.uniform(1440,SH-40)
        for k in range(4):
            d.line([(x,y),(x+rng.uniform(-22,22),y-rng.uniform(26,58))],fill=(70,130,70,230),width=5)
    speckle(d,(0,1440,SW,SH),160,(80,50,36),90,seed=23,r=(2,6))
    # bicycle + motorbike right-mid, trash bin, chicken
    draw_bicycle(img,(1060,1520),0.72); draw_motor(img,(230,1540),0.60)
    d=ImageDraw.Draw(img,'RGBA')
    rrect(d,[1160,1500,1270,1680],16,fill=(66,110,80,255),outline=INK+(255,),width=5)
    d.rectangle([1150,1478,1280,1512],fill=(46,84,60,255),outline=INK+(255,),width=4)
    for i in range(4): d.line([(1184+i*22,1530),(1184+i*22,1650)],fill=(40,74,54,255),width=7)
    if sign:
        d=ImageDraw.Draw(img,'RGBA')
        d.rectangle([636,1180,668,1560],fill=(96,68,44,255),outline=INK+(255,))
        rrect(d,[520,1040,790,1190],16,fill=(250,246,232,255),outline=INK+(255,),width=6)
        text_c(d,(655,1115),sign,74,(160,44,48))
    return img
def draw_bicycle(img,c,s=1.0):
    d=ImageDraw.Draw(img,'RGBA'); x,y=c
    shadow(d,(x,y+118*s),230*s,22*s,80)
    for dx in (-170,170):
        ellipse(d,(x+dx*s,y),104*s,104*s,outline=(36,36,42,255),width=int(11*s))
        ellipse(d,(x+dx*s,y),92*s,92*s,outline=(190,195,200,255),width=int(4*s))
        for a in range(6):
            ang=a*math.pi/3; d.line([(x+dx*s,y),(x+dx*s+math.cos(ang)*92*s,y+math.sin(ang)*92*s)],fill=(170,175,180,200),width=int(3*s))
        ellipse(d,(x+dx*s,y),14*s,14*s,fill=(60,60,66,255))
    frame=(44,110,140)
    for a,b in [((-170,0),(-30,-128)),((-30,-128),(96,-118)),((96,-118),(170,0)),((96,-118),(8,-6)),((8,-6),(-170,0)),((-30,-128),(8,-6))]:
        d.line([(x+a[0]*s,y+a[1]*s),(x+b[0]*s,y+b[1]*s)],fill=frame+(255,),width=int(13*s))
    d.line([(x-58*s,y-140*s),(x-2*s,y-140*s)],fill=(60,44,30,255),width=int(17*s))  # saddle
    d.line(bez((x+96*s,y-118*s),(x+128*s,y-168*s),(x+86*s,y-186*s),14),fill=INK+(255,),width=int(10*s))
    ellipse(d,(x+8*s,y-6*s),30*s,30*s,outline=INK+(255,),width=int(7*s))
    d.rectangle([x+118*s,y-108*s,x+216*s,y-52*s],fill=(196,164,106,255),outline=INK+(255,),width=int(5*s))
    for i in range(4): d.line([(x+(134+i*22)*s,y-108*s),(x+(134+i*22)*s,y-52*s)],fill=(150,116,70,255),width=int(5*s))
def draw_motor(img,c,s=1.0):
    d=ImageDraw.Draw(img,'RGBA'); x,y=c
    shadow(d,(x,y+104*s),240*s,24*s,85)
    for dx in (-176,176):
        ellipse(d,(x+dx*s,y),88*s,88*s,fill=(34,34,38,255),outline=INK+(255,),width=int(6*s))
        ellipse(d,(x+dx*s,y),46*s,46*s,fill=(180,185,190,255),outline=INK+(255,),width=int(5*s))
        ellipse(d,(x+dx*s,y),15*s,15*s,fill=(70,72,76,255))
    body=[(x-190*s,y-70*s),(x-120*s,y-128*s),(x+40*s,y-122*s),(x+150*s,y-86*s),(x+196*s,y-30*s),(x+120*s,y+6*s),(x-60*s,y+16*s),(x-170*s,y-6*s)]
    d.polygon(body,fill=(168,44,52,255)); d.line(body+[body[0]],fill=INK+(255,),width=int(6*s),joint="curve")
    d.polygon([(x-168*s,y-122*s),(x-30*s,y-142*s),(x+28*s,y-124*s),(x-120*s,y-104*s)],fill=(36,32,34,255),outline=INK+(255,))
    d.polygon([(x+96*s,y-150*s),(x+176*s,y-118*s),(x+196*s,y-44*s),(x+130*s,y-60*s)],fill=(196,60,66,255),outline=INK+(255,))
    ellipse(d,(x+182*s,y-104*s),30*s,24*s,fill=(255,240,190,255),outline=INK+(255,),width=int(5*s))
    d.line(bez((x+120*s,y-140*s),(x+150*s,y-196*s),(x+104*s,y-210*s),14),fill=INK+(255,),width=int(11*s))
    ellipse(d,(x+96*s,y-214*s),34*s,22*s,fill=(190,220,235,255),outline=INK+(255,),width=int(5*s))
    d.line([(x-40*s,y-104*s),(x+70*s,y-96*s)],fill=(255,220,170,200),width=int(9*s))
def draw_chicken(img,c,t=0):
    d=ImageDraw.Draw(img,'RGBA'); x,y=c; peck=math.sin(t*3.2)>0.72
    shadow(d,(x,y+44),72,12,70)
    for dx in (-22,22): d.line([(x+dx,y+18),(x+dx,y+46)],fill=(220,150,60,255),width=6)
    ellipse(d,(x,y),78,56,fill=(246,242,232,255),outline=INK+(255,),width=5)
    for a in range(5):
        ang=-2.4+a*0.42
        d.line([(x-66,y-24),(x-66+math.cos(ang)*76,y-24+math.sin(ang)*76)],fill=(220,210,190,255),width=13)
    hx,hy=x+72,(y+16 if peck else y-52)
    ellipse(d,(hx,hy),34,32,fill=(246,242,232,255),outline=INK+(255,),width=5)
    for dx in (-14,0,14): ellipse(d,(hx+dx,hy-34),13,17,fill=(210,50,55,255),outline=INK+(255,),width=3)
    d.polygon([(hx+30,hy-6),(hx+62,hy+4),(hx+30,hy+14)],fill=(240,170,50,255),outline=INK+(255,))
    ellipse(d,(hx+10,hy-8),6,6,fill=INK+(255,))
    d.arc([x-40,y-34,x+36,y+30],start=300,end=80,fill=(205,195,175,255),width=6)
def L4_pos(t=0,rain=0.6,neon=1.0):
    img=grad(SW,SH,(214,226,214),(190,205,192))
    # upper pastel green wall + lower white tile
    d=ImageDraw.Draw(img,'RGBA'); d.rectangle([0,0,SW,980],fill=(168,196,172,255))
    speckle(d,(0,0,SW,980),500,(140,170,146),60,seed=41,r=(1,4))
    fill_rect(img,(0,980,SW,1640),tile_tile((240,244,240),tw=132,seed=43))
    d=ImageDraw.Draw(img,'RGBA'); d.rectangle([0,962,SW,996],fill=(70,130,110,255))
    # floor cream tiles perspective
    fill_rect(img,(0,1640,SW,SH),tile_tile((232,222,198),tw=170,seed=47))
    d=ImageDraw.Draw(img,'RGBA')
    for i in range(5):
        yy=1680+i*140; d.line([(0,yy),(SW,yy-26)],fill=(170,158,132,130),width=6)
    # window rain right
    window_bars(img,(880,300,1180,860),night=True,rain=rain,t=t,curtain=False)
    d=ImageDraw.Draw(img,'RGBA')
    # posters + clock
    poster(img,(160,385,430,845),'wash'); poster(img,(465,385,715,785),'dog')
    wall_clock(img,(790,470),96,hour=11,minute=58,second=(t*30)%60,frame=(70,110,140))
    d=ImageDraw.Draw(img,'RGBA')
    # medicine cabinet
    shelf_cabinet(img,(150,820,440,1500),'jars')
    d=ImageDraw.Draw(img,'RGBA')
    # exam bed center-left
    bed(img,(330,1280,1120,1540),blanket=(88,140,170))
    d=ImageDraw.Draw(img,'RGBA')
    # desk + register + teko/glass + fan
    d.rectangle([880,1180,1270,1220],fill=(110,76,46,255),outline=INK+(255,))
    for xx in (906,1236): d.rectangle([xx,1220,xx+28,1560],fill=(84,58,36,255),outline=INK+(255,))
    d.polygon([(930,1180),(1060,1164),(1076,1120),(946,1136)],fill=(250,248,240,255),outline=INK+(255,))
    for i in range(4): d.line([(950,1148+i*9),(1056,1134+i*9)],fill=(140,160,190,255),width=3)
    teko(img,(1160,1090),0.78); glass(d,(1010,1130),120,0.8)
    # table fan
    fx,fy=700,1080
    ellipse(d,(fx,fy),96,96,outline=(90,100,104,255),width=9)
    for a in range(3):
        ang=t*22+a*2*math.pi/3
        d.polygon([(fx,fy),(fx+math.cos(ang)*78,fy+math.sin(ang)*78),(fx+math.cos(ang+0.7)*52,fy+math.sin(ang+0.7)*52)],fill=(170,200,210,210))
    ellipse(d,(fx,fy),24,24,fill=(70,84,90,255),outline=INK+(255,),width=4)
    d.line([(fx,fy+96),(fx,fy+190)],fill=(70,84,90,255),width=14)
    ellipse(d,(fx,fy+204),76,18,fill=(70,84,90,255),outline=INK+(255,),width=4)
    # tensimeter, scale, bucket+gayung, bench, IV stand
    rrect(d,[430,860,560,1010],16,fill=(52,64,72,255),outline=INK+(255,),width=5)
    ellipse(d,(495,920),46,46,fill=(250,248,240,255),outline=INK+(255,),width=4)
    d.line([(495,920),(524,894)],fill=(210,50,55,255),width=6)
    text_c(d,(495,982),"mmHg",24,(255,255,255))
    d.rectangle([600,1420,760,1560],fill=(226,230,232,255),outline=INK+(255,),width=5)
    rrect(d,[632,1340,728,1430],14,fill=(250,248,240,255),outline=INK+(255,),width=4)
    text_c(d,(680,1386),"45",44,(40,60,80))
    d.polygon([(1080,1500),(1230,1500),(1206,1660),(1104,1660)],fill=(70,140,190,255),outline=INK+(255,))
    ellipse(d,(1155,1500),75,20,fill=(140,200,235,255),outline=INK+(255,),width=4)
    ellipse(d,(1218,1464),44,30,fill=(242,194,48,255),outline=INK+(255,),width=4)
    d.line([(1186,1480),(1120,1540)],fill=(242,194,48,255),width=13)
    # IV stand left foreground-ish
    d.line([(250,760),(250,1640)],fill=(150,158,164,255),width=13)
    d.line([(170,770),(330,770)],fill=(150,158,164,255),width=11)
    rrect(d,[282,780,352,960],26,fill=(220,240,248,225),outline=INK+(255,),width=4)
    d.rectangle([290,850,344,950],fill=(170,220,240,220))
    d.line(bez((317,960),(300,1120),(380,1240),18),fill=(190,220,235,255),width=5)
    for a in range(4):
        ang=a*math.pi/2+0.4; d.line([(250,1640),(250+math.cos(ang)*86,1640+abs(math.sin(ang))*36)],fill=(120,128,134,255),width=11)
    # neon tube top + flicker glow
    flick=neon*(0.92+0.08*math.sin(t*47)) if neon else 0.25
    glow(img,(648,240),560,(220,245,235),int(110*flick)); d=ImageDraw.Draw(img,'RGBA')
    rrect(d,[330,206,966,252],22,fill=(245,252,250,255),outline=(120,140,140,255),width=5)
    d.rectangle([330,206,380,252],fill=(90,104,108,255)); d.rectangle([916,206,966,252],fill=(90,104,108,255))
    return img
def L5_wash(t=0,dusk=0.0,water=0.0,timer=None):
    top=mix((250,178,106),(86,96,160),dusk); bot=mix((247,214,160),(150,140,180),dusk)
    img=grad(SW,SH,top,bot); d=ImageDraw.Draw(img,'RGBA')
    # house wall behind: plaster + tile splash
    d.rectangle([0,420,SW,1500],fill=mix((238,226,204),(196,198,214),dusk)+(255,))
    speckle(d,(0,420,SW,1500),420,(200,186,160),60,seed=53,r=(1,4))
    fill_rect(img,(120,760,1180,1500),tile_tile((226,240,244),tw=118,seed=59))
    d=ImageDraw.Draw(img,'RGBA')
    d.polygon([(-20,470),(648,250),(1320,470),(1320,540),(-20,540)],fill=(150,70,52,255),outline=INK+(255,))
    for i in range(9): d.line([(40+i*150,522),(648,272+i*3)],fill=(110,50,38,190),width=7)
    # notice board + poster
    rrect(d,[175,580,485,860],12,fill=(104,72,44,255),outline=INK+(255,),width=6)
    text_c(d,(330,626),"PENGUMUMAN",34,(255,240,210))
    for i in range(4):
        yy=680+i*42; rrect(d,[207,yy,453,yy+32],6,fill=(250,248,238,255))
        d.line([(225,yy+16),(415-(i%2)*70,yy+16)],fill=(130,140,160,255),width=5)
    poster(img,(855,560,1125,900),'dog')
    d=ImageDraw.Draw(img,'RGBA')
    if timer is not None:
        rrect(d,[470,560,830,760],20,fill=(30,34,42,255),outline=INK+(255,),width=6)
        text_c(d,(650,642),timer,104,(120,255,190))
        text_c(d,(650,722),"CUCI LUKA",32,(220,235,230))
    # floor wet cement
    d.rectangle([0,1500,SW,SH],fill=mix((150,142,130),(110,112,130),dusk)+(255,))
    for i in range(6):
        yy=1540+i*130; d.line([(0,yy),(SW,yy-30)],fill=(104,98,88,140),width=6)
    ellipse(d,(648,1830),520,120,fill=(150,200,230,90))
    ellipse(d,(648,1830),380,84,fill=(190,225,248,80))
    # basin blue ceramic + tap brass
    shadow(d,(648,1700),430,42,90)
    d.polygon([(300,1420),(996,1420),(920,1700),(376,1700)],fill=(52,120,178,255),outline=INK+(255,))
    d.polygon([(300,1420),(996,1420),(960,1520),(336,1520)],fill=(86,164,214,255))
    ellipse(d,(648,1426),348,52,fill=(170,220,248,255),outline=INK+(255,),width=6)
    ellipse(d,(648,1426),300,38,fill=(120,195,240,255))
    for i in range(5):
        xx=420+i*114; d.line([(xx,1530),(xx-24,1680)],fill=(36,92,142,200),width=9)
    # tap pipe + handle (socket approx 648,1120 handle)
    d.rectangle([626,1120,670,1430],fill=(176,138,66,255),outline=INK+(255,))
    d.line(bez((648,1140),(648,1040),(760,1030),16),fill=(196,156,76,255),width=40)
    d.line(bez((648,1140),(648,1040),(760,1030),16),fill=(226,188,104,255),width=16)
    d.rectangle([736,1018,786,1086],fill=(176,138,66,255),outline=INK+(255,))
    ellipse(d,(648,1120),58,30,fill=(210,50,55,255),outline=INK+(255,),width=5)
    for a in range(4):
        ang=a*math.pi/2+0.4
        d.line([(648,1120),(648+math.cos(ang)*72,1120+math.sin(ang)*34)],fill=(210,50,55,255),width=17)
    if water>0:
        for i in range(7):
            xx=748+i*5; sway=math.sin(t*16+i)*5
            d.line(bez((xx,1086),(xx+sway,1260),(xx+sway*2,1420),16),fill=(170,225,252,int(210*water)),width=7)
        for i in range(16):
            ang=i/16*2*math.pi; rr=40+((t*160+i*37)%110)
            ellipse(d,(761+math.cos(ang)*rr,1430+math.sin(ang)*rr*0.24),7,7,fill=(220,245,255,220))
    # bucket yellow + gayung + soap dish + stool + plant + sandals row
    d.polygon([(120,1560),(360,1560),(330,1820),(150,1820)],fill=(242,194,48,255),outline=INK+(255,))
    ellipse(d,(240,1562),120,30,fill=(140,200,235,255),outline=INK+(255,),width=5)
    d.arc([140,1420,340,1600],start=180,end=360,fill=INK+(255,),width=9)
    ellipse(d,(360,1500),62,42,fill=(70,180,120,255),outline=INK+(255,),width=5)
    d.line([(316,1522),(250,1600)],fill=(70,180,120,255),width=17)
    rrect(d,[880,1500,1080,1560],16,fill=(240,150,170,255),outline=INK+(255,),width=5)
    rrect(d,[910,1452,1050,1510],22,fill=(86,190,120,255),outline=INK+(255,),width=5)
    text_c(d,(980,1482),"SABUN",30,(255,255,255))
    # plastic stool
    d.polygon([(980,1760),(1220,1760),(1180,1840),(1020,1840)],fill=(70,160,220,255),outline=INK+(255,))
    for xx in (1030,1170): d.polygon([(xx,1840),(xx+44,1840),(xx+58,2050),(xx-6,2050)],fill=(52,128,186,255),outline=INK+(255,))
    # snake plant pot
    d.polygon([(60,1900),(300,1900),(268,2140),(92,2140)],fill=(176,92,62,255),outline=INK+(255,))
    for i in range(9):
        x=96+i*22; h=300+((i*67)%190)
        pts=bez((x,1910),(x-26,1910-h*0.6),(x+(i-4)*16,1910-h),16)
        stroke(d,pts,30,7,(52,140,84,255))
        stroke(d,pts,9,3,(150,220,170,255))
    for i in range(3):
        x=420+i*150
        ellipse(d,(x,2140),62,24,fill=[(210,50,55),(52,140,220),(70,180,120)][i]+(255,),outline=INK+(255,),width=4)
        d.line([(x-30,2136),(x,2106)],fill=INK+(255,),width=7); d.line([(x+34,2136),(x,2106)],fill=INK+(255,),width=7)
    return img
def L6_vaccine(t=0,fridge_open=0.0):
    img=grad(SW,SH,(222,238,240),(196,224,226)); d=ImageDraw.Draw(img,'RGBA')
    d.rectangle([0,0,SW,1500],fill=(232,244,242,255))
    fill_rect(img,(0,1050,SW,1560),tile_tile((238,248,246),tw=126,seed=61))
    d=ImageDraw.Draw(img,'RGBA')
    fill_rect(img,(0,1560,SW,SH),tile_tile((224,232,228),tw=168,seed=67))
    d=ImageDraw.Draw(img,'RGBA')
    poster(img,(160,395,445,855),'sched'); poster(img,(870,395,1145,795),'wash')
    d=ImageDraw.Draw(img,'RGBA')
    # AC
    rrect(d,[430,395,880,535],24,fill=(246,248,248,255),outline=INK+(255,),width=5)
    for i in range(4): d.line([(470,487+i*12),(840,487+i*12)],fill=(170,190,196,255),width=6)
    text_c(d,(655,443),"24°C",40,(70,140,180))
    for i in range(5):
        x=520+i*70; d.line(bez((x,547),(x-24,620),(x+8,690),14),fill=(170,220,240,130),width=7)
    # fridge center (door opens to right)
    fx0,fy0,fx1,fy1=380,620,920,1620
    shadow(d,((fx0+fx1)/2,fy1+36),330,34,90)
    rrect(d,[fx0,fy0,fx1,fy1],30,fill=(244,247,247,255),outline=INK+(255,),width=8)
    # interior
    ix0,iy0,ix1,iy1=fx0+36,fy0+170,fx1-36,fy1-40
    rrect(d,[ix0,iy0,ix1,iy1],18,fill=(206,234,244,255),outline=INK+(255,),width=5)
    rng=random.Random(71)
    for row in range(3):
        yy=iy0+210+row*240
        d.rectangle([ix0+14,yy,ix1-14,yy+18],fill=(170,200,214,255),outline=INK+(255,))
        for i in range(4):
            cx=ix0+86+i*118
            if row==1 and i>=2:
                rrect(d,[cx-52,yy-118,cx+52,yy],12,fill=(120,190,240,255),outline=INK+(255,),width=4)
                text_c(d,(cx,yy-60),"ES",36,(255,255,255))
            else:
                rrect(d,[cx-50,yy-132,cx+50,yy],10,fill=(250,250,246,255),outline=INK+(255,),width=4)
                d.rectangle([cx-50,yy-92,cx+50,yy-48],fill=(56,214,176,255) if (i+row)%2 else (250,190,70,255))
                text_c(d,(cx,yy-70),"VAKSIN" if (i+row)%2 else "RIG",25,(24,40,44))
                for v in range(3):
                    ellipse(d,(cx-26+v*26,yy-112),10,14,fill=(220,242,250,255),outline=INK+(255,),width=2)
    # frost
    speckle(d,(ix0,iy0,ix1,iy1),260,(255,255,255),150,seed=73,r=(2,7))
    # top freezer door + display
    rrect(d,[fx0+24,fy0+24,fx1-24,fy0+150],18,fill=(238,244,244,255),outline=INK+(255,),width=5)
    rrect(d,[fx0+70,fy0+52,fx0+300,fy0+122],12,fill=(24,44,56,255),outline=INK+(255,),width=4)
    text_c(d,(fx0+185,fy0+88),"+4°C",52,(120,255,210))
    text_c(d,(fx1-170,fy0+88),"VAKSIN",40,(70,140,160))
    # open door panel swung right (perspective quad)
    op=fridge_open
    if op>0.02:
        dx=430*op
        pts=[(fx1-36,iy0),(fx1-36+dx,iy0+70*op),(fx1-36+dx,iy1-70*op),(fx1-36,iy1)]
        d.polygon(pts,fill=(238,246,246,255)); d.line(pts+[pts[0]],fill=INK+(255,),width=7,joint="curve")
        for row in range(3):
            yy=iy0+190+row*240
            d.line([(fx1-20,yy),(fx1-20+dx*0.92,yy+40*op)],fill=(170,200,214,255),width=16)
            for i in range(3):
                cx=fx1+40*op+i*dx*0.28
                if cx<fx1+dx-40:
                    rrect(d,[cx,yy-86,cx+44,yy-6],9,fill=(250,250,246,255),outline=INK+(255,),width=3)
                    d.rectangle([cx,yy-56,cx+44,yy-30],fill=(250,190,70,255))
        # cold fog spilling
        for i in range(9):
            cx=fx0+90+i*52; cy=fy1-30+math.sin(t*2+i)*18
            ellipse(d,(cx,cy),86,42,fill=(240,250,252,110))
    else:
        rrect(d,[ix0,iy0,ix1,iy1],18,fill=(240,246,246,255),outline=INK+(255,),width=5)
        d.rectangle([fx1-92,iy0+120,fx1-62,iy0+430],fill=(150,162,168,255),outline=INK+(255,))
        text_c(d,((fx0+fx1)/2,(iy0+iy1)/2),"RABIES",64,(90,160,180))
        text_c(d,((fx0+fx1)/2,(iy0+iy1)/2+76),"2–8 °C",48,(120,170,190))
    # steel table + tray + safety box + cold box + bench foreground
    d.rectangle([60,1380,420,1424],fill=(196,206,210,255),outline=INK+(255,))
    for xx in (88,364): d.rectangle([xx,1424,xx+26,1720],fill=(150,162,168,255),outline=INK+(255,))
    rrect(d,[110,1300,380,1384],14,fill=(226,234,236,255),outline=INK+(255,),width=5)
    for i in range(3):
        cx=160+i*78; rrect(d,[cx-24,1330,cx+24,1372],8,fill=(220,242,250,255),outline=INK+(255,),width=3)
    d.polygon([(930,1460),(1220,1460),(1180,1740),(970,1740)],fill=(70,140,220,255),outline=INK+(255,))
    d.rectangle([918,1418,1232,1472],fill=(52,110,190,255),outline=INK+(255,),width=5)
    text_c(d,(1075,1580),"COLD BOX",38,(255,255,255))
    rrect(d,[950,1160,1160,1360],16,fill=(250,200,40,255),outline=INK+(255,),width=6)
    text_c(d,(1055,1236),"SAFETY",36,(60,44,10)); text_c(d,(1055,1286),"BOX",36,(60,44,10))
    d.rectangle([1010,1184,1100,1204],fill=(60,44,10,255))
    # bench
    d.polygon([(180,1960),(1120,1960),(1060,2060),(240,2060)],fill=(110,76,46,255),outline=INK+(255,))
    for xx in (300,940): d.rectangle([xx,2060,xx+44,2260],fill=(84,58,36,255),outline=INK+(255,))
    return img
def L7_desk(t=0):
    img=grad(SW,SH,(52,44,40),(30,26,26)); d=ImageDraw.Draw(img,'RGBA')
    fill_rect(img,(0,0,SW,1500),wood_tile((92,64,42),plank=150,seed=79,vertical=True))
    d=ImageDraw.Draw(img,'RGBA'); d.rectangle([0,0,SW,1500],fill=(26,22,30,96))
    # bookshelf background
    for row in range(3):
        yy=300+row*330
        d.rectangle([70,yy+230,1226,yy+262],fill=(70,48,30,255),outline=INK+(255,))
        rng=random.Random(row+3); x=96
        while x<1160:
            bw=rng.uniform(44,78); bh=rng.uniform(168,224)
            col=rng.choice([(150,60,56),(56,96,140),(70,130,96),(180,140,70),(110,80,140),(190,190,180)])
            if rng.random()<0.12: x+=54; continue
            d.rectangle([x,yy+230-bh,x+bw,yy+230],fill=col+(255,),outline=INK+(255,))
            d.line([(x+8,yy+230-bh+22),(x+bw-8,yy+230-bh+22)],fill=(240,230,200,220),width=6)
            x+=bw+7
    # desk surface
    d.polygon([(0,1500),(SW,1500),(SW,SH),(0,SH)],fill=(122,84,50,255))
    for i in range(8):
        yy=1560+i*96; d.line([(0,yy),(SW,yy-24)],fill=(92,62,38,220),width=7)
    glow(img,(1010,900),520,(255,210,140),120); d=ImageDraw.Draw(img,'RGBA')
    # green banker's lamp right
    d.line([(1080,1500),(1040,1120)],fill=(150,120,60,255),width=20)
    ellipse(d,(1080,1510),110,30,fill=(120,94,46,255),outline=INK+(255,),width=5)
    d.pieslice([850,820,1210,1080],start=180,end=360,fill=(36,140,96,255),outline=INK+(255,),width=6)
    ellipse(d,(1030,960),150,44,fill=(255,232,170,255))
    # coffee, stethoscope, papers, magnifier
    ellipse(d,(250,1660),104,34,fill=(240,238,232,255),outline=INK+(255,),width=5)
    rrect(d,[176,1560,324,1664],20,fill=(246,244,238,255),outline=INK+(255,),width=5)
    ellipse(d,(250,1568),70,20,fill=(74,44,28,255))
    d.arc([318,1586,396,1652],start=270,end=90,fill=INK+(255,),width=11)
    for i in range(3):
        x=180+math.sin(t*2+i)*8
        d.line(bez((x+i*56,1520),(x+i*56-24,1440),(x+i*56+18,1370),14),fill=(240,240,240,110),width=8)
    d.line(bez3((880,1760),(760,1620),(920,1560),(1020,1680),30),fill=(40,44,52,255),width=17)
    ellipse(d,(1036,1700),54,54,fill=(190,198,204,255),outline=INK+(255,),width=6)
    ellipse(d,(1036,1700),32,32,fill=(226,232,236,255),outline=INK+(255,),width=4)
    for i,(px,py,rot) in enumerate([(120,1880,-4),(920,1960,3),(760,2140,-2)]):
        paper=Image.new("RGBA",(340,440),(0,0,0,0)); pd=ImageDraw.Draw(paper)
        pd.rectangle([4,4,336,436],fill=(248,246,238,255),outline=INK+(255,),width=4)
        for r in range(9): pd.line([(34,60+r*40),(306-(r%3)*46,60+r*40)],fill=(150,160,180,255),width=5)
        pd.rectangle([34,24,190,48],fill=(196,48,52,255))
        img.alpha_composite(paper.rotate(rot,expand=True),(px,py))
    d=ImageDraw.Draw(img,'RGBA')
    ellipse(d,(470,2050),120,120,outline=(150,120,60,255),width=17)
    ellipse(d,(470,2050),104,104,fill=(210,235,248,70))
    d.line([(556,2136),(690,2270)],fill=(90,64,36,255),width=34)
    return img
def L8_village(t=0,dark=0.0,zoom_diorama=True):
    img=grad(SW,SH,(16,26,52),(44,58,92)); d=ImageDraw.Draw(img,'RGBA')
    rng=random.Random(83)
    for _ in range(180): d.point((rng.uniform(0,SW),rng.uniform(0,1100)),fill=(255,255,240,rng.randint(90,255)))
    ellipse(d,(1060,330),92,92,fill=(242,240,224,255)); ellipse(d,(1022,306),82,82,fill=(24,38,68,255))
    glow(img,(1060,330),300,(220,230,255),70); d=ImageDraw.Draw(img,'RGBA')
    # hills + rice fields
    d.polygon([(0,980),(360,760),(760,940),(1080,780),(SW,920),(SW,1500),(0,1500)],fill=(30,62,58,255))
    d.polygon([(0,1240),(SW,1120),(SW,SH),(0,SH)],fill=(36,84,62,255))
    for i in range(7):
        yy=1320+i*132
        d.line(bez3((0,yy),(430,yy-70),(880,yy+30),(SW,yy-50),30),fill=(90,170,130,150),width=9)
        d.line(bez3((0,yy+44),(430,yy-26),(880,yy+74),(SW,yy-6),30),fill=(150,210,190,90),width=5)
    # houses grid diorama
    rng=random.Random(89); houses=[]
    for row in range(5):
        y=1180+row*196; scale=0.62+row*0.17
        for col in range(6):
            x=90+col*208+((row%2)*70-35)+rng.uniform(-16,16)
            if x>SW-60: continue
            houses.append((x,y,scale,rng.random()))
    houses.sort(key=lambda h:h[1])
    for idx,(x,y,s,seedv) in enumerate(houses):
        w,h=150*s,104*s
        shadow(d,(x,y+8),w*0.62,14*s,80)
        d.rectangle([x-w/2,y-h,x+w/2,y],fill=mix((226,214,192),(120,118,130),dark*0.5)+(255,),outline=INK+(255,),width=max(3,int(5*s)))
        d.polygon([(x-w*0.62,y-h),(x,y-h-64*s),(x+w*0.62,y-h)],fill=(150,70,52,255),outline=INK+(255,))
        # window lit unless extinguished by dark wave
        lit = seedv > dark*1.15
        flick=0.9+0.1*math.sin(t*7+idx*2.3)
        for dx in (-0.26,0.20):
            col=(255,int(196*flick),100) if lit else (36,42,58)
            d.rectangle([x+dx*w-17*s,y-h*0.68,x+dx*w+17*s,y-h*0.24],fill=col+(255,),outline=INK+(255,),width=max(2,int(4*s)))
            if lit: glow(img,(x+dx*w,y-h*0.46),int(70*s),(255,196,100),60)
            d=ImageDraw.Draw(img,'RGBA')
        d.rectangle([x-15*s,y-52*s,x+15*s,y],fill=(84,58,36,255),outline=INK+(255,),width=max(2,int(4*s)))
        # tree beside
        if idx%3==0:
            tx=x+w*0.72
            d.line([(tx,y),(tx,y-70*s)],fill=(70,50,34,255),width=int(11*s))
            ellipse(d,(tx,y-104*s),52*s,62*s,fill=(34,96,66,255),outline=INK+(255,),width=max(2,int(4*s)))
    # fireflies
    rng=random.Random(97)
    for i in range(42):
        x=(rng.uniform(0,SW)+math.sin(t*0.7+i)*36)%SW; y=rng.uniform(1050,2150)+math.cos(t*0.9+i*1.7)*24
        a=int(120+110*math.sin(t*3+i*2.1))
        if a>30: ellipse(d,(x,y),5,5,fill=(255,240,160,a))
    return img
def foreground_bamboo(img,t=0,n=3,blur=True):
    lay=layer(); d=ImageDraw.Draw(lay,'RGBA')
    xs=[30,1266,150,1146][:n] if n<=4 else [30,1266,150,1146,648][:n]
    for i in range(n):
        x=xs[i]+math.sin(t*0.8+i)*10
        d.rectangle([x-22,-40,x+22,SH+40],fill=(92,140,78,215))
        for yy in range(120,SH,340):
            d.rectangle([x-27,yy,x+27,yy+22],fill=(64,104,56,215))
            d.line([(x-22,yy+11),(x+22,yy+11)],fill=(180,220,160,200),width=5)
        d.line([(x-9,-40),(x-9,SH)],fill=(170,215,150,160),width=8)
        for k in range(5):
            yy=260+k*430+i*90
            pts=bez((x,yy),(x+150,yy-70),(x+250,yy+30),16)
            stroke(d,pts,19,4,(74,150,82,205))
    if blur: lay=lay.filter(ImageFilter.GaussianBlur(7))
    img.alpha_composite(lay,(0,0))
def foreground_curtain(img,t=0,side='left'):
    lay=layer()
    x0=-60 if side=='left' else SW-300
    pts=[]
    for i in range(25):
        yy=i*SH/24; sway=math.sin(i*0.9+t*1.4)*34
        pts.append((x0+sway,yy))
    pts2=[(x0+330+math.sin(i*0.9+1.2+t*1.4)*40,i*SH/24) for i in range(24,-1,-1)]
    fill_poly(lay,pts+pts2,batik_tile((96,62,88)),ow=6)
    lay=lay.filter(ImageFilter.GaussianBlur(4))
    img.alpha_composite(lay,(0,0))
