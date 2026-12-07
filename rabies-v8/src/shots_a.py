from shots_common import *

def S01(t,f,dur):
    bg=grad(SW,SH,(8,14,22),(4,8,14))
    glow(bg,(648,980),620,(120,20,30),int(90*seg(t,0,0.4)))
    particles(bg,t*0.6,90,(255,200,190),seed=7)
    mid=layer()
    reveal=ease(seg(t,0.08,0.55))
    y=lerp(1080,960,ease(t))+math.sin(t*5)*16
    ang=lerp(-24,14,ease(t))
    draw_virus(mid,(648,y),lerp(420,700,reveal),angle=ang,alpha_v=int(255*reveal),glow_a=int(170*reveal))
    fg=dust_fg(t,34,seed=11,col=(255,190,180))
    return bg,mid,fg,cam_move(t,1.0,1.22,0,0,30,-30)
def S02(t,f,dur):
    bg=grad(SW,SH,(14,30,44),(10,22,36))
    particles(bg,t*0.5,60,(150,230,215),seed=13)
    mid=layer(); d=ImageDraw.Draw(mid,'RGBA')
    cx,top,H=648,430,430
    body_silhouette(mid,(cx,top),H,alpha_v=96)
    d=ImageDraw.Draw(mid,'RGBA')
    # organs mint healthy (virus passes each)
    glow(mid,(cx,top+1.05*H),330,(70,230,190),70); d=ImageDraw.Draw(mid,'RGBA')
    organ_lungs(d,(cx,top+0.98*H),172,t)
    organ_heart(d,(cx,top+1.12*H),112,t)
    organ_liver(d,(cx+40,top+1.52*H),118,t)
    organ_kidneys(d,(cx,top+1.86*H),92,t)
    brain(mid,(cx,top),132,t,infect=0)
    # virus path left->right weaving past organs, never touching
    px=lerp(90,1210,ease(t)); py=980+math.sin(t*math.pi*3.2)*330
    d=ImageDraw.Draw(mid,'RGBA')
    for i in range(7):
        tt=max(0,t-i*0.016); gx=lerp(90,1210,ease(tt)); gy=980+math.sin(tt*math.pi*3.2)*330
        ellipse(d,(gx,gy),26-i*3,26-i*3,fill=(255,90,95,120-i*15))
    draw_virus(mid,(px,py),238,angle=78+math.sin(t*9)*10,glow_a=130)
    fg=dust_fg(t,20,seed=15,col=(170,240,225))
    return bg,mid,fg,cam_move(t,1.02,1.10,-46,46,0,-20)
def S03(t,f,dur):
    bg=grad(SW,SH,(16,34,48),(10,20,34))
    particles(bg,t*0.5,70,(150,230,215),seed=19)
    mid=layer()
    infect=ease(seg(t,0.52,1.0))
    stem=brain(mid,(600,900),430,t,infect=infect)
    # virus dives to brainstem, embeds at t .52
    dive=ease(seg(t,0,0.52))
    vx=lerp(1160,stem[0]+30,dive); vy=lerp(420,stem[1]-120,dive)
    draw_virus(mid,(vx,vy),lerp(360,270,dive),angle=lerp(120,178,dive),glow_a=150)
    if t>0.52:
        d=ImageDraw.Draw(mid,'RGBA'); k=seg(t,0.52,0.66)
        d.ellipse([stem[0]-260*k,stem[1]-120-150*k,stem[0]+260*k,stem[1]-120+150*k],outline=(255,90,95,int(220*(1-k))),width=12)
    fg=dust_fg(t,18,seed=21,col=(255,190,180))
    return bg,mid,fg,cam_move(t,1.0,1.28,50,-30,60,-70)
def _glass_fg(t,fill=0.8,shake=0.0):
    fg=layer(); d=ImageDraw.Draw(fg,'RGBA')
    x=320+math.sin(t*40)*shake; y=1260
    shadow(d,(x,y+300),210,34,90)
    # table edge bottom-left
    d.polygon([(-40,1560),(640,1510),(700,SH),(-40,SH)],fill=(104,72,44,255))
    for i in range(5): d.line([(-40,1700+i*130),(730,1640+i*130)],fill=(80,54,32,220),width=9)
    glass(d,(x,y),470,fill=fill)
    return fg.filter(ImageFilter.GaussianBlur(2))
