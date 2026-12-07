from shots_common import *
from shots_a import _alley_bite, _glass_fg

def S20(t,f,dur):
    # exterior pos at rainy night, Rani silhouette writing in window
    bg=grad(SW,SH,(18,30,54),(30,44,70))
    d=ImageDraw.Draw(bg,'RGBA'); rng=random.Random(61)
    for _ in range(90): d.point((rng.uniform(0,SW),rng.uniform(0,700)),fill=(255,255,240,160))
    ellipse(d,(1080,300),76,76,fill=(240,238,220,255)); ellipse(d,(1046,278),68,68,fill=(22,36,62,255))
    # building
    d.rectangle([170,760,1130,1760],fill=(226,234,228,255),outline=INK+(255,),width=8)
    d.polygon([(110,790),(650,540),(1190,790)],fill=(140,64,50,255),outline=INK+(255,))
    for i in range(9): d.line([(170+i*116,776),(650,556+i*3)],fill=(104,46,36,220),width=8)
    rrect(d,[330,830,970,990],18,fill=(30,140,90,255),outline=INK+(255,),width=6)
    text_c(d,(650,884),"POS KESEHATAN",58,(255,255,255))
    text_c(d,(650,944),"DESA SUKAMAJU",36,(220,245,230))
    d.rectangle([622,620,678,740],fill=(255,255,255,255),outline=INK+(255,),width=4)
    d.rectangle([590,652,710,708],fill=(255,255,255,255),outline=INK+(255,),width=4)
    d.rectangle([636,632,664,728],fill=(30,160,80,255)); d.rectangle([602,666,698,694],fill=(30,160,80,255))
    # lit window with Rani writing
    window_bars(bg,(250,1080,620,1520),night=True,rain=0.4,t=t,curtain=False)
    glow(bg,(435,1300),380,(255,205,130),110)
    mid=layer()
    pose=sit_pose(facing=1,expr='serius',armF=(0.52,0.52+math.sin(t*16)*0.03),armB=(0.30,0.66),
        handF='grip',handB='relax',lean=12,breath=t*6,blink=blink(t))
    draw_char(mid,'rani',410,1600,205,pose)
    d=ImageDraw.Draw(mid,'RGBA')
    d.rectangle([470,1400,660,1440],fill=(110,76,46,255),outline=INK+(255,))
    d.polygon([(500,1400),(630,1390),(640,1350),(510,1360)],fill=(250,248,240,255),outline=INK+(255,))
    # door + neon flicker + puddle
    d=ImageDraw.Draw(bg,'RGBA')
    d.rectangle([760,1160,980,1760],fill=(84,60,40,255),outline=INK+(255,),width=6)
    d.rectangle([800,1220,940,1440],fill=(255,220,150,255),outline=INK+(255,),width=5)
    ellipse(d,(930,1480),15,15,fill=(220,190,110,255),outline=INK+(255,),width=3)
    flick=0.85+0.15*math.sin(t*39)
    glow(bg,(870,1080),330,(200,245,230),int(120*flick))
    d=ImageDraw.Draw(bg,'RGBA')
    rrect(d,[720,1046,1020,1096],24,fill=(245,252,250,255),outline=(120,140,140,255),width=5)
    d.rectangle([0,1760,SW,SH],fill=(44,56,70,255))
    for i in range(6):
        yy=1810+i*84; d.line([(0,yy),(SW,yy-18)],fill=(70,88,104,160),width=6)
    ellipse(d,(650,1990),560,110,fill=(120,180,225,90))
    ellipse(d,(435,1960),260,60,fill=(255,205,130,90))
    ellipse(d,(870,2050),240,54,fill=(200,245,230,70))
    # banana + fence silhouettes
    for x in (90,1210):
        d.line(bez((x,1760),(x-30,1300),(x,980),18),fill=(26,54,44,255),width=30)
        for a in (-2.6,-2.0,-1.3,-0.6):
            ex=x+math.cos(a)*300; ey=980+math.sin(a)*210+80
            stroke(d,bez3((x,980),(x+math.cos(a)*170,980+math.sin(a)*150-60),(ex,ey-30),(ex+math.cos(a)*60,ey+80),20),46,9,(30,76,54,255))
    fg=rain_fg(t,110)
    return bg,mid,fg,cam_move(t,0.98,1.14,-30,20,80,-50)
def _act_cup(a):
    """Shared action timeline a 0..1. Returns pose kwargs + glass state."""
    # phases: reach .0-.25, grip .25, lift .25-.62, lip .66, spasm .66-.86, push away .86-1
    if a<0.25:
        k=ease(seg(a,0,0.25)); armF=(lerp(-0.30,-0.64,k),lerp(0.70,0.64,k)); handF='open' if k>0.4 else 'relax'; expr='lelah'
    elif a<0.62:
        k=ease(seg(a,0.25,0.62)); armF=(lerp(-0.64,-0.30,k),lerp(0.64,0.00,k)); handF='grip'; expr='gelisah'
    elif a<0.86:
        k=seg(a,0.62,0.86); shake=math.sin(a*260)*0.035*k
        armF=(-0.30+shake,0.00+shake*0.6); handF='grip'; expr='ngeri'
    else:
        k=ease(seg(a,0.86,1.0)); armF=(lerp(-0.30,-0.84,k),lerp(0.00,0.50,k)); handF='open'; expr='ngeri'
    return armF,handF,expr
