"""Character drawing: whole pose per frame, plan section 5 proportions.
H = head diameter px. Pose dict keys (all optional):
 facing: -1 left, 1 right, 0 front (tq offset via face_dx)
 hip:(x,y) absolute; if absent cx,ground used. lean deg, head_tilt deg, expr, blink 0..1
 armF/armB: (dx,dy) wrist offset in H from shoulder; handF/handB: relax/open/grip/point
 legF/legB: (dx,dy) ankle offset in H from hip; footF/footB planted y handled by caller
 sit:0..1 (torso upright, thighs forward), lie:0..1, breath phase, wound:0..1 alpha, sock
 propF: ('glass',fill) etc drawn at front wrist; carry: wood bundle on shoulder
"""
import math
from PIL import Image, ImageDraw
from core import *

SPECS={
 'darto':dict(total=3.5,torso_h=1.05,torso_w=0.85,arm=1.05,leg=1.25,hand=0.13,
   shirt=(217,201,163),pants=(30,58,95),shoe=(58,140,74)),
 'rani':dict(total=3.4,torso_h=1.0,torso_w=0.80,arm=1.0,leg=1.20,hand=0.13,
   shirt=(47,163,154),pants=(34,44,74),shoe=(240,244,242)),
 'dito':dict(total=2.9,torso_h=0.8,torso_w=0.75,arm=0.85,leg=0.90,hand=0.14,
   shirt=(242,194,48),pants=(34,44,74),shoe=(215,38,61)),
}
EXPR={
 'netral':(0,0,'flat'),'acuh':(8,0.5,'slant'),'lelah':(-12,2,'flat'),
 'gelisah':(10,0,'wave'),'ngeri':(-18,3,'O'),'pasrah':(0,2,'down'),
 'peduli':(-8,0,'smile'),'serius':(6,0,'flat'),'ceria':(-5,0,'bigsmile'),
 'kaget':(-15,3,'o'),'meringis':(14,4,'zig'),'berani':(10,0,'firm'),
 'lega':(-6,5,'smile'),'tidur':(0,2,'flat'),'sakit':(-14,2,'wave'),
}
def hand(d,c,r,shape,facing=1):
    ellipse(d,c,r,r,fill=SKIN+(255,),outline=INK+(255,),width=max(3,int(r*0.22)))
    if shape=='relax':
        ellipse(d,(c[0]+facing*r*0.85,c[1]-r*0.35),r*0.34,r*0.34,fill=SKIN+(255,),outline=INK+(255,),width=max(2,int(r*0.16)))
    elif shape=='open':
        for a in (-0.9,-0.3,0.35):
            x2=c[0]+math.cos(a)*r*1.38*(facing if facing else 1); y2=c[1]+math.sin(a)*r*1.38-r*0.22
            d.line([c,(x2,y2)],fill=INK+(255,),width=max(3,int(r*0.24)))
            ellipse(d,(x2,y2),r*0.16,r*0.16,fill=INK+(255,))
    elif shape=='grip':
        d.arc([c[0]-r*0.62,c[1]-r*0.62,c[0]+r*0.62,c[1]+r*0.62],start=300,end=120,fill=INK+(255,),width=max(3,int(r*0.2)))
    elif shape=='point':
        x2=c[0]+(facing if facing else 1)*r*2.1; y2=c[1]-r*0.25
        d.line([c,(x2,y2)],fill=INK+(255,),width=max(3,int(r*0.26)))
        ellipse(d,(x2,y2),r*0.15,r*0.15,fill=INK+(255,))
def shoe(d,ankle,H,who,facing,tilt=0):
    sp=SPECS[who]; L=0.55*H; hh=(0.20 if who=='dito' else 0.17 if who=='rani' else 0.10)*H
    f=facing if facing else 1
    x,y=ankle
    if who=='darto':  # sandal jepit
        d.polygon([(x-L*0.32,y+hh*0.5),(x+L*0.68*f,y+hh*0.5),(x+L*0.72*f,y+hh),(x-L*0.36,y+hh)],fill=sp['shoe']+(255,),outline=INK+(255,))
        d.line([(x,y-hh*0.4),(x+L*0.42*f,y+hh*0.55)],fill=sp['shoe']+(255,),width=max(2,int(H*0.032)))
        d.line([(x,y-hh*0.4),(x-L*0.15*f,y+hh*0.55)],fill=sp['shoe']+(255,),width=max(2,int(H*0.032)))
        return
    toe=(x+L*0.72*f,y+hh*0.35); heel=(x-L*0.30*f,y+hh*0.35)
    pts=[(x-L*0.30*f,y-hh*0.75),(x+L*0.18*f,y-hh*0.85),(x+L*0.55*f,y-hh*0.25),toe,
         (x+L*0.70*f,y+hh*0.62),(x-L*0.32*f,y+hh*0.62)]
    d.polygon(pts,fill=sp['shoe']+(255,))
    d.line(pts+[pts[0]],fill=INK+(255,),width=max(3,int(H*0.035)),joint="curve")
    # white sole + toe cap + laces
    d.polygon([(x-L*0.32*f,y+hh*0.30),(x+L*0.70*f,y+hh*0.30),(x+L*0.70*f,y+hh*0.62),(x-L*0.32*f,y+hh*0.62)],fill=(250,250,248,255),outline=INK+(255,))
    for i in range(3):
        lx=x+(0.02+i*0.14)*H*f
        d.line([(lx,y-hh*0.72+i*hh*0.16),(lx+0.10*H*f,y-hh*0.60+i*hh*0.16)],fill=(255,255,255,255),width=max(2,int(H*0.03)))
    if who=='rani':
        d.line([(x-L*0.28*f,y-hh*0.1),(x+L*0.6*f,y-hh*0.1)],fill=(47,163,154,255),width=max(3,int(H*0.05)))