def S04(t,f,dur):
    bg=L1_house(t)
    mid=layer()
    # Pak Darto seated behind table right, recoils from glass
    react=ease(seg(t,0.34,0.52)); tremble=math.sin(t*46)*0.012*seg(t,0.5,0.7)
    expr='acuh' if t<0.34 else 'ngeri' if t<0.78 else 'gelisah'
    armF=(lerp(0.42,0.78,react),lerp(0.66,0.06,react))
    armB=(lerp(-0.40,-0.72,react),lerp(0.66,0.14,react))
    pose=sit_pose(facing=0,expr=expr,armF=armF,armB=armB,
        handF='open' if react>0.4 else 'relax',handB='open' if react>0.4 else 'relax',
        lean=lerp(5,-9,react),breath=t*9,blink=blink(t),hip_dx=tremble,head_dy=-0.06*react,sweat=t>0.55)
    draw_char(mid,'darto',830,1740,292,pose)
    # chair hint + teko on side table
    d=ImageDraw.Draw(mid,'RGBA')
    table_round(mid,(1040,1580),250,56,240)
    teko(mid,(1040,1460),0.9)
    fg=_glass_fg(t,0.82,shake=3*seg(t,0.5,0.7))
    return bg,mid,fg,cam_move(t,1.04,1.16,26,-16,10,-24)
def S05(t,f,dur):
    bg=L1_house(t,light=1.0-0.55*t)
    mid=layer()
    # seated rubbing left calf wound, anxious
    rub=math.sin(t*10)*0.07
    pose=sit_pose(facing=1,expr='gelisah' if t>0.25 else 'acuh',
        armF=(0.52,0.96+rub),armB=(-0.34,0.70),handF='open',handB='relax',
        lean=13,breath=t*7,blink=blink(t,2),wound=0.85,wound_glow=t>0.4)
    chair(mid,(560,1420),1.05)
    draw_char(mid,'darto',560,1840,340,pose)
    fg=layer()
    flame=lerp(1.0,0.14,ease(seg(t,0.15,0.96)))
    lantern(fg,(1020,1620),1.55,flame=flame,t=t)
    fg=fg.filter(ImageFilter.GaussianBlur(2))
    return bg,mid,fg,cam_move(t,1.0,1.30,20,-10,60,-90)