def S21(t,f,dur):
    bg=L4_pos(t,rain=0.7)
    mid=layer()
    a=t*0.55
    armF,handF,expr=_act_cup(a)
    pose=sit_pose(facing=-1,expr=expr,armF=armF,armB=(0.36,0.72),handF=handF,handB='relax',
        lean=9,breath=t*10,blink=blink(t),propF=('glass',0.8) if a>=0.22 else None,wound=0.4)
    # bed he sits on edge
    bed(mid,(120,1330,900,1580),blanket=(88,140,170))
    draw_char(mid,'darto',560,1860,312,pose)
    # glass on bedside table before grip
    d=ImageDraw.Draw(mid,'RGBA')
    table_round(mid,(300,1560),210,48,220)
    if a<0.22: glass(d,(330,1430),210,fill=0.8)
    teko(mid,(210,1450),0.8)
    # Rani opposite holding register, far from face
    pose_r=dict(facing=1,expr='peduli',lean=4,legF=(0.24,1.14),legB=(-0.24,1.14),
        armF=(0.42,0.58),armB=(0.18,0.66),handF='grip',handB='grip',propF=('notebook',),
        breath=t*6,blink=blink(t,4),hair_sway=math.sin(t*3)*0.04)
    draw_char(mid,'rani',960,1840,302,pose_r)
    fg=layer(); foreground_curtain(fg,t,'left')
    # IV pole fg right edge blur
    d=ImageDraw.Draw(fg,'RGBA'); d.line([(1240,300),(1240,SH)],fill=(150,158,164,255),width=20)
    fg=fg.filter(ImageFilter.GaussianBlur(3))
    return bg,mid,fg,cam_move(t,1.05,1.12,30,-14,16,-20)
def S22(t,f,dur):
    bg=L4_pos(t,rain=0.7)
    mid=layer()
    a=0.55+t*0.45
    armF,handF,expr=_act_cup(a)
    # CU: big character, head center-frame
    pose=sit_pose(facing=-1,expr=expr,armF=armF,armB=(0.36,0.72),handF=handF,handB='relax',
        lean=10,breath=t*14,blink=0,propF=('glass',0.8) if a<0.92 else None,sweat=True)
    bed(mid,(-80,1500,980,1820),blanket=(88,140,170))
    info=draw_char(mid,'darto',700,2240,520,pose)
    d=ImageDraw.Draw(mid,'RGBA')
    # throat tension lines
    hx,hy=info['head']
    if 0.62<a<0.92:
        for i in range(3):
            yy=hy+238+i*40
            d.line(bez((hx-210,yy),(hx-110,yy+24),(hx-16,yy),14),fill=(190,80,80,230),width=9)
        # water ripple rings at glass
        gx,gy=info['wristF'][0],info['wristF'][1]-0.18*520
        for rr in (60,96,132):
            d.ellipse([gx-rr,gy-rr*0.4,gx+rr,gy+rr*0.4],outline=(170,225,252,190),width=6)
    if a>=0.90:
        # glass falling to sheet + spill
        k=ease(seg(a,0.90,1.0)); gx=lerp(info['wristF'][0],420,k); gy=lerp(info['wristF'][1]-90,1660,k*k)
        glass(d,(gx,gy),300,fill=0.35)
        ellipse(d,(430,1740),190*k+30,44*k+10,fill=(150,205,235,190))
        for i in range(12):
            ang=i*2*math.pi/12
            ellipse(d,(gx+math.cos(ang)*130*k,gy+math.sin(ang)*80*k),10,13,fill=(190,230,252,230))
    fg=dust_fg(t,12,seed=67,col=(220,240,235))
    return bg,mid,fg,cam_move(t,1.10,1.18,14,-10,0,-14)
def S23(t,f,dur):
    bg=L4_pos(t,rain=1.0)
    mid=layer()
    # Darto shrinks in background bed
    shrink=ease(seg(t,0.25,0.6))
    pose=sit_pose(facing=-1,expr='ngeri',armF=(lerp(0.4,-0.1,shrink),lerp(0.6,0.24,shrink)),
        armB=(lerp(0.36,0.05,shrink),lerp(0.7,0.30,shrink)),handF='open',handB='open',
        lean=lerp(8,22,shrink),breath=t*14,blink=0,head_dy=0.08*shrink)
    bed(mid,(560,1360,1240,1600),blanket=(88,140,170))
    draw_char(mid,'darto',900,1900,315,pose)
    # window burst open left: shutters swing, curtain billows, lantern flame bends
    d=ImageDraw.Draw(mid,'RGBA')
    swing=ease(seg(t,0.08,0.30))
    # shutter panels
    for side in (-1,1):
        hinge_x=648+side*330
        free_x=hinge_x-side*lerp(320,60,swing)
        pts=[(hinge_x,360),(free_x,420),(free_x,1080),(hinge_x,1140)]
        d.polygon(pts,fill=(104,72,44,255)); d.line(pts+[pts[0]],fill=INK+(255,),width=7,joint="curve")
        for i in range(6):
            yy=470+i*104
            d.line([(hinge_x,yy),(free_x,yy+34)],fill=(76,52,32,255),width=10)
    # billowing mosquito net / curtain
    billow=seg(t,0.12,0.5)
    pts=[]
    for i in range(21):
        yy=360+i*44; xx=330+math.sin(i*0.8+t*9)*40+billow*330*math.sin(i/20*math.pi)
        pts.append((xx,yy))
    pts2=[(330+math.sin(i*0.8+1+t*9)*40+billow*200*math.sin(i/20*math.pi),360+i*44) for i in range(20,-1,-1)]
    # translucent net
    net=layer(); nd=ImageDraw.Draw(net,'RGBA')
    nd.polygon(pts+[(150,1240),(150,360)],fill=(240,248,244,120))
    for i in range(12):
        yy=400+i*68; nd.line([(170,yy),(330+billow*300*math.sin(i/11*math.pi),yy+math.sin(t*9+i)*22)],fill=(255,255,255,130),width=3)
    mid.alpha_composite(net,(0,0))
    # wind streaks + leaves
    d=ImageDraw.Draw(mid,'RGBA')
    rng=random.Random(71)
    for i in range(16):
        y=rng.uniform(420,1500); x=(rng.uniform(0,SW)+t*900)%SW
        d.line(bez((x,y),(x+150,y-26),(x+300,y+8),14),fill=(230,245,250,150),width=6)
        ellipse(d,(x+320,y),20,11,fill=(90,160,90,230))
    lantern(mid,(300,1620),1.25,flame=0.75,t=t*3)
    fg=rain_fg(t,70)
    return bg,mid,fg,cam_move(t,1.04,1.12,-40,36,10,-14)