def glass(d,c,H,fill=0.75,tilt=0,water=(150,205,235)):
    w,h=0.34*H,0.55*H; x,y=c
    pts=[(x-w/2,y-h/2),(x+w/2,y-h/2),(x+w*0.38,y+h/2),(x-w*0.38,y+h/2)]
    d.polygon(pts,fill=(210,235,248,110))
    wy=y-h/2+h*(1-fill)
    d.polygon([(x-w/2+4,wy),(x+w/2-4,wy),(x+w*0.38-3,y+h/2-4),(x-w*0.38+3,y+h/2-4)],fill=water+(205,))
    d.line([(x-w/2+4,wy),(x+w/2-4,wy)],fill=(235,250,255,255),width=3)
    d.line(pts+[pts[0]],fill=(240,250,255,255),width=max(3,int(H*0.028)),joint="curve")
    d.line([(x-w*0.30,y-h*0.38),(x-w*0.22,y+h*0.34)],fill=(255,255,255,190),width=max(3,int(H*0.045)))
def draw_char(img,who,cx,ground,H,pose=None):
    p=pose or {}; sp=SPECS[who]; d=ImageDraw.Draw(img,'RGBA')
    facing=p.get('facing',0); lean=math.radians(p.get('lean',3 if facing else 0))
    breath=math.sin(p.get('breath',0))*0.012
    sit=p.get('sit',0); lie=p.get('lie',0)
    total=sp['total']*H
    if 'hip' in p: hip=p['hip']
    else:
        hip_y=ground-sp['leg']*H*(1-0.42*sit)-0.06*H
        hip=(cx+p.get('hip_dx',0)*H,hip_y)
    # torso direction (up, leaned)
    up=(math.sin(lean)*(facing if facing else 1),-math.cos(lean))
    if lie>0:
        # lying: hip fixed, torso extends toward head_dir (default left)
        hd=p.get('head_dir',-1)
        up=(hd*math.cos(math.radians(8))*lie+up[0]*(1-lie), -math.sin(math.radians(8))*lie+up[1]*(1-lie))
        n=math.hypot(*up); up=(up[0]/n,up[1]/n)
    torso_h=sp['torso_h']*H*(1+breath)
    chest=(hip[0]+up[0]*torso_h,hip[1]+up[1]*torso_h)
    neck=(chest[0]+up[0]*0.10*H,chest[1]+up[1]*0.10*H)
    head_c=(neck[0]+up[0]*0.46*H+p.get('head_dx',0)*H,neck[1]+up[1]*0.46*H+p.get('head_dy',0)*H)
    perp=(-up[1],up[0])
    sh_w=sp['torso_w']*H/2; hip_w=sh_w*0.88
    if facing: sh_w*=0.88; hip_w*=0.92
    shoulderF=(chest[0]+perp[0]*sh_w*0.55,chest[1]+perp[1]*sh_w*0.55+0.04*H)
    shoulderB=(chest[0]-perp[0]*sh_w*0.55,chest[1]-perp[1]*sh_w*0.55+0.04*H)
    if facing:
        shoulderF=(chest[0]+facing*0.06*H,chest[1]+0.05*H)
        shoulderB=(chest[0]-facing*0.10*H,chest[1]+0.07*H)
    hipF=(hip[0]+perp[0]*hip_w*0.45,hip[1]+perp[1]*hip_w*0.45)
    hipB=(hip[0]-perp[0]*hip_w*0.45,hip[1]-perp[1]*hip_w*0.45)
    if facing:
        hipF=(hip[0]+facing*0.05*H,hip[1]); hipB=(hip[0]-facing*0.09*H,hip[1]+0.02*H)
    def wrist(sh,key,default):
        dx,dy=p.get(key,default); return (sh[0]+dx*H,sh[1]+dy*H)
    def ankle(hp,key,default):
        dx,dy=p.get(key,default); return (hp[0]+dx*H,hp[1]+dy*H)
    f=facing if facing else 1
    wF=wrist(shoulderF,'armF',(0.34*f,0.78)); wB=wrist(shoulderB,'armB',(-0.34*f,0.78))
    aF=ankle(hipF,'legF',(0.22*f,sp['leg']-0.06)); aB=ankle(hipB,'legB',(-0.22*f,sp['leg']-0.06))
    arm_l=sp['arm']*H; leg_l=sp['leg']*H
    lw=max(6,0.045*H); lw2=max(5,0.035*H)
    # contact shadow
    if p.get('shadow',True) and lie<0.5:
        shadow(d,(cx,ground+0.05*H),0.62*H,0.11*H,95)
    # ---- back limbs ----
    kneeB,aB2=ik(hipB,aB,leg_l*0.52,leg_l*0.52,bend_side=(f if facing else -1))
    stroke(d,bez(hipB,((hipB[0]+kneeB[0])/2,(hipB[1]+kneeB[1])/2),kneeB,12),lw,lw*0.9,shade(INK,1.6)+(255,))
    stroke(d,bez(kneeB,((kneeB[0]+aB2[0])/2,(kneeB[1]+aB2[1])/2),aB2,12),lw*0.9,lw2,shade(INK,1.6)+(255,))
    shoe(d,aB2,H,who,facing)
    elbowB,wB2=ik(shoulderB,wB,arm_l*0.52,arm_l*0.52,bend_side=(-f if facing else 1))
    stroke(d,bez(shoulderB,((shoulderB[0]+elbowB[0])/2,(shoulderB[1]+elbowB[1])/2),elbowB,12),lw,lw*0.9,shade(sp['shirt'],0.78)+(255,))
    stroke(d,bez(elbowB,((elbowB[0]+wB2[0])/2,(elbowB[1]+wB2[1])/2),wB2,12),lw*0.9,lw2,INK+(255,))
    if p.get('propB'): draw_prop(img,p['propB'],wB2,H,facing)
    hand(d,wB2,sp['hand']*H,p.get('handB','relax'),facing)
    # carry wood bundle on back shoulder
    if p.get('carry'):
        bx,by=shoulderB[0]-f*0.42*H,shoulderB[1]+0.02*H
        for i in range(4):
            off=(i-1.5)*0.085*H
            p0=(bx-0.44*H*f+off*0.72,by+0.30*H+off*0.70); p1=(bx+0.24*H*f+off*0.72,by-0.38*H+off*0.70)
            d.line([p0,p1],fill=(120,82,48,255),width=int(H*0.068))
            ellipse(d,p1,H*0.042,H*0.042,fill=(214,182,130,255),outline=INK+(255,),width=2)
        d.line([(bx-0.30*H*f,by+0.30*H),(bx+0.06*H*f,by-0.36*H)],fill=(70,50,30,255),width=int(H*0.04))
    # ---- torso bean ----
    tw=sh_w; bw=hip_w
    pts=[]
    for i in range(25):
        t=i/24; ang=math.pi*t  # right side top->bottom via perp
        pass
    # bean polygon: sample ellipse-ish along up axis
    bean=[]
    # right side bottom->top, then left side top->bottom; width profile keeps sides near-vertical
    prof=[(0.00,0.78),(0.10,0.96),(0.32,1.00),(0.58,0.99),(0.82,0.94),(0.96,0.80),(1.00,0.55)]
    def _hw(tt):
        for i in range(len(prof)-1):
            if prof[i][0]<=tt<=prof[i+1][0]:
                k=(tt-prof[i][0])/(prof[i+1][0]-prof[i][0]); return lerp(prof[i][1],prof[i+1][1],k)
        return prof[-1][1]
    for side in (1,-1):
        rng_i=range(25) if side==1 else range(24,-1,-1)
        for i in rng_i:
            tt=i/24
            center=(lerp(hip[0],chest[0],tt),lerp(hip[1],chest[1],tt))
            width=lerp(bw,tw,tt)*_hw(tt)
            bean.append((center[0]+perp[0]*side*width,center[1]+perp[1]*side*width))
    d.polygon(bean,fill=sp['shirt']+(255,))
    d.line(bean+[bean[0]],fill=INK+(255,),width=max(4,int(H*0.032)),joint="curve")
    # clothing details clipped roughly inside bean bbox
    if who=='darto':
        # koko placket + buttons
        for i in range(4):
            t=0.82-i*0.18; c=(lerp(hip[0],chest[0],t),lerp(hip[1],chest[1],t))
            ellipse(d,c,H*0.035,H*0.035,fill=(90,70,40,255))
        d.line([chest,hip],fill=shade(sp['shirt'],0.72)+(200,),width=max(3,int(H*0.03)))
        # sarung: plaid skirt hip->below knee
        sar_len=0.78*H
        top_l=(hip[0]-perp[0]*bw*1.02,hip[1]-perp[1]*bw*1.02)
        top_r=(hip[0]+perp[0]*bw*1.02,hip[1]+perp[1]*bw*1.02)
        sway=p.get('sarung_sway',0)*H
        bot_r=(hip[0]+perp[0]*bw*1.12+sway,hip[1]+sar_len)
        bot_l=(hip[0]-perp[0]*bw*1.12+sway,hip[1]+sar_len)
        if lie>0.5:
            bot_r=(hip[0]-up[0]*sar_len+perp[0]*bw,hip[1]-up[1]*sar_len+perp[1]*bw)
            bot_l=(hip[0]-up[0]*sar_len-perp[0]*bw,hip[1]-up[1]*sar_len-perp[1]*bw)
        fill_poly(img,[top_l,top_r,bot_r,bot_l],plaid_tile(),ow=max(4,int(H*0.03)))
        d=ImageDraw.Draw(img,'RGBA')
    elif who=='rani':
        # tunic hem + badge green cross + collar
        hem_y=hip[1]+0.10*H
        d.line([(hip[0]-bw,hem_y),(hip[0]+bw,hem_y)],fill=shade(sp['shirt'],0.7)+(255,),width=max(4,int(H*0.05)))
        bx,by=chest[0]+ (facing*0.10*H if facing else 0.20*H),chest[1]+0.16*H
        rrect(d,[bx-0.09*H,by-0.09*H,bx+0.09*H,by+0.09*H],int(H*0.03),fill=(245,248,245,255),outline=INK+(255,),width=3)
        d.rectangle([bx-0.025*H,by-0.065*H,bx+0.025*H,by+0.065*H],fill=(30,160,80,255))
        d.rectangle([bx-0.065*H,by-0.025*H,bx+0.065*H,by+0.025*H],fill=(30,160,80,255))
        # navy pants upper legs hint
        stroke(d,bez(hipF,((hipF[0]+ik(hipF,aF,leg_l*0.52,leg_l*0.52,bend_side=(f if facing else 1))[0][0])/2,(hipF[1]+ik(hipF,aF,leg_l*0.52,leg_l*0.52,bend_side=(f if facing else 1))[0][1])/2),ik(hipF,aF,leg_l*0.52,leg_l*0.52,bend_side=(f if facing else 1))[0],10),lw*2.1,lw*1.9,sp['pants']+(255,))
    else: # dito shorts
        for hp,ak in [(hipF,aF),(hipB,aB)]:
            knee,_=ik(hp,ak,leg_l*0.52,leg_l*0.52,bend_side=(f if facing else 1))
            mid=(lerp(hp[0],knee[0],0.75),lerp(hp[1],knee[1],0.75))
            stroke(d,bez(hp,((hp[0]+mid[0])/2,(hp[1]+mid[1])/2),mid,10),lw*2.3,lw*2.0,sp['pants']+(255,))
        d.line([(chest[0]-tw*0.7,chest[1]+0.12*H),(chest[0]+tw*0.7,chest[1]+0.12*H)],fill=(255,255,255,200),width=max(3,int(H*0.04)))
    # ---- front leg ----
    kneeF,aF2=ik(hipF,aF,leg_l*0.52,leg_l*0.52,bend_side=(f if facing else 1))
    if who!='darto' or lie>0.5:
        stroke(d,bez(hipF,((hipF[0]+kneeF[0])/2,(hipF[1]+kneeF[1])/2),kneeF,12),lw,lw*0.9,INK+(255,) if who=='dito' else sp['pants']+(255,) if who=='rani' else INK+(255,))
    stroke(d,bez(kneeF,((kneeF[0]+aF2[0])/2,(kneeF[1]+aF2[1])/2),aF2,12),lw*0.9,lw2,INK+(255,))
    if who=='dito':
        # white sock above shoe
        sock_top=(lerp(kneeF[0],aF2[0],0.78),lerp(kneeF[1],aF2[1],0.78))
        stroke(d,[sock_top,aF2],lw*1.7,lw*1.7,(250,250,248,255))
        d.line([sock_top,(sock_top[0]+0.09*H,sock_top[1])],fill=(215,38,61,255),width=max(3,int(H*0.035)))
    shoe(d,aF2,H,who,facing)
    # wound on LEFT calf = front leg when facing left / front-facing left side leg (front leg here)
    if p.get('wound',0)>0:
        wp=(lerp(kneeF[0],aF2[0],0.72),lerp(kneeF[1],aF2[1],0.72))
        a=int(255*p['wound'])
        for i,off in enumerate([-0.05,0.04]):
            d.line([(wp[0]-0.07*H,wp[1]+off*H),(wp[0]+0.07*H,wp[1]+off*H+0.05*H)],fill=(200,40,50,a),width=max(3,int(H*0.035)))
        if p.get('wound_glow'):
            glow(img,wp,int(0.34*H),(255,60,70),110); d=ImageDraw.Draw(img,'RGBA')
    # ---- head ----
    draw_head(img,who,head_c,H,p)
    d=ImageDraw.Draw(img,'RGBA')
    # ---- front arm ----
    elbowF,wF2=ik(shoulderF,wF,arm_l*0.52,arm_l*0.52,bend_side=(-f if facing else -1))
    # sleeve
    sleeve_end=(lerp(shoulderF[0],elbowF[0],0.42),lerp(shoulderF[1],elbowF[1],0.42))
    stroke(d,bez(shoulderF,((shoulderF[0]+elbowF[0])/2,(shoulderF[1]+elbowF[1])/2),elbowF,12),lw*1.15,lw,INK+(255,))
    stroke(d,[shoulderF,sleeve_end],lw*1.65,lw*1.45,sp['shirt']+(255,))
    stroke(d,bez(elbowF,((elbowF[0]+wF2[0])/2,(elbowF[1]+wF2[1])/2),wF2,12),lw*0.9,lw2,INK+(255,))
    if p.get('propF'): draw_prop(img,p['propF'],wF2,H,facing)
    hand(d,wF2,sp['hand']*H,p.get('handF','relax'),facing)
    return dict(head=head_c,chest=chest,hip=hip,wristF=wF2,wristB=wB2,ankleF=aF2,ankleB=aB2,kneeF=kneeF)