def S06(t,f,dur):
    bg=L7_desk(t)
    mid=layer(); d=ImageDraw.Draw(mid,'RGBA')
    # open medical book center
    cx,cy=648,1240
    shadow(d,(cx,cy+430),520,52,110)
    for side in (-1,1):
        pts=[(cx,cy-330),(cx+side*500,cy-392),(cx+side*520,cy+330),(cx,cy+400)]
        d.polygon(pts,fill=(248,244,230,255)); d.line(pts+[pts[0]],fill=INK+(255,),width=7,joint="curve")
        for i in range(11):
            yy=cy-270+i*58
            d.line([(cx+side*56,yy),(cx+side*(452-(i%3)*40),yy-16)],fill=(140,150,168,255),width=7)
        # anatomy sketch on left page
        if side<0:
            ellipse(d,(cx-270,cy-40),96,150,outline=(150,90,90,255),width=7)
            ellipse(d,(cx-270,cy-216),62,66,outline=(150,90,90,255),width=7)
            d.line([(cx-270,cy-150),(cx-270,cy+120)],fill=(196,48,52,255),width=9)
            for i in range(4):
                yy=cy-110+i*56
                d.line([(cx-270,yy),(cx-356,yy+30)],fill=(150,90,90,255),width=6)
                d.line([(cx-270,yy),(cx-184,yy+30)],fill=(150,90,90,255),width=6)
    d.line([(cx,cy-330),(cx,cy+400)],fill=(190,180,160,255),width=12)
    text_c(d,(cx+270,cy-316),"RABIES",54,(90,70,60),serif=True)
    # stamp slams at t .18
    slam=ease(seg(t,0.10,0.18)); lift=ease(seg(t,0.24,0.42))
    sy=lerp(560,cy+60,slam)-lift*620
    if t<0.46:
        d=ImageDraw.Draw(mid,'RGBA')
        rrect(d,[cx+96,sy-150,cx+446,sy-52],22,fill=(90,64,36,255),outline=INK+(255,),width=7)
        d.rectangle([cx+226,sy-300,cx+316,sy-140],fill=(120,84,48,255),outline=INK+(255,),width=6)
        ellipse(d,(cx+271,sy-322),66,44,fill=(150,104,60,255),outline=INK+(255,),width=6)
        d.rectangle([cx+96,sy-52,cx+446,sy-26],fill=(196,48,52,255),outline=INK+(255,),width=5)
    if t>=0.18:
        # red stamp imprint rotated
        stamp=Image.new("RGBA",(560,240),(0,0,0,0)); sd=ImageDraw.Draw(stamp)
        sd.rounded_rectangle([10,10,550,230],radius=26,outline=(206,36,44,255),width=15)
        sd.rounded_rectangle([34,34,526,206],radius=18,outline=(206,36,44,210),width=6)
        text_c(sd,(280,96),"RABIES",96,(206,36,44))
        text_c(sd,(280,176),"99,9% FATAL",44,(206,36,44))
        speckle(sd,(10,10,550,230),160,(248,244,230),200,seed=5,r=(2,7))
        stamp=stamp.rotate(7,expand=True,resample=Image.BICUBIC)
        mid.alpha_composite(stamp,(cx-10,cy-70))
        if t<0.30:
            d=ImageDraw.Draw(mid,'RGBA'); k=seg(t,0.18,0.30)
            d.ellipse([cx+270-420*k,cy+40-170*k,cx+270+420*k,cy+40+170*k],outline=(255,220,190,int(190*(1-k))),width=10)
    # page flip right at t .62
    if t>0.58:
        k=ease(seg(t,0.58,0.92)); d=ImageDraw.Draw(mid,'RGBA')
        fx=cx+lerp(500,-60,k); lift2=math.sin(k*math.pi)*260
        pts=[(cx,cy-330),(fx,cy-392-lift2),(fx+20,cy+330-lift2*0.5),(cx,cy+400)]
        d.polygon(pts,fill=(252,248,236,255)); d.line(pts+[pts[0]],fill=INK+(255,),width=6,joint="curve")
        for i in range(8):
            yy=cy-240+i*66-lift2*0.6
            d.line([(cx+40,yy),(fx-30,yy-24)],fill=(150,160,180,220),width=6)
    fg=dust_fg(t,22,seed=23,col=(255,226,180))
    return bg,mid,fg,cam_move(t,1.16,0.98,0,30,-60,50)