def S24(t,f,dur):
    bg=L4_pos(t,rain=0.5,neon=0.7)
    # dim overlay
    dim=layer(); ImageDraw.Draw(dim).rectangle([0,0,SW,SH],fill=(16,22,38,96)); bg.alpha_composite(dim,(0,0))
    mid=layer()
    # bed top edge + limp hand hanging
    bed(mid,(180,760,1180,1040),blanket=(70,116,150))
    d=ImageDraw.Draw(mid,'RGBA')
    sway=math.sin(t*2.2)*10*(1-t)
    stroke(d,bez((880,900),(940+sway,1120),(920+sway,1300),20),44,34,INK+(255,))
    stroke(d,bez((880,900),(940+sway,1120),(920+sway,1300),20),64,50,(217,201,163,255))
    hand(d,(920+sway,1330),52,'relax',facing=1)
    # wall clock second hand stops at t .45 (draw big clock right)
    wall_clock(mid,(960,540),138,hour=11,minute=59,second=(min(t,0.45)*30)%60,frame=(70,110,140))
    # lantern still flame
    lantern(mid,(220,560),1.05,flame=0.55,t=0)
    # glass rolls from bed to lens foreground, stops
    fg=layer(); d=ImageDraw.Draw(fg,'RGBA')
    k=ease(seg(t,0.10,0.88))
    gx=lerp(760,430,k); gy=lerp(1180,1860,k*k); gs=lerp(230,470,k)
    shadow(d,(gx,gy+gs*0.34),gs*0.42,26,100)
    # rotated glass lying
    gl=Image.new("RGBA",(int(gs),int(gs)),(0,0,0,0)); gd=ImageDraw.Draw(gl,'RGBA')
    glass(gd,(gs/2,gs/2),gs*1.5,fill=0.10)
    gl=gl.rotate(lerp(8,96,k)+k*220,expand=False,resample=Image.BICUBIC)
    fg.alpha_composite(gl,(int(gx-gs/2),int(gy-gs/2)))
    # spill trail
    for i in range(9):
        tt=i/9*k; ellipse(d,(lerp(760,430,tt)+math.sin(i*3)*40,lerp(1240,1900,tt*tt)),56,18,fill=(150,205,235,110))
    return bg,mid,fg,cam_move(t,1.06,1.14,20,-16,40,-30)
def S25(t,f,dur):
    bg=L8_village(t,dark=ease(seg(t,0.25,1.0))*0.85)
    mid=layer()
    # window frame foreground edges at start, opening as camera rises (frame scales out)
    k=ease(t); d=ImageDraw.Draw(mid,'RGBA')
    inset=lerp(150,-260,k)
    if inset>-200:
        d.rectangle([0,0,SW,inset+190],fill=(52,40,32,255))
        d.rectangle([0,SH-inset-190,SW,SH],fill=(52,40,32,255))
        d.rectangle([0,0,inset+120,SH],fill=(52,40,32,255))
        d.rectangle([SW-inset-120,0,SW,SH],fill=(52,40,32,255))
        d.rectangle([inset+120,inset+190,SW-inset-120,SH-inset-190],outline=(84,62,44,255),width=22)
    fg=dust_fg(t,14,seed=73,col=(255,230,180))
    return bg,mid,fg,cam_move(t,1.18,0.94,0,0,-40,60)