def draw_prop(img,prop,c,H,facing):
    d=ImageDraw.Draw(img,'RGBA'); kind=prop[0]
    if kind=='glass': glass(d,(c[0],c[1]-0.22*H),H*1.32,fill=prop[1] if len(prop)>1 else 0.75)
    elif kind=='notebook':
        x,y=c; d.polygon([(x-0.3*H,y-0.42*H),(x+0.3*H,y-0.36*H),(x+0.3*H,y+0.42*H),(x-0.3*H,y+0.36*H)],fill=(245,242,230,255),outline=INK+(255,))
        for i in range(5): d.line([(x-0.22*H,y-0.26*H+i*0.13*H),(x+0.22*H,y-0.21*H+i*0.13*H)],fill=(120,140,170,255),width=3)
        d.rectangle([x-0.3*H,y-0.42*H,x-0.2*H,y+0.36*H],fill=(47,163,154,255))
    elif kind=='syringe':
        f=facing if facing else 1; x,y=c
        # needle points forward-down toward upper arm
        d.line([(x-0.30*H*f,y-0.16*H),(x+0.28*H*f,y+0.14*H)],fill=(235,245,250,255),width=int(H*0.11))
        d.line([(x+0.28*H*f,y+0.14*H),(x+0.54*H*f,y+0.28*H)],fill=(150,162,172,255),width=max(2,int(H*0.028)))
        d.line([(x-0.44*H*f,y-0.22*H),(x-0.30*H*f,y-0.16*H)],fill=INK+(255,),width=int(H*0.05))
        d.line([(x-0.36*H*f,y-0.28*H),(x-0.24*H*f,y-0.04*H)],fill=INK+(255,),width=int(H*0.035))
        ellipse(d,(x-0.05*H*f,y+0.05*H),H*0.07,H*0.07,fill=(56,214,176,255))
    elif kind=='vial':
        x,y=c; rrect(d,[x-0.13*H,y-0.34*H,x+0.13*H,y+0.18*H],int(H*0.05),fill=(220,240,248,235),outline=INK+(255,),width=3)
        d.rectangle([x-0.13*H,y-0.05*H,x+0.13*H,y+0.18*H],fill=(245,248,245,255))
        d.rectangle([x-0.10*H,y-0.42*H,x+0.10*H,y-0.32*H],fill=(180,190,200,255),outline=INK+(255,),width=2)
    elif kind=='thermo':
        x,y=c; d.line([(x,y),(x+0.3*H,y-0.3*H)],fill=(240,240,240,255),width=int(H*0.07))
        ellipse(d,(x,y),H*0.06,H*0.06,fill=(220,50,60,255))