def _alley_bite(t,who,contact_t,expr_before,expr_after,rewind=0.0):
    bg=L2_alley(t,'golden')
    mid=layer()
    H=262 if who=='darto' else 238
    ground=1570
    # walker moves right->left slowly, stops at contact, flinch, continues/dismiss
    if t<contact_t:
        cx=lerp(980,700,ease(seg(t,0,contact_t)))
        pose=walk_pose(t,-1,expr_before,carry=(who=='darto'))
    else:
        k=seg(t,contact_t,contact_t+0.16)
        cx=700-lerp(0,150,ease(seg(t,contact_t+0.16,1.0)))
        flinch=math.sin(k*math.pi)
        if who=='darto':
            pose=walk_pose(t,-1,expr_after if k>0.3 else 'kaget',carry=True,wound=0.9)
            if k<1:
                pose['legF']=(-0.30,1.16-0.34*flinch); pose['lean']=6+10*flinch
                pose['armF']=(-0.62,0.30); pose['handF']='open'
            else:
                pose['expr']='acuh'; pose['armF']=(-0.72,0.22); pose['handF']='open'  # dismiss wave
        else:
            pose=walk_pose(t,-1,expr_after,carry=False,wound=0.95)
            if k<1:
                pose['legF']=(-0.26,0.82-0.30*flinch); pose['lean']=8+12*flinch
                pose['armF']=(-0.58,0.34); pose['armB']=(0.52,0.30); pose['handF']='open'; pose['handB']='open'
            else:
                # look down at wound, stopped
                pose=dict(facing=-1,expr='kaget',lean=16,legF=(-0.30,0.82),legB=(0.28,0.84),
                    armF=(-0.40,0.78),armB=(0.34,0.66),handF='open',handB='relax',
                    wound=0.95,breath=t*8,blink=blink(t),head_dy=0.10)
    info=draw_char(mid,who,cx,ground,H,pose)
    # dog: emerges right fence, crouch, bite contact, retreat wagging
    calf=(info['ankleF'][0]+0.10*H,info['ankleF'][1]-0.34*H)
    appear=ease(seg(t,contact_t-0.30,contact_t-0.12))
    crouch_t=seg(t,contact_t-0.12,contact_t-0.03)
    bite_t=seg(t,contact_t-0.03,contact_t+0.02)
    retreat=ease(seg(t,contact_t+0.06,contact_t+0.30))
    dog_x=lerp(1330,calf[0]+300,appear)
    dog_x=lerp(dog_x,calf[0]+218,bite_t)
    dog_x=lerp(dog_x,1210,retreat)
    dog_pose='run' if appear<1 or retreat>0 else 'crouch' if crouch_t<1 else 'bite' if bite_t<1 or t<contact_t+0.06 else 'stand'
    if retreat>0: dog_pose='run'
    facing=-1 if retreat<0.5 else 1
    draw_dog(mid,dog_x,ground,205 if who=='dito' else 198,t=t,facing=facing,pose=dog_pose)
    if contact_t<=t<contact_t+0.10:
        d=ImageDraw.Draw(mid,'RGBA')
        for i in range(8):
            ang=i*math.pi/4+t*8
            d.line([(calf[0]+math.cos(ang)*26,calf[1]+math.sin(ang)*26),
                    (calf[0]+math.cos(ang)*64,calf[1]+math.sin(ang)*64)],fill=(255,220,90,255),width=8)
    fg=layer(); foreground_bamboo(fg,t,3)
    return bg,mid,fg,cam_move(t,1.02,1.08,60,-70,30,0)
def S07(t,f,dur):
    return _alley_bite(t,'darto',0.47,'acuh','gelisah')
def S08(t,f,dur):
    bg=grad(SW,SH,(238,226,204),(214,198,172))
    fill_rect(bg,(0,0,SW,SH),wood_tile((196,168,130),plank=170,seed=83))
    d=ImageDraw.Draw(bg,'RGBA'); d.rectangle([0,0,SW,SH],fill=(240,228,206,120))
    mid=layer()
    wound=lerp(1.0,0.16,ease(t))
    calf_insert(mid,(560,1080),470,t,wound=wound,shoe_col=(58,140,74))
    # sarung hem top
    fill_poly(mid,[(180,180),(940,140),(900,470),(240,520)],plaid_tile(),ow=7)
    fg=layer()
    # calendar pages sweep R->L at quarters
    for i in range(4):
        start=0.08+i*0.22; k=seg(t,start,start+0.13)
        if 0<k<1:
            x=lerp(SW+320,-420,ease(k))
            page=Image.new("RGBA",(620,820),(0,0,0,0))
            calendar(page,(10,10,610,810),month=["MEI","MEI","JUNI","JUNI"][i],day=["19","26","2","9"][i],tear=0.16)
            fg.alpha_composite(page.rotate(-6+12*k,expand=True),(int(x),700))
    return bg,mid,fg,cam_move(t,1.05,1.12,0,0,20,-20)
def S09(t,f,dur):
    bg=layer(); skin_layers(bg,t)
    mid=layer()
    # dive: virus stealth tiptoe through muscle band lower half
    k=ease(seg(t,0.30,1.0))
    vx=lerp(240,1030,k)
    hop=abs(math.sin(t*16))*54*seg(t,0.35,0.5)
    vy=lerp(760,1660,ease(seg(t,0,0.42)))-hop
    pause=1 if (t*7)%1<0.28 else 0
    draw_virus(mid,(vx,vy),380,angle=lerp(168,96,k)+math.sin(t*16)*7,alpha_v=150,glow_a=130,squash=1-0.10*pause)
    # muscle fibers foreground strands
    fg=layer(); d=ImageDraw.Draw(fg,'RGBA')
    for i in range(7):
        yy=1420+i*128+math.sin(t*2+i)*14
        pts=[(j*SW/18,yy+math.sin(j*1.2+i*2)*36) for j in range(19)]
        stroke(d,pts,44,44,(176,58,60,150))
        stroke(d,pts,13,13,(236,130,122,150))
    fg=fg.filter(ImageFilter.GaussianBlur(6))
    return bg,mid,fg,cam_move(t,1.30,1.02,0,20,-150,110)