def S26(t,f,dur):
    bg=L8_village(t,dark=0.35+0.3*seg(t,0.8,1.0))
    mid=layer(); d=ImageDraw.Draw(mid,'RGBA')
    # timer ring center
    cx,cy,R=648,980,430
    glow(mid,(cx,cy),560,(255,210,140),80); d=ImageDraw.Draw(mid,'RGBA')
    ellipse(d,(cx,cy),R,R,fill=(18,28,48,205),outline=(240,230,200,255),width=10)
    # progress arc (9 min compressed)
    d.arc([cx-R+44,cy-R+44,cx+R-44,cy+R-44],start=-90,end=-90+360*ease(t),fill=(255,196,90,255),width=44)
    d.arc([cx-R+44,cy-R+44,cx+R-44,cy+R-44],start=-90,end=270,fill=(255,255,255,70),width=44)
    for i in range(12):
        a=i*math.pi/6
        d.line([(cx+math.sin(a)*(R-96),cy-math.cos(a)*(R-96)),(cx+math.sin(a)*(R-70),cy-math.cos(a)*(R-70))],fill=(240,230,200,255),width=8)
    remain=max(0,9*(1-t)); mm=int(remain); ss=int((remain-mm)*60)
    text_c(d,(cx,cy-70),f"{mm}:{ss:02d}",190,(255,244,220),stroke_w=6)
    text_c(d,(cx,cy+96),"1 NYAWA",64,(255,170,160))
    text_c(d,(cx,cy+176),"TIAP 9 MENIT",52,(220,232,245))
    # lantern that dies at end
    flame=1.0-seg(t,0.86,0.99)*0.92
    lantern(mid,(648,1720),1.35,flame=max(0.08,flame),t=t)
    if t>0.9:
        d=ImageDraw.Draw(mid,'RGBA')
        for i in range(7):
            yy=1500-(t-0.9)*900-i*36
            ellipse(d,(648+math.sin(i*2+t*8)*26,yy),22+i*5,16+i*4,fill=(200,205,215,110))
    fg=dust_fg(t,14,seed=79,col=(255,230,180))
    return bg,mid,fg,cam_move(t,1.0,1.16,0,0,30,-36)
def S27(t,f,dur):
    # rewind first 22% then Dito same alley angle as S07
    if t<0.22:
        # rewind visual: alley bite reversed-ish with scanlines/chromatic
        bg,mid,fg,c=_alley_bite(0.47-(t/0.22)*0.40,'darto',0.47,'acuh','gelisah')
        # chromatic offset copies
        comp=layer(); comp.alpha_composite(bg,(0,0)); comp.alpha_composite(mid,(0,0))
        arr=np.asarray(comp).astype(np.int16)
        shift=int(18*(1-t/0.22)+4)
        out=arr.copy()
        out[:,:,0]=np.roll(arr[:,:,0],shift,axis=1)
        out[:,:,2]=np.roll(arr[:,:,2],-shift,axis=1)
        # scanlines + tracking bar
        out[::6,:,:3]=(out[::6,:,:3]*0.55).astype(np.int16)
        bar=int((t/0.22)*SH)
        out[max(0,bar-40):bar+40,:,:3]=np.clip(out[max(0,bar-40):bar+40,:,:3]*1.5+40,0,255)
        bg2=Image.fromarray(np.clip(out,0,255).astype(np.uint8),'RGBA')
        d=ImageDraw.Draw(bg2,'RGBA')
        text_c(d,(648,520),"◀◀",120,(255,255,255),stroke_w=8)
        return bg2,layer(),fg,c
    tt=(t-0.22)/0.78
    return _alley_bite(tt,'dito',0.55,'ceria','kaget')
def S28(t,f,dur):
    bg=L2_alley(t,'golden')
    mid=layer()
    # Dito crouch then run left toward pos, Rani appears at door end
    if t<0.18:
        k=ease(seg(t,0,0.18))
        pose=dict(facing=-1,expr='berani',lean=lerp(8,26,k),hip=(760,lerp(1560,1660,k)),
            legF=(-0.52,0.62),legB=(0.44,0.58),armF=(-0.62,0.52),armB=(0.56,0.44),
            handF='grip',handB='grip',wound=0.95,breath=t*8,blink=blink(t))
        draw_char(mid,'dito',760,1860,305,pose)
    else:
        k=ease(seg(t,0.18,1.0)); cx=lerp(760,300,k)
        pose=run_pose(t,-1,'berani'); pose['wound']=0.95
        draw_char(mid,'dito',cx,1860,305,pose)
        # speed lines + dust at shoes
        d=ImageDraw.Draw(mid,'RGBA')
        for i in range(9):
            y=900+i*104; x=(i*211+t*1300)%SW
            d.line([(x,y),(x+190,y)],fill=(255,240,214,130),width=7)
        for i in range(8):
            ellipse(d,(cx+120+i*36,1850-math.sin(i*2+t*20)*16),26,15,fill=(230,205,170,130))
    if t>0.72:
        k=ease(seg(t,0.72,0.92))
        pose_r=dict(facing=1,expr='peduli',lean=5,legF=(0.24,1.14),legB=(-0.24,1.14),
            armF=(0.66,0.34),armB=(-0.34,0.72),handF='open',handB='relax',
            breath=t*6,blink=blink(t,2),hair_sway=math.sin(t*4)*0.05)
        draw_char(mid,'rani',lerp(90,210,k),1840,320,pose_r)
    fg=layer(); foreground_bamboo(fg,t*1.6,3)
    return bg,mid,fg,cam_move(t,1.04,1.10,70,-80,20,0)