def draw_head(img,who,c,H,p):
    d=ImageDraw.Draw(img,'RGBA'); facing=p.get('facing',0)
    tilt=math.radians(p.get('head_tilt',0))
    r=H/2
    # rani ponytail behind
    if who=='rani':
        sway=p.get('hair_sway',0)*H
        top=(c[0]- (facing*0.28*H if facing else 0.30*H),c[1]-0.42*H)
        pts=bez3(top,(top[0]-0.34*H+sway,top[1]+0.35*H),(top[0]-0.30*H+sway*1.6,top[1]+0.85*H),(top[0]-0.12*H+sway*2,top[1]+1.15*H),24)
        stroke(d,pts,H*0.20,H*0.10,(32,26,30,255))
        ellipse(d,top,H*0.13,H*0.13,fill=(32,26,30,255))
    ellipse(d,c,r,r*0.96,fill=SKIN+(255,),outline=INK+(255,),width=max(4,int(H*0.032)))
    # hair / peci
    if who=='darto':
        # peci: tilted black cap dome
        pts=[]
        for i in range(21):
            ang=math.pi*(i/20)
            pts.append((c[0]-math.cos(ang)*r*0.94,c[1]-math.sin(ang)*r*0.72-r*0.30+ (i/20-0.5)*H*0.08))
        pts+= [(c[0]+r*0.94,c[1]-r*0.24),(c[0]-r*0.94,c[1]-r*0.34)]
        d.polygon(pts,fill=(24,24,30,255))
        d.line(pts+[pts[0]],fill=INK+(255,),width=max(3,int(H*0.03)),joint="curve")
        d.line([(c[0]-r*0.94,c[1]-r*0.32),(c[0]+r*0.94,c[1]-r*0.22)],fill=(70,70,84,255),width=max(3,int(H*0.04)))
    elif who=='rani':
        # hair cap top
        d.pieslice([c[0]-r,c[1]-r*0.96,c[0]+r,c[1]+r*0.96],start=180,end=360,fill=(32,26,30,255))
        d.rectangle([c[0]-r,c[1]-r*0.30,c[0]+r,c[1]-r*0.02],fill=(32,26,30,255))
        # fringe curve cut: redraw skin forehead arc
        ellipse(d,(c[0],c[1]-r*0.18),r*0.86,r*0.62,fill=SKIN+(255,))
        d.arc([c[0]-r*0.92,c[1]-r*0.95,c[0]+r*0.92,c[1]+r*0.25],start=180,end=360,fill=(32,26,30,255),width=int(H*0.13))
    else: # dito spikes
        base_y=c[1]-r*0.72
        for i,dx in enumerate([-0.30,-0.05,0.22]):
            tip=(c[0]+dx*H+(0.08*H if i==1 else 0),c[1]-r*1.14-(0.07*H if i==1 else 0))
            d.polygon([(c[0]+(dx-0.17)*H,base_y),(c[0]+(dx+0.17)*H,base_y),tip],fill=(24,24,30,255),outline=INK+(255,))
        d.arc([c[0]-r*0.9,c[1]-r*0.95,c[0]+r*0.9,c[1]+r*0.1],start=185,end=355,fill=(24,24,30,255),width=int(H*0.10))
    # face
    expr=p.get('expr','netral'); brow,eye,mouth=EXPR.get(expr,EXPR['netral'])
    blink=p.get('blink',0)
    fdx=(facing*0.18*H) if facing else p.get('face_dx',0)*H
    eye_y=c[1]+0.05*H; sep=0.17*H if not facing else 0.11*H
    eyes=[(c[0]+fdx-sep,eye_y),(c[0]+fdx+sep,eye_y)]
    if facing: eyes=[(c[0]+fdx+sep*0.4,eye_y),(c[0]+fdx-sep*1.5,eye_y-0.01*H)]
    look=p.get('look',0)*H
    for i,(ex,ey) in enumerate(eyes):
        if facing and i==1 and abs(facing)==1:
            pass # far eye still drawn smaller (tq feel)
        # brow
        bl=0.14*H; ang=math.radians(brow)*(1 if i==0 else -1)
        if expr in ('ngeri','kaget','lelah','peduli','ceria','lega'): ang=math.radians(brow)
        bx0,by0=ex-bl/2,ey-0.16*H+math.sin(ang)*bl/2
        bx1,by1=ex+bl/2,ey-0.16*H-math.sin(ang)*bl/2
        if expr=='gelisah' and i==1: by0-=0.05*H; by1-=0.05*H
        d.line([(bx0,by0),(bx1,by1)],fill=INK+(255,),width=max(3,int(H*0.035)))
        if blink>0.5 or eye in (2,5):
            d.arc([ex-0.07*H,ey-0.05*H,ex+0.07*H,ey+0.07*H],start=15,end=165,fill=INK+(255,),width=max(3,int(H*0.035)))
        elif eye==3:
            ellipse(d,(ex+look,ey),0.07*H,0.07*H,outline=INK+(255,),width=max(3,int(H*0.03)))
            ellipse(d,(ex+look,ey),0.022*H,0.022*H,fill=INK+(255,))
        elif eye==4:
            d.line([(ex-0.07*H,ey-0.03*H),(ex+0.07*H,ey+0.03*H)],fill=INK+(255,),width=max(3,int(H*0.04)))
        elif eye==1:
            d.arc([ex-0.07*H,ey-0.07*H,ex+0.07*H,ey+0.05*H],start=180,end=360,fill=INK+(255,),width=max(3,int(H*0.035)))
            ellipse(d,(ex+look,ey+0.01*H),0.035*H,0.035*H,fill=INK+(255,))
        else:
            ellipse(d,(ex+look,ey),0.045*H,0.045*H,fill=INK+(255,))
    if who=='rani':
        for ex,ey in eyes:
            ellipse(d,(ex,ey),0.14*H,0.14*H,outline=(30,30,38,255),width=max(3,int(H*0.025)))
        d.line([(eyes[0][0]+0.14*H,eyes[0][1]),(eyes[1][0]-0.14*H,eyes[1][1])],fill=(30,30,38,255),width=max(3,int(H*0.025)))
        d.line([(eyes[0][0]-0.14*H,eyes[0][1]),(c[0]-r*0.92,eyes[0][1]-0.03*H)],fill=(30,30,38,255),width=max(2,int(H*0.02)))
        d.line([(eyes[1][0]+0.14*H,eyes[1][1]),(c[0]+r*0.92,eyes[1][1]-0.03*H)],fill=(30,30,38,255),width=max(2,int(H*0.02)))
    # mustache darto
    mx,my=c[0]+fdx,c[1]+0.235*H
    if who=='darto':
        pts=bez((mx-0.17*H,my+0.02*H),(mx,my+0.055*H),(mx+0.17*H,my+0.02*H),16)
        stroke(d,pts,H*0.065,H*0.065,(40,36,36,255))
    # mouth
    my2=c[1]+0.30*H; mw=0.09*H
    if mouth=='flat': d.line([(mx-mw,my2),(mx+mw,my2)],fill=INK+(255,),width=max(3,int(H*0.035)))
    elif mouth=='slant': d.line([(mx-mw,my2+0.03*H),(mx+mw,my2-0.02*H)],fill=INK+(255,),width=max(3,int(H*0.035)))
    elif mouth=='wave':
        pts=[(mx-mw+i*(2*mw/8),my2+math.sin(i*1.6)*0.025*H) for i in range(9)]
        d.line(pts,fill=INK+(255,),width=max(3,int(H*0.035)),joint="curve")
    elif mouth=='O': ellipse(d,(mx,my2+0.02*H),0.045*H,0.058*H,fill=(70,24,30,255),outline=INK+(255,),width=3)
    elif mouth=='o': ellipse(d,(mx,my2),0.04*H,0.05*H,fill=(90,30,36,255),outline=INK+(255,),width=3)
    elif mouth=='down': d.arc([mx-mw,my2-0.02*H,mx+mw,my2+0.14*H],start=200,end=340,fill=INK+(255,),width=max(3,int(H*0.035)))
    elif mouth in ('smile','bigsmile'):
        w=mw*1.5 if mouth=='bigsmile' else mw*1.15
        d.arc([mx-w,my2-0.10*H,mx+w,my2+0.10*H],start=15,end=165,fill=INK+(255,),width=max(3,int(H*0.04)))
    elif mouth=='zig':
        pts=[(mx-mw+i*(2*mw/6),my2+(0.03*H if i%2 else -0.03*H)) for i in range(7)]
        d.line(pts,fill=INK+(255,),width=max(3,int(H*0.035)),joint="curve")
    elif mouth=='firm': d.line([(mx-mw,my2),(mx+mw,my2)],fill=INK+(255,),width=max(4,int(H*0.05)))
    if p.get('sweat'):
        for dx in (-0.42,0.45):
            sx,sy=c[0]+dx*H,c[1]-0.18*H
            d.polygon([(sx,sy-0.09*H),(sx-0.05*H,sy+0.05*H),(sx+0.05*H,sy+0.05*H)],fill=(150,205,235,220))
            ellipse(d,(sx,sy+0.05*H),0.05*H,0.05*H,fill=(150,205,235,220))
    if p.get('fever'):
        ellipse(d,(c[0]-0.30*H,c[1]+0.16*H),0.11*H,0.07*H,fill=(240,130,120,110))
        ellipse(d,(c[0]+0.30*H,c[1]+0.16*H),0.11*H,0.07*H,fill=(240,130,120,110))