def S10(t,f,dur):
    bg=layer(); blood_vessel(bg,t)
    mid=layer()
    # virus stealth along bottom wall, freezes when beam passes
    beam_x=lerp(150,1150,ease(seg(t,0.18,0.78)))
    vx=lerp(300,900,ease(seg(t,0,1.0)))
    freeze=1 if abs(beam_x-vx)<240 else 0
    vy=1560-abs(math.sin(t*13))*(0 if freeze else 40)
    # fiber hideout
    d=ImageDraw.Draw(mid,'RGBA')
    for i in range(5):
        x=560+i*66
        d.line(bez((x,SH),(x-40,1820),(x+30,1660),16),fill=(226,110,104,235),width=40)
    draw_virus(mid,(vx,vy),330,angle=92,alpha_v=105,glow_a=90,squash=1-0.12*freeze)
    # immune patrol cell top-right sweeping flashlight
    cell_x=lerp(1020,760,ease(seg(t,0,1.0))); cell_y=760+math.sin(t*3.4)*36
    src=immune_cell(mid,(cell_x,cell_y),190,t,angle=math.atan2(1560-cell_y,beam_x-cell_x))
    flashlight_beam(mid,src,math.atan2(1580-src[1],beam_x-src[0]),length=980,spread=0.24,a=96)
    # second small cell far
    immune_cell(mid,(300,620+math.sin(t*2.6+2)*28),118,t)
    fg=dust_fg(t,18,seed=29,col=(255,180,170))
    return bg,mid,fg,cam_move(t,1.0,1.16,-30,40,-40,50)
def S11(t,f,dur):
    bg=layer(); nerve_tunnel(bg,t)
    mid=layer()
    # nerve ending bulb bottom, virus slips in and shrinks into tunnel
    d=ImageDraw.Draw(mid,'RGBA')
    ellipse(d,(648,1780),300,240,fill=(246,238,200,255),outline=(214,196,140,255),width=9)
    for i in range(9):
        ang=i*2*math.pi/9
        ellipse(d,(648+math.cos(ang)*250,1780+math.sin(ang)*190),56,46,fill=(252,246,216,255),outline=(214,196,140,255),width=5)
    k=ease(seg(t,0.12,0.92))
    vx=lerp(300,648,k); vy=lerp(1500,1060,k)
    draw_virus(mid,(vx,vy),lerp(430,190,k),angle=lerp(80,4,k),alpha_v=int(lerp(255,190,k)),glow_a=140)
    fg=dust_fg(t,24,seed=31,col=(170,220,255))
    return bg,mid,fg,cam_move(t,1.0,1.34,0,0,70,-80)
def S12(t,f,dur):
    bg=layer(); prog=ease(t)
    tip=body_map(bg,t,prog=0.06+0.90*prog,blocked=False)
    mid=layer()
    draw_virus(mid,tip,270,angle=0,glow_a=150)
    # tick marks pop as progress passes
    d=ImageDraw.Draw(mid,'RGBA')
    for i in range(4):
        if prog>i/4:
            yy=1900-i*430
            text_c(d,(1090,yy),"✓",64,(120,255,190),stroke_w=5)
    fg=dust_fg(t,16,seed=37,col=(170,230,220))
    return bg,mid,fg,cam_move(t,1.02,1.14,0,-16,110,-120)
def S13(t,f,dur):
    # three passes, light changes; locked camera
    phase=['morning','noon','golden'][min(2,int(t*3))]
    bg=L2_alley(t,phase,sign=f"BULAN {min(3,int(t*3)+1)}")
    mid=layer()
    local=(t*3)%1
    cx=lerp(1120,190,ease(local))
    pose=walk_pose(t*1.4,-1,'ceria' if phase!='noon' else 'netral',carry=(phase=='morning'))
    if phase=='golden': pose['wound']=0.18
    draw_char(mid,'darto',cx,1570,262,pose)
    # chicken scatter second pass
    if phase=='noon': draw_chicken(mid,(420,1660),t*2)
    fg=layer(); foreground_bamboo(fg,t,2)
    return bg,mid,fg,cam(1.04,0,10)