def S29(t,f,dur):
    bg=L5_wash(t,water=ease(seg(t,0.72,0.9)))
    mid=layer()
    # Dito seated stool left, left leg raised toward basin
    pose=sit_pose(facing=1,expr='gelisah',armF=(0.36,0.66),armB=(-0.30,0.72),
        handF='grip',handB='grip',lean=8,breath=t*9,blink=blink(t),wound=0.95,
        legF=(0.74,0.20),legB=(0.34,0.92))
    draw_char(mid,'dito',400,1860,262,pose)
    # Rani crouches right, reaches tap handle, turns it
    crouch=ease(seg(t,0.10,0.34)); turn=ease(seg(t,0.62,0.78))
    hip_y=lerp(1500,1590,crouch)
    armF=(lerp(-0.36,-0.80,crouch),lerp(0.66,-0.72,crouch)+turn*0.08)
    pose_r=dict(facing=-1,expr='serius',lean=lerp(4,18,crouch),hip=(980,hip_y),
        legF=(-0.56,lerp(1.14,0.62,crouch)),legB=(0.42,lerp(1.14,0.66,crouch)),
        armF=armF,armB=(0.44,0.62),handF='grip' if t>0.58 else 'open',handB='relax',
        breath=t*6,blink=blink(t,5),hair_sway=math.sin(t*3)*0.04)
    draw_char(mid,'rani',980,1880,282,pose_r)
    fg=dust_fg(t,16,seed=83,col=(255,230,190))
    return bg,mid,fg,cam_move(t,1.05,1.16,26,-20,30,-36)
def S30(t,f,dur):
    bg=L5_wash(t,water=1.0)
    # zoom crop handled by camera; macro calf + hands + soap + water
    mid=layer()
    calf_insert(mid,(540,1000),470,t,wound=lerp(0.95,0.45,ease(t)),shoe_col=(215,38,61),sock=True,skin=(241,228,211))
    d=ImageDraw.Draw(mid,'RGBA')
    # soap bar in small hand scrubbing
    scrub=math.sin(t*18)*54
    hx,hy=820+scrub,1240+math.cos(t*18)*30
    stroke(d,bez((1280,900),(1120,1080),(hx,hy),18),36,28,INK+(255,))
    rrect(d,[hx-104,hy-58,hx+104,hy+58],30,fill=(86,190,120,255),outline=INK+(255,),width=6)
    text_c(d,(hx,hy),"SABUN",40,(255,255,255))
    hand(d,(hx+70,hy+44),58,'grip',facing=-1)
    # foam bubbles over wound growing then rinsing
    rng=random.Random(89)
    foam=ease(seg(t,0.15,0.55))*(1-0.45*seg(t,0.7,1.0))
    for i in range(int(70*foam)):
        x=560+rng.uniform(-300,300); y=1300+rng.uniform(-190,210); r=rng.uniform(16,52)
        ellipse(d,(x,y),r,r*0.82,fill=(255,255,255,205),outline=(190,225,245,255),width=4)
        ellipse(d,(x-r*0.3,y-r*0.3),r*0.28,r*0.2,fill=(255,255,255,255))
    # water streams over calf
    for i in range(9):
        x=360+i*52; sway=math.sin(t*15+i)*9
        d.line(bez((x,300),(x+sway,900),(x+sway*2,1560),22),fill=(170,225,252,165),width=11)
    for i in range(26):
        x=rng.uniform(240,920); y=(rng.uniform(0,SH)+t*1700)%SH
        ellipse(d,(x,y),9,15,fill=(210,240,255,220))
    # gentle pat at end
    if t>0.8:
        pat=math.sin(seg(t,0.8,1.0)*math.pi*3)*26
        hand(d,(300,1420-pat),62,'open',facing=1)
        stroke(d,bez((-30,1180),(140,1320),(300,1420-pat),16),34,27,INK+(255,))
    fg=dust_fg(t,20,seed=97,col=(200,240,255))
    return bg,mid,fg,cam_move(t,1.22,1.30,20,-14,-30,20)
def S31(t,f,dur):
    bg=L5_wash(t,dusk=ease(t)*0.85,water=1.0,timer=None)
    mid=layer()
    # wall timer set by Rani at start; big timer overlay in world
    remain=max(0,15*(1-ease(t))); mm=int(remain); ss=int((remain-mm)*60)
    d=ImageDraw.Draw(mid,'RGBA')
    rrect(d,[398,470,898,720],26,fill=(30,34,42,255),outline=INK+(255,),width=8)
    text_c(d,(648,578),f"{mm:02d}:{ss:02d}",150,(120,255,190))
    text_c(d,(648,678),"CUCI LUKA · SABUN + AIR",36,(220,235,230))
    # progress ring around timer
    d.arc([428,496,868,694],start=-90,end=-90+360*ease(t),fill=(86,214,176,255),width=12)
    # Rani seated reading left, Dito swinging leg right under tap
    pose_r=sit_pose(facing=1,expr='peduli',armF=(0.48,0.58),armB=(0.22,0.64),
        handF='grip',handB='grip',propF=('notebook',),lean=7,breath=t*5,blink=blink(t,6),
        hair_sway=math.sin(t*2.4)*0.04)
    chair(mid,(330,1500),1.0)
    draw_char(mid,'rani',330,1940,325,pose_r)
    swing=math.sin(t*7.5)*0.34
    pose_d=sit_pose(facing=-1,expr='lega' if t>0.6 else 'gelisah',
        armF=(-0.38,0.68),armB=(0.36,0.68),handF='grip',handB='grip',lean=5,
        breath=t*7,blink=blink(t,1),wound=0.5,legF=(-0.66+swing,0.66-abs(math.cos(t*7.5))*0.16),legB=(0.30,0.92))
    draw_char(mid,'dito',950,1940,310,pose_d)
    # red shoe swing arc trail
    d=ImageDraw.Draw(mid,'RGBA')
    for i in range(6):
        ang=math.sin(t*7.5-i*0.22)*0.34
        ellipse(d,(950-0.66*310+ang*310,1940-0.30*310),34-i*4,20-i*2,fill=(215,38,61,90-i*12))
    fg=dust_fg(t,18,seed=101,col=(255,226,190))
    return bg,mid,fg,cam(1.05,0,16)