# ---------- dog & virus ----------
def draw_dog(img,cx,ground,H,t=0,facing=-1,pose='stand',tail=1):
    """H = dito head unit; shoulder height 1.3H. facing -1 = head left."""
    d=ImageDraw.Draw(img,'RGBA'); f=facing
    bob=math.sin(t*18)*0.03*H if pose=='run' else math.sin(t*2.2)*0.012*H
    body_y=ground-0.92*H+bob; body_len=1.55*H
    shadow(d,(cx,ground+0.04*H),0.85*H,0.10*H,90)
    # tail curved up at rear
    rear=(cx-f*body_len*0.48,body_y-0.18*H)
    wag=math.sin(t*9)*0.10*H*tail
    stroke(d,bez3(rear,(rear[0]-f*0.34*H,rear[1]-0.30*H),(rear[0]-f*0.30*H+wag,rear[1]-0.62*H),(rear[0]-f*0.05*H+wag,rear[1]-0.72*H),20),H*0.11,H*0.06,(176,128,74,255))
    # legs (one-line, animated)
    leg_top=body_y+0.22*H
    phases=[0,math.pi,math.pi*0.9,math.pi*1.9] if pose=='run' else [0.2,2.8,0.5,3.1]
    xs=[0.52,0.34,-0.36,-0.54]
    for i in range(4):
        hip=(cx+f*xs[i]*H,leg_top)
        if pose=='run':
            swing=math.sin(t*18+phases[i])*0.42*H; lift=max(0,math.cos(t*18+phases[i]))*0.30*H
            foot=(hip[0]+swing,ground-lift)
        elif pose=='crouch':
            foot=(hip[0]+f*(0.18 if i<2 else -0.22)*H,ground)
        else:
            foot=(hip[0]+(0.06 if i%2 else -0.04)*H,ground)
        knee=((hip[0]+foot[0])/2+f*0.10*H,(hip[1]+foot[1])/2)
        col=(150,104,58,255) if i%2 else (201,154,91,255)
        stroke(d,bez(hip,knee,foot,14),H*0.10,H*0.065,col)
        ellipse(d,(foot[0]+f*0.06*H,foot[1]-0.02*H),H*0.09,H*0.045,fill=col)
    # body bean
    crouch=0.16*H if pose=='crouch' else 0
    bean=[]
    for i in range(40):
        ang=i/40*2*math.pi
        x=cx+math.cos(ang)*body_len/2
        y=body_y+crouch+math.sin(ang)*0.34*H*(1-0.15*max(0,math.cos(ang)*f))
        bean.append((x,y))
    d.polygon(bean,fill=(201,154,91,255)); d.line(bean+[bean[0]],fill=INK+(255,),width=max(3,int(H*0.03)),joint="curve")
    ellipse(d,(cx+f*0.46*H,body_y+crouch+0.16*H),0.24*H,0.17*H,fill=(238,220,190,255))  # cream chest
    ellipse(d,(cx-f*0.30*H,body_y+crouch-0.12*H),0.30*H,0.18*H,fill=(176,128,74,160))  # patch
    # head
    hx=cx+f*(body_len*0.52+0.10*H); hy=body_y+crouch-0.28*H+(0.22*H if pose=='crouch' else 0)
    if pose=='bite': hx+=f*0.30*H; hy+=0.42*H
    ellipse(d,(hx,hy),0.34*H,0.30*H,fill=(201,154,91,255),outline=INK+(255,),width=max(3,int(H*0.03)))
    # snout
    sx=hx+f*0.34*H
    d.polygon([(hx+f*0.10*H,hy-0.10*H),(sx+f*0.16*H,hy+0.02*H),(sx+f*0.10*H,hy+0.20*H),(hx+f*0.05*H,hy+0.22*H)],fill=(238,220,190,255),outline=INK+(255,))
    ellipse(d,(sx+f*0.15*H,hy+0.03*H),0.065*H,0.055*H,fill=(20,18,20,255))
    d.line([(sx+f*0.10*H,hy+0.14*H),(hx+f*0.16*H,hy+0.18*H)],fill=INK+(255,),width=max(2,int(H*0.025)))
    # floppy ear
    ear=[(hx-f*0.05*H,hy-0.28*H),(hx-f*0.34*H,hy-0.18*H),(hx-f*0.30*H,hy+0.28*H),(hx-f*0.02*H,hy+0.16*H)]
    d.polygon(ear,fill=(140,96,52,255)); d.line(ear+[ear[0]],fill=INK+(255,),width=max(3,int(H*0.028)),joint="curve")
    ellipse(d,(hx+f*0.10*H,hy-0.08*H),0.045*H,0.045*H,fill=INK+(255,))
    ax0,ax1=sorted([hx+f*0.02*H,hx+f*0.20*H]); d.arc([ax0,hy-0.20*H,ax1,hy-0.08*H],start=200,end=330,fill=INK+(255,),width=max(2,int(H*0.025)))
    # collar
    d.line([(hx-f*0.30*H,hy+0.05*H),(hx-f*0.16*H,hy+0.38*H)],fill=(190,50,55,255),width=int(H*0.07))
    return (sx+f*0.18*H,hy+0.06*H)  # nose tip