def S14(t,f,dur):
    bg=L1_house(t,light=0.8)
    mid=layer()
    # sleeping on dipan right: lying pose head left on pillow
    breath=math.sin(t*2*math.pi*0.22)
    pose=dict(facing=0,expr='tidur',lie=1,head_dir=-1,hip=(900,1320),
        legF=(0.95,0.34),legB=(0.88,0.52),armF=(-0.30,0.42),armB=(0.30,0.46),
        handF='relax',handB='relax',breath=t*2*math.pi*0.22,blink=1,wound=0.3)
    draw_char(mid,'darto',900,1500,320,pose)
    # blanket over legs
    d=ImageDraw.Draw(mid,'RGBA')
    pts=[(880,1240),(1246,1280),(1246,1486),(900,1460)]
    d.polygon(pts,fill=(52,96,140,255))
    for i in range(5):
        xx=940+i*70; d.line(bez((xx,1260),(xx+22,1360),(xx-8,1460),12),fill=(38,70,104,255),width=10)
    d.line(pts+[pts[0]],fill=INK+(255,),width=6,joint="curve")
    # Zzz + thought bubble brainstem virus still
    for i in range(3):
        k=((t*0.5+i/3)%1)
        text_c(d,(470-k*90,1080-k*240),"Z",int(44+k*54),(200,225,245),stroke_w=4)
    bubble=layer(); bd=ImageDraw.Draw(bubble,'RGBA')
    ellipse(bd,(430,760),300,250,fill=(240,248,252,235),outline=(160,190,210,255),width=7)
    for cx,cy,r in [(560,990,44),(620,1080,28),(660,1140,17)]:
        ellipse(bd,(cx,cy),r,r,fill=(240,248,252,235),outline=(160,190,210,255),width=5)
    brain(bubble,(400,730),170,t,infect=0.12)
    draw_virus(bubble,(430,900),150,angle=178,glow_a=80)
    mid.alpha_composite(bubble,(0,0))
    # alarm clock wrapped in cloth foreground left, second hand sweeps silently
    fg=layer(); d=ImageDraw.Draw(fg,'RGBA')
    cx,cy=320,1680
    shadow(d,(cx,cy+230),250,36,95)
    ellipse(d,(cx,cy),186,186,fill=(196,48,52,255),outline=INK+(255,),width=9)
    ellipse(d,(cx,cy),158,158,fill=(250,248,240,255),outline=INK+(255,),width=5)
    for i in range(12):
        a=i*math.pi/6
        d.line([(cx+math.sin(a)*158,cy-math.cos(a)*158),(cx+math.sin(a)*182,cy-math.cos(a)*182)],fill=INK+(255,),width=8 if i%3==0 else 4)
    for val,ln,w in [(11.95/12*2*math.pi,104,15),(59/60*2*math.pi,150,11)]:
        d.line([(cx,cy),(cx+math.sin(val)*ln,cy-math.cos(val)*ln)],fill=INK+(255,),width=w)
    sec=(t*4)%1*2*math.pi
    d.line([(cx,cy),(cx+math.sin(sec)*168,cy-math.cos(sec)*168)],fill=(210,50,55,255),width=6)
    ellipse(d,(cx,cy),18,18,fill=(210,50,55,255),outline=INK+(255,),width=4)
    for dx in (-150,150):
        ellipse(d,(cx+dx,cy-226),62,44,fill=(220,180,90,255),outline=INK+(255,),width=6)
        d.line([(cx+dx*0.7,cy-190),(cx+dx,cy-216)],fill=INK+(255,),width=10)
    # cloth wrap over bells
    fill_poly(fg,[(cx-270,cy-300),(cx+270,cy-316),(cx+236,cy-150),(cx-236,cy-136)],batik_tile((120,90,70)),ow=6)
    return bg,mid,fg,cam_move(t,1.0,1.24,0,-24,50,-60)