def S32(t,f,dur):
    bg=grad(SW,SH,(30,70,84),(18,44,60))
    particles(bg,t*0.7,80,(190,240,235),seed=103)
    mid=layer()
    # virus center, envelope cracks as soap swarm attacks
    crack=ease(seg(t,0.35,0.95))
    vx,vy=648,1050+math.sin(t*6)*20*(1-crack)
    draw_virus(mid,(vx,vy),lerp(560,470,crack),angle=math.sin(t*8)*12*(1-crack)+crack*24,
               alpha_v=int(lerp(255,150,crack)),glow_a=int(lerp(150,50,crack)),spike=1-crack*0.8,squash=1-crack*0.22)
    d=ImageDraw.Draw(mid,'RGBA')
    # crack lines + shards
    if crack>0:
        rng=random.Random(107)
        for i in range(int(16*crack)):
            ang=rng.uniform(0,2*math.pi); r0=120; r1=120+220*crack*rng.uniform(0.5,1.0)
            pts=[(vx+math.cos(ang)*r0,vy+math.sin(ang)*r0*1.25)]
            for s in range(4):
                a2=ang+rng.uniform(-0.5,0.5); rr=lerp(r0,r1,(s+1)/4)
                pts.append((vx+math.cos(a2)*rr,vy+math.sin(a2)*rr*1.25))
            d.line(pts,fill=(255,240,220,255),width=7)
        for i in range(int(22*crack)):
            ang=i*2.4+t*2; rr=300+crack*260*((i*37)%10)/10
            x,y=vx+math.cos(ang)*rr,vy+math.sin(ang)*rr*1.2
            d.polygon([(x,y-26),(x+20,y+18),(x-20,y+18)],fill=(255,120,125,230),outline=(140,30,40,255))
    # soap molecules: round head + wiggly tail swarm inward
    rng=random.Random(109)
    for i in range(30):
        ang=i/30*2*math.pi+rng.uniform(-0.1,0.1)
        start_r=760; end_r=300
        k=ease(seg(t,rng.uniform(0,0.25),0.75))
        rr=lerp(start_r,end_r,k)+math.sin(t*9+i)*18
        x,y=vx+math.cos(ang)*rr,vy+math.sin(ang)*rr*1.18
        # tail pointing to virus
        tx,ty=vx+math.cos(ang)*(rr-120),vy+math.sin(ang)*(rr-120)*1.18
        pts=[(x,y)]
        for s in range(1,5):
            tt=s/4; pts.append((lerp(x,tx,tt)+math.sin(tt*9+t*12+i)*20,lerp(y,ty,tt)+math.cos(tt*9+i)*16))
        stroke(d,pts,15,9,(250,214,120,255))
        ellipse(d,(x,y),42,42,fill=(120,220,200,255),outline=INK+(255,),width=5)
        ellipse(d,(x-13,y-13),14,14,fill=(255,255,255,255))
    # foam bubbles
    for i in range(36):
        x=rng.uniform(80,SW-80); y=rng.uniform(300,SH-300); r=rng.uniform(14,48)
        ellipse(d,(x,y),r,r*0.85,fill=(255,255,255,90),outline=(200,240,250,200),width=4)
    fg=dust_fg(t,18,seed=113,col=(200,245,240))
    return bg,mid,fg,cam_move(t,1.0,1.18,0,0,20,-24)
def S33(t,f,dur):
    open_k=ease(seg(t,0.16,0.52))
    bg=L6_vaccine(t,fridge_open=open_k)
    mid=layer()
    # Rani opens fridge, takes vial to tray
    reach=ease(seg(t,0.04,0.16)); take=ease(seg(t,0.52,0.72)); place=ease(seg(t,0.72,0.92))
    if t<0.52:
        armF=(lerp(0.36,0.72,reach),lerp(0.70,0.10,reach)); handF='grip' if reach>0.7 else 'open'; propF=None; cx=330
    elif t<0.72:
        armF=(lerp(0.72,0.44,take),lerp(0.10,0.34,take)); handF='grip'; propF=('vial',); cx=330
    else:
        armF=(lerp(0.44,-0.52,place),lerp(0.34,0.58,place)); handF='grip' if place<0.85 else 'open'
        propF=('vial',) if place<0.85 else None; cx=330
    pose_r=dict(facing=1,expr='serius',lean=6,legF=(0.24,1.14),legB=(-0.24,1.14),
        armF=armF,armB=(-0.34,0.72),handF=handF,handB='relax',propF=propF,
        breath=t*6,blink=blink(t,7),hair_sway=math.sin(t*3.4)*0.05)
    draw_char(mid,'rani',cx,1900,340,pose_r)
    # Dito bench foreground swinging red shoes (big, bottom)
    swing=math.sin(t*8)*0.30
    pose_d=sit_pose(facing=0,expr='gelisah',armF=(0.52,0.74),armB=(-0.52,0.74),
        handF='grip',handB='grip',lean=4,breath=t*8,blink=blink(t,2),wound=0.5,
        legF=(0.34+swing,0.70),legB=(-0.34-swing,0.70))
    draw_char(mid,'dito',940,2100,282,pose_d)
    fg=dust_fg(t,14,seed=127,col=(210,245,240))
    return bg,mid,fg,cam_move(t,1.04,1.12,-56,56,26,-18)