def draw_virus(img,c,V,angle=0,alpha_v=255,glow_a=120,spike=1.0,squash=1.0):
    """Si Peluru: bullet, length V, width .42V, tip up rotated by angle deg."""
    if glow_a: glow(img,c,int(V*0.85),(255,60,70),glow_a)
    lay=Image.new("RGBA",(int(V*2.2),int(V*2.2)),(0,0,0,0)); d=ImageDraw.Draw(lay,'RGBA')
    cx,cy=V*1.1,V*1.1; w=0.42*V*squash; h=V
    pts=[]
    for i in range(41):
        t=i/40; ang=math.pi*t
        x=cx-math.cos(ang)*w/2
        y=cy+h/2-(math.sin(ang)**0.75)*h*0.92
        pts.append((x,y))
    pts+=[(cx+w/2,cy+h/2),(cx-w/2,cy+h/2)]
    # gradient-ish: draw slices
    for i in range(24):
        tt=i/24; col=mix((200,30,43),(90,11,20),tt)
        yy=cy-h*0.42+tt*h*0.92
        half=w/2*math.sin(math.pi*clamp((yy-(cy-h/2))/h))**0.35 if yy<cy+h/2 else w/2
        half=max(half,w*0.06)
        d.line([(cx-half,yy),(cx+half,yy+h/24+2)],fill=col+(alpha_v,),width=int(h/24+3))
    d.line(pts+[pts[0]],fill=(60,5,12,alpha_v),width=max(3,int(V*0.03)),joint="curve")
    # ridges + rings at base
    for i,tt in enumerate([0.55,0.72,0.88]):
        yy=cy-h/2+tt*h
        d.arc([cx-w/2,yy-0.10*V,cx+w/2,yy+0.10*V],start=10,end=170,fill=(255,120,120,alpha_v),width=max(2,int(V*0.025)))
    for i in range(3):
        yy=cy+h/2-(i+1)*0.07*V
        d.line([(cx-w/2,yy),(cx+w/2,yy)],fill=(255,170,170,alpha_v),width=max(2,int(V*0.028)))
    # spikes
    import random as _r; rng=_r.Random(11)
    for i in range(26):
        tt=rng.random(); side=1 if rng.random()<0.5 else -1
        yy=cy-h/2+tt*h*0.9; half=w/2*math.sin(math.pi*clamp(tt))**0.4
        x=cx+side*half*rng.uniform(0.5,1.0)
        ex=x+side*0.07*V*spike; ey=yy-0.05*V*spike
        d.line([(x,yy),(ex,ey)],fill=(255,90,95,alpha_v),width=max(2,int(V*0.03)))
        ellipse(d,(ex,ey),V*0.028,V*0.028,fill=(255,140,140,alpha_v))
    # glowing tip + highlight
    ellipse(d,(cx,cy-h*0.46),V*0.07,V*0.10,fill=(255,90,95,alpha_v))
    d.line([(cx-w*0.22,cy-h*0.30),(cx-w*0.26,cy+h*0.28)],fill=(255,200,200,int(alpha_v*0.75)),width=max(3,int(V*0.05)))
    if alpha_v<255:
        # stealth rim
        d.line(pts+[pts[0]],fill=(255,110,115,220),width=max(3,int(V*0.035)),joint="curve")
    lay=lay.rotate(-angle,expand=False,resample=Image.BICUBIC)
    img.alpha_composite(lay,(int(c[0]-V*1.1),int(c[1]-V*1.1)))