def S15(t,f,dur):
    bg=grad(SW,SH,(18,36,50),(12,22,38))
    particles(bg,t*0.5,70,(150,230,215),seed=41)
    mid=layer()
    impact=0.46
    infect=ease(seg(t,impact,1.0))
    stem=brain(mid,(620,920),450,t,infect=infect)
    dive=ease(seg(t,0,impact))
    vx=lerp(1120,stem[0]+26,dive); vy=lerp(430,stem[1]-130,dive)
    freeze=1 if impact<=t<impact+0.05 else 0
    draw_virus(mid,(vx,vy),lerp(380,290,dive),angle=lerp(124,179,dive),glow_a=170)
    d=ImageDraw.Draw(mid,'RGBA')
    if t>=impact:
        k=seg(t,impact,impact+0.30)
        for rr in (0.4,0.7,1.0):
            d.ellipse([stem[0]-520*k*rr,stem[1]-130-320*k*rr,stem[0]+520*k*rr,stem[1]-130+320*k*rr],
                      outline=(255,100,105,int(230*(1-k))),width=13)
        glow(mid,(stem[0],stem[1]-130),int(340*(1-k)+80),(255,90,95),int(190*(1-k)))
    fg=dust_fg(t,20,seed=43,col=(255,190,180))
    shake=math.sin(t*90)*7*seg(t,impact,impact+0.08)*(1-seg(t,impact+0.08,impact+0.2))
    return bg,mid,fg,cam_move(t,1.02,1.30,44,-20,40,-70)
def S16(t,f,dur):
    bg=L1_house(t,light=0.9,clock=(7,20))
    mid=layer()
    # seated wrapped sarung, tea, thermometer, then pacing last third
    if t<0.62:
        sip=math.sin(seg(t,0.08,0.5)*math.pi)
        pose=sit_pose(facing=1,expr='lelah',armF=(lerp(0.44,0.30,sip),lerp(0.62,0.06,sip)),
            armB=(-0.36,0.70),handF='grip',handB='relax',lean=10,breath=t*8,blink=blink(t),
            propF=('glass',0.55),fever=True,sweat=True,wound=0.5)
        chair(mid,(520,1400),1.08)
        draw_char(mid,'darto',520,1840,345,pose)
        # thermometer insert bubble
        if t>0.34:
            d=ImageDraw.Draw(mid,'RGBA')
            rrect(d,[700,620,1120,860],28,fill=(250,250,246,245),outline=INK+(255,),width=7)
            text_c(d,(910,716),"37,8 °C",92,(206,60,60))
            text_c(d,(910,800),"DEMAM RINGAN",34,(90,100,110))
            d.polygon([(770,860),(720,960),(850,860)],fill=(250,250,246,245),outline=INK+(255,))
    else:
        k=seg(t,0.62,1.0); cx=520+math.sin(k*math.pi*2.2)*260
        facing=-1 if math.cos(k*math.pi*2.2)>0 else 1
        pose=walk_pose(t*1.2,facing,'gelisah',wound=0.7)
        pose['armF']=(0.30*facing,0.98); pose['handF']='open'  # rubbing calf while pacing
        pose['fever']=True
        draw_char(mid,'darto',cx,1840,345,pose)
    # tea table + teko
    table_round(mid,(950,1600),270,60,250); teko(mid,(950,1470),0.95)
    fg=layer(); foreground_curtain(fg,t,'left')
    return bg,mid,fg,cam_move(t,1.04,1.12,-30,26,20,-16)
def S17(t,f,dur):
    bg=grad(SW,SH,(240,230,212),(220,204,180))
    fill_rect(bg,(0,0,SW,SH),woven_tile((210,190,150),(180,156,112),s=40))
    d=ImageDraw.Draw(bg,'RGBA'); d.rectangle([0,0,SW,SH],fill=(244,236,220,110))
    mid=layer()
    calf_insert(mid,(560,1060),490,t,wound=1.0,glow_w=True,shoe_col=(58,140,74))
    fill_poly(mid,[(150,120),(980,90),(930,440),(210,490)],plaid_tile(),ow=7)
    # hand scratching near wound (small circle hand + arm from top right)
    d=ImageDraw.Draw(mid,'RGBA')
    hx=830+math.sin(t*22)*36; hy=1330+math.cos(t*22)*22
    stroke(d,bez((1240,760),(1080,1040),(hx,hy),20),34,26,INK+(255,))
    stroke(d,bez((1240,760),(1080,1040),(hx,hy),20),52,40,(217,201,163,255))
    hand(d,(hx,hy),62,'open',facing=-1)
    fg=dust_fg(t,14,seed=47,col=(255,220,170))
    return bg,mid,fg,cam_move(t,1.06,1.16,26,-10,10,-16)