def S34(t,f,dur):
    bg=L6_vaccine(t,fridge_open=0.35)
    mid=layer()
    # Dito seated bench center-left gripping edge, eyes shut at injection
    inject=seg(t,0.48,0.72)
    pose_d=sit_pose(facing=1,expr='meringis' if t>0.42 else 'gelisah',
        armF=(0.58,0.78),armB=(-0.20,0.62),handF='grip',handB='grip',lean=6,
        breath=t*9,blink=1 if t>0.42 else blink(t,3),wound=0.45)
    draw_char(mid,'dito',430,1820,290,pose_d)
    # Rani OTS right foreground, syringe to Dito upper arm (left arm = back arm screen)
    aim=ease(seg(t,0.14,0.48)); push=ease(seg(t,0.48,0.72)); withdraw=ease(seg(t,0.72,0.88))
    armF=(lerp(0.30,-0.36,aim)+withdraw*0.34,lerp(0.62,0.68,aim)+withdraw*0.22)
    pose_r=dict(facing=-1,expr='serius',lean=12,legF=(-0.26,1.14),legB=(0.26,1.14),
        armF=armF,armB=(-0.52,0.56),handF='grip',handB='open',propF=('syringe',),
        breath=t*6,blink=blink(t,8),hair_sway=math.sin(t*3)*0.04)
    info=draw_char(mid,'rani',900,1880,330,pose_r)
    d=ImageDraw.Draw(mid,'RGBA')
    # labels on tray syringes foreground
    rrect(d,[120,1640,560,1810],20,fill=(226,234,236,255),outline=INK+(255,),width=6)
    for i,(lab,col) in enumerate([("VAKSIN",(56,214,176)),("RIG",(250,190,70))]):
        yy=1696+i*66
        d.line([(170,yy),(420,yy)],fill=(235,245,250,255),width=26)
        d.line([(420,yy),(500,yy)],fill=(180,190,200,255),width=6)
        rrect(d,[196,yy-24,360,yy+24],10,fill=col+(255,),outline=INK+(255,),width=3)
        text_c(d,(278,yy),lab,34,(24,40,44))
    # cotton press after
    if t>0.86:
        k=ease(seg(t,0.86,1.0))
        cx,cy=lerp(info['wristF'][0],575,k),lerp(info['wristF'][1],1435,k)
        ellipse(d,(cx,cy),58,44,fill=(255,255,255,255),outline=(200,205,210,255),width=5)
        hand(d,(cx+40,cy+30),54,'grip',facing=-1)
    if 0.48<t<0.78:
        # sparkle at injection point (upper arm approx)
        for i in range(6):
            ang=i*math.pi/3+t*10
            d.line([(575+math.cos(ang)*30,1435+math.sin(ang)*30),(575+math.cos(ang)*58,1435+math.sin(ang)*58)],fill=(120,255,210,255),width=7)
    fg=dust_fg(t,12,seed=131,col=(210,245,240))
    return bg,mid,fg,cam_move(t,1.06,1.16,36,-26,20,-22)
def S35(t,f,dur):
    bg=layer(); tip=body_map(bg,t,prog=lerp(0.10,0.42,ease(seg(t,0,0.55))),blocked=True)
    mid=layer()
    vx,vy=tip
    stop=ease(seg(t,0.45,0.7))
    draw_virus(mid,(vx,vy),280,angle=math.sin(t*10)*14*(1-stop),glow_a=int(140*(1-stop*0.6)),squash=1-stop*0.14)
    d=ImageDraw.Draw(mid,'RGBA')
    # bamboo barrier closing across nerve path above virus
    close=ease(seg(t,0.30,0.62))
    bx,by=vx,vy-230
    for i in range(5):
        x=bx-260+i*130
        h=lerp(30,300,close)
        d.rectangle([x-34,by-h/2,x+34,by+h/2],fill=(120,180,96,255),outline=INK+(255,),width=5)
        for yy in range(int(by-h/2+44),int(by+h/2),64):
            d.line([(x-34,yy),(x+34,yy)],fill=(84,138,66,255),width=8)
    d.line([(bx-330,by-70),(bx+330,by-70)],fill=(96,68,44,255),width=16)
    d.line([(bx-330,by+70),(bx+330,by+70)],fill=(96,68,44,255),width=16)
    # antibodies lock on
    for i,(dx,dy,ang) in enumerate([(-240,-60,40),(240,-40,-40),(-190,210,120),(210,220,-120),(0,300,180)]):
        k=ease(seg(t,0.18+i*0.09,0.62+i*0.06))
        x=lerp(vx+dx*2.6,vx+dx,k); y=lerp(vy+dy*2.2,vy+dy,k)
        antibody(mid,(x,y),86,t,angle=ang+math.sin(t*6+i)*8)
    # mint glow at head (safe)
    glow(mid,(558,330),340,(90,240,200),int(90*seg(t,0.6,1.0)))
    fg=dust_fg(t,16,seed=137,col=(170,240,220))
    return bg,mid,fg,cam_move(t,1.04,1.14,0,-12,80,-90)
def S36(t,f,dur):
    # morning terrace, mirror S04 angle: glass fg left, Dito drinks calmly
    bg=L5_wash(t,dusk=0.0,water=0.0)
    # morning light wash
    glow(bg,(240,420),620,(255,224,160),110)
    mid=layer()
    lift=ease(seg(t,0.18,0.42)); sip=ease(seg(t,0.42,0.62)); lower=ease(seg(t,0.72,0.92))
    if t<0.42:
        armF=(lerp(0.44,0.36,lift),lerp(0.68,0.16,lift)); handF='grip' if lift>0.25 else 'open'; expr='ceria'; propF=('glass',0.82) if lift>0.2 else None
    elif t<0.72:
        armF=(lerp(0.36,0.24,sip),lerp(0.16,-0.02,sip)); handF='grip'; expr='lega'; propF=('glass',lerp(0.82,0.62,sip))
    else:
        armF=(lerp(0.24,0.44,lower),lerp(-0.02,0.68,lower)); handF='grip' if lower<0.85 else 'open'; expr='lega'; propF=('glass',0.62) if lower<0.85 else None
    pose=sit_pose(facing=0,expr=expr,armF=armF,armB=(-0.42,0.70),handF=handF,handB='relax',
        lean=5,breath=t*6,blink=1 if 0.46<t<0.68 else blink(t,4),wound=0.35,propF=propF)
    chair(mid,(820,1420),1.05)
    draw_char(mid,'dito',820,1880,340,pose)
    d=ImageDraw.Draw(mid,'RGBA')
    table_round(mid,(1040,1600),240,54,230)
    teko(mid,(1040,1480),0.85)
    if propF is None and t>=0.72: glass(d,(1000,1470),200,fill=0.62)
    fg=_glass_fg(t,0.82,shake=0)
    return bg,mid,fg,cam_move(t,1.04,1.14,24,-14,10,-20)
def S37(t,f,dur):
    bg=L2_alley(t,'morning')
    # dawn glow left (toward pos/light)
    glow(bg,(180,760),700,(255,224,160),140)
    mid=layer()
    if t<0.16:
        # put glass down, stand
        k=ease(seg(t,0,0.16))
        pose=sit_pose(facing=-1,expr='ceria',armF=(lerp(-0.44,-0.62,k),lerp(0.62,0.78,k)),
            armB=(0.36,0.70),handF='open',handB='relax',lean=lerp(5,14,k),
            breath=t*8,blink=blink(t),wound=0.3,hip=(820,lerp(1580,1500,k)))
        draw_char(mid,'dito',820,1900,320,pose)
        d=ImageDraw.Draw(mid,'RGBA'); table_round(mid,(560,1620),220,50,220); glass(d,(560,1500),210,fill=0.62)
    elif t<0.30:
        k=ease(seg(t,0.16,0.30))
        pose=dict(facing=-1,expr='berani',lean=lerp(10,28,k),hip=(800,lerp(1520,1640,k)),
            legF=(-0.54,0.60),legB=(0.46,0.56),armF=(-0.64,0.50),armB=(0.58,0.42),
            handF='grip',handB='grip',wound=0.3,breath=t*9,blink=blink(t))
        draw_char(mid,'dito',800,1900,320,pose)
    else:
        k=ease(seg(t,0.30,0.86)); cx=lerp(800,60,k)
        H=lerp(320,430,seg(t,0.62,0.86))  # passes lens
        pose=run_pose(t,-1,'ceria'); pose['wound']=0.3
        if k<0.98: draw_char(mid,'dito',cx,1920,H,pose)
        d=ImageDraw.Draw(mid,'RGBA')
        for i in range(10):
            y=760+i*116; x=(i*197+t*1500)%SW
            d.line([(x,y),(x+220,y)],fill=(255,244,220,140),width=8)
        # virus shadow behind shrinking
        sk=seg(t,0.34,0.80)
        if sk<1:
            sh=layer()
            draw_virus(sh,(lerp(1120,880,sk),lerp(1420,1580,sk)),lerp(520,120,sk),angle=96,alpha_v=190,glow_a=0)
            arr=np.asarray(sh).copy(); mask=arr[:,:,3]>10; arr[mask]=[16,14,28,int(170*(1-sk))]
            mid.alpha_composite(Image.fromarray(arr,'RGBA').filter(ImageFilter.GaussianBlur(7)),(0,0))
    # end card last 30%
    if t>0.72:
        k=ease(seg(t,0.72,0.84)); d=ImageDraw.Draw(mid,'RGBA')
        a=int(235*k)
        rrect(d,[168,760,1128,1340],44,fill=(16,42,52,a),outline=(86,214,176,a),width=9)
        text_c(d,(648,900),"CUCI 15 MENIT",86,(255,255,255))
        text_c(d,(648,1010),"SABUN + AIR MENGALIR",46,(190,240,228))
        d.line([(348,1072),(948,1072)],fill=(86,214,176,a),width=7)
        text_c(d,(648,1150),"LALU VAKSIN",86,(255,226,150))
        text_c(d,(648,1252),"SEBELUM GEJALA MUNCUL",42,(220,240,245))
        lantern(mid,(648,1520),1.2,flame=1.0,t=t)
    fg=layer(); foreground_bamboo(fg,t*1.5,2)
    return bg,mid,fg,cam_move(t,1.02,1.10,50,-60,40,-20)