def S18(t,f,dur):
    # time-lapse light sweep morning->dusk on wall, lying waiting
    sweep=ease(t)
    bg=L1_house(t,light=lerp(0.75,0.45,sweep),clock=(8+int(t*9),int((t*540)%60)))
    # sun patch moving across wall
    d=ImageDraw.Draw(bg,'RGBA')
    px=lerp(180,980,sweep)
    patch=layer(); pd=ImageDraw.Draw(patch,'RGBA')
    pd.polygon([(px,300),(px+340,380),(px+260,1240),(px-80,1160)],fill=(255,214,140,int(120*(1-sweep*0.55))))
    patch=patch.filter(ImageFilter.GaussianBlur(30)); bg.alpha_composite(patch,(0,0))
    mid=layer()
    pose=dict(facing=0,expr='pasrah',lie=1,head_dir=-1,hip=(860,1330),
        legF=(0.98,0.32),legB=(0.90,0.50),armF=(-0.24,0.40),armB=(0.34,0.44),
        handF='relax',handB='relax',breath=t*5,blink=1,wound=0.35)
    draw_char(mid,'darto',860,1510,325,pose)
    d=ImageDraw.Draw(mid,'RGBA')
    pts=[(840,1250),(1250,1290),(1250,1496),(860,1470)]
    d.polygon(pts,fill=(52,96,140,255))
    for i in range(5):
        xx=900+i*70; d.line(bez((xx,1270),(xx+22,1370),(xx-8,1470),12),fill=(38,70,104,255),width=10)
    d.line(pts+[pts[0]],fill=INK+(255,),width=6,joint="curve")
    # fast clock hands overlay big on wall clock area handled in bg; add motion arcs
    fg=dust_fg(t,20,seed=53,col=(255,226,180))
    return bg,mid,fg,cam_move(t,1.06,1.10,0,0,10,-8)
def S19(t,f,dur):
    bg=L1_house(t,light=0.55)
    # darken
    dark=layer(); ImageDraw.Draw(dark).rectangle([0,0,SW,SH],fill=(10,12,26,110)); bg.alpha_composite(dark,(0,0))
    mid=layer()
    pose=dict(facing=0,expr='pasrah',lie=1,head_dir=-1,hip=(820,1380),
        legF=(0.98,0.32),legB=(0.90,0.50),armF=(-0.24,0.40),armB=(0.34,0.44),
        handF='relax',handB='relax',breath=t*5,blink=1)
    draw_char(mid,'darto',820,1560,320,pose)
    d=ImageDraw.Draw(mid,'RGBA')
    pts=[(800,1300),(1240,1340),(1240,1546),(820,1520)]
    d.polygon(pts,fill=(44,80,118,255)); d.line(pts+[pts[0]],fill=INK+(255,),width=6,joint="curve")
    # giant virus shadow rising on wall covering him
    shadow_lay=layer()
    rise=ease(t)
    draw_virus(shadow_lay,(lerp(300,620,rise),lerp(1500,760,rise)),lerp(700,1250,rise),angle=18,alpha_v=200,glow_a=0)
    # convert to dark silhouette
    arr=np.asarray(shadow_lay).copy()
    mask=arr[:,:,3]>10
    arr[mask]=[10,8,20,225]
    shadow_lay=Image.fromarray(arr,'RGBA').filter(ImageFilter.GaussianBlur(9))
    mid.alpha_composite(shadow_lay,(0,0))
    # marionette strings from top to body
    d=ImageDraw.Draw(mid,'RGBA')
    for tx,ty in [(520,1260),(700,1330),(900,1400),(1080,1460)]:
        sway=math.sin(t*2.2+tx)*18
        d.line(bez((tx+sway,-20),(tx+sway*0.4,ty*0.55),(tx,ty),20),fill=(230,230,240,170),width=4)
        ellipse(d,(tx,ty),11,11,fill=(255,220,150,255))
    fg=dust_fg(t,16,seed=59,col=(190,200,230))
    return bg,mid,fg,cam_move(t,1.04,1.14,-36,30,30,-26)
