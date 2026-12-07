#!/usr/bin/env python3
"""Rabies V8 renderer. Usage:
  render.py stills [outdir]          contact stills mid-frame each shot
  render.py still S07 0.5 out.png
  render.py frames START END outdir  PNG frames (global, plan timing unless timeline.json)
  render.py chunk SHOT out.mp4       render one shot to mp4 (ffmpeg pipe)
  render.py timeline                 print/write timeline.json (retime from audio if present)
"""
import os, sys, json, math, subprocess
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter
from core import *
import shots_a, shots_b

ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# (id, plan_frames, captions[(frac_start,frac_end,text)], anchor phrase start)
SHOTS=[
 ("S01",66,[(0.15,0.95,"VIRUS")],"ada satu virus"),
 ("S02",84,[(0.2,0.95,"ORGAN AMAN")],"yang tidak membunuh"),
 ("S03",69,[(0.25,0.98,"BAJAK OTAK")],"melainkan membajak"),
 ("S04",78,[(0.35,0.98,"TAKUT AIR")],"sampai tubuhmu"),
 ("S05",171,[(0.45,0.98,"NYARIS NOL")],"dan bagian paling"),
 ("S06",141,[(0.16,0.52,"RABIES"),(0.56,0.98,"PALING NGERI")],"inilah alasan"),
 ("S07",126,[(0.28,0.9,"GIGITAN")],"semuanya sering"),
 ("S08",96,[(0.55,0.98,"SEMBUH?")],"luka sepele"),
 ("S09",162,[(0.06,0.5,"DI BAWAH KULIT"),(0.56,0.98,"SILUMAN")],"namun di bawah"),
 ("S10",150,[(0.2,0.95,"LOLOS RADAR")],"dia menghindari"),
 ("S11",60,[(0.25,0.98,"SARAF")],"lalu menyelinap"),
 ("S12",87,[(0.15,0.98,"2 CM/HARI")],"dan merambat"),
 ("S13",81,[(0.15,0.95,"TENANG")],"selama satu"),
 ("S14",135,[(0.2,0.95,"TANPA SUARA")],"hanya bom"),
 ("S15",126,[(0.44,0.98,"BATANG OTAK")],"jebakannya dimulai"),
 ("S16",132,[(0.08,0.9,"FLU?")],"awalnya cuma"),
 ("S17",72,[(0.15,0.98,"KESEMUTAN")],"dan kesemutan"),
 ("S18",78,[(0.2,0.95,"NUNGGU?")],"banyak orang"),
 ("S19",102,[(0.2,0.98,"DIKUASAI")],"padahal gejala"),
 ("S20",60,[(0.2,0.98,"2–10 HARI")],"dalam dua"),
 ("S21",66,[],"tenggorokan kejang"),
 ("S22",60,[(0.14,0.95,"KEJANG")],"tiap kali"),
 ("S23",48,[(0.2,0.98,"ANGIN")],"atau terkena"),
 ("S24",42,[],"hingga napas"),
 ("S25",78,[(0.24,0.98,"59.000")],"setiap tahun"),
 ("S26",108,[(0.15,0.95,"9 MENIT")],"satu orang"),
 ("S27",62,[(0.02,0.55,"PADAHAL")],"padahal rabies"),
 ("S28",88,[(0.2,0.95,"BERTINDAK")],"jika kita"),
 ("S29",60,[(0.15,0.95,"SEGERA")],"segera setelah"),
 ("S30",60,[(0.15,0.98,"SABUN + AIR")],"cuci luka"),
 ("S31",72,[(0.12,0.95,"15 MENIT")],"selama 15"),
 ("S32",69,[(0.25,0.98,"HANCUR")],"untuk menghancurkan"),
 ("S33",60,[(0.2,0.98,"VAKSIN")],"lalu dapatkan"),
 ("S34",66,[(0.3,0.98,"SUNTIK")],"guna mencegat"),
 ("S35",81,[(0.3,0.98,"TERTAHAN")],"sebelum mencapai"),
 ("S36",66,[(0.3,0.98,"SELAMAT")],"karena melawan"),
 ("S37",108,[(0.3,0.7,"LEBIH CEPAT")],"adalah bergerak"),
]
FUNCS={f"S{i:02d}":getattr(shots_a if i<=19 else shots_b,f"S{i:02d}") for i in range(1,38)}

def load_timeline():
    path=os.path.join(ROOT,"timeline.json")
    if os.path.exists(path):
        with open(path) as fh: return json.load(fh)
    return None
def shot_frames():
    tl=load_timeline()
    if tl: return [(s["id"],int(s["frames"])) for s in tl["shots"]]
    return [(sid,n) for sid,n,_,_ in SHOTS]
def total_frames(): return sum(n for _,n in shot_frames())

def composite(bg,mid,fg,camv,seed=7):
    zoom,dx,dy=camv
    out=Image.new("RGBA",(SW,SH),(0,0,0,255))
    for lay,par in [(bg,0.35),(mid,1.0),(fg,1.75)]:
        if lay is None: continue
        ox=int(-dx*par); oy=int(-dy*par)
        out.alpha_composite(lay,(ox,oy))
    # crop window with zoom around center
    cw,ch=int(W/zoom),int(H/zoom)
    cx,cy=SW//2+int(dx*0.4),SH//2+int(dy*0.4)
    box=(cx-cw//2,cy-ch//2,cx+cw//2,cy+ch//2)
    frame=out.crop(box).resize((W,H),Image.LANCZOS)
    vignette_small(frame)
    return frame
_vig=None
def vignette_small(img):
    global _vig
    if _vig is None:
        import numpy as np
        y,x=np.mgrid[0:H,0:W]
        r=np.sqrt(((x-W/2)/(W*0.74))**2+((y-H/2)/(H*0.64))**2)
        al=np.clip(r-0.58,0,1)**1.5*255*0.42
        arr=np.zeros((H,W,4),dtype=np.uint8); arr[:,:,3]=al.astype(np.uint8)
        _vig=Image.fromarray(arr,"RGBA")
    img.alpha_composite(_vig,(0,0))
def draw_caption(img,text,pop=1.0):
    if not text: return
    d=ImageDraw.Draw(img,'RGBA')
    size=80 if len(text)<=10 else 68 if len(text)<=14 else 58
    size=int(size*(0.82+0.18*ease(pop)))
    # pill background
    tw=d.textlength(text,font=font(size))
    cx,cy=W//2,1452
    pad_x,pad_y=38,20
    box=[cx-tw/2-pad_x,cy-size/2-pad_y,cx+tw/2+pad_x,cy+size/2+pad_y]
    shadow(d,(cx,cy+size/2+pad_y+8),tw/2+pad_x,20,90)
    rrect(d,box,34,fill=(12,14,22,196),outline=(255,255,255,235),width=5)
    text_c(d,(cx,cy+2),text,size,(255,255,255),stroke_w=3,stroke_col=(8,8,12))
def render_shot_frame(sid,t,local_frame=0,dur=60):
    bg,mid,fg,camv=FUNCS[sid](clamp(t),local_frame,dur)
    frame=composite(bg,mid,fg,camv)
    caps=[c for s,_,c,_ in SHOTS if s==sid][0]
    for a,b,text in caps:
        if a<=t<=b:
            pop=clamp((t-a)*dur/4)
            draw_caption(frame,text,pop)
    # fade in first shot / out last
    if sid=="S01" and t<0.10:
        a=int(255*(1-t/0.10)); ov=Image.new("RGBA",(W,H),(0,0,0,a)); frame.alpha_composite(ov,(0,0))
    if sid=="S37" and t>0.94:
        a=int(255*seg(t,0.94,1.0)); ov=Image.new("RGBA",(W,H),(0,0,0,a)); frame.alpha_composite(ov,(0,0))
    return frame.convert("RGB")
def cmd_stills(outdir):
    os.makedirs(outdir,exist_ok=True)
    for sid,n,_,_ in SHOTS:
        for frac,label in [(0.5,"mid")]:
            img=render_shot_frame(sid,frac,int(n*frac),n)
            img.resize((540,960),Image.LANCZOS).save(os.path.join(outdir,f"{sid}-{label}.jpg"),quality=88)
            print(sid,"ok",flush=True)
    # contact sheet 5 cols
    cols,rows=5,8; tw,th=324,576
    sheet=Image.new("RGB",(cols*tw,rows*(th+34)),(18,18,24)); d=ImageDraw.Draw(sheet)
    for i,(sid,n,_,_) in enumerate(SHOTS):
        img=Image.open(os.path.join(outdir,f"{sid}-mid.jpg")).resize((tw,th),Image.LANCZOS)
        x,y=(i%cols)*tw,(i//cols)*(th+34)
        sheet.paste(img,(x,y)); text_c(d,(x+tw/2,y+th+17),sid,26,(255,255,255))
    sheet.save(os.path.join(outdir,"contact-sheet.jpg"),quality=90)
    print("contact sheet done")
def cmd_chunk(sid,out):
    frames=dict(shot_frames())[sid]
    import shutil
    ff=shutil.which("ffmpeg")
    if not ff:
        import imageio_ffmpeg; ff=imageio_ffmpeg.get_ffmpeg_exe()
    cmd=[ff,"-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-",
         "-an","-c:v","libx264","-preset","medium","-crf","17","-pix_fmt","yuv420p",
         "-g","30","-x264-params","keyint=30:min-keyint=30:scenecut=0",out]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
    for f in range(frames):
        t=f/max(1,frames-1) if frames>1 else 0
        # use t in [0,1) mapped so last frame near end state
        t=f/frames
        img=render_shot_frame(sid,t,f,frames)
        proc.stdin.write(img.tobytes())
        if f%30==0: print(sid,f,"/",frames,flush=True)
    proc.stdin.close(); proc.wait()
    if proc.returncode!=0: raise SystemExit(f"ffmpeg failed {proc.returncode}")
    print(sid,"done",frames)
def cmd_timeline():
    """Retime from audio/vo-words.json if present; else scale to mix.wav; else plan."""
    audio_dir=os.path.join(ROOT,"audio")
    words_path=os.path.join(audio_dir,"vo-words.json")
    mix_path=os.path.join(audio_dir,"mix.wav")
    shots=[{"id":sid,"frames":n,"anchor":anchor} for sid,n,_,anchor in SHOTS]
    source="plan"
    if os.path.exists(words_path):
        with open(words_path) as fh: data=json.load(fh)
        words=data.get("words",data) if isinstance(data,dict) else data
        norm=[]
        for w in words:
            if isinstance(w,dict):
                txt=str(w.get("word",w.get("text",""))).strip().lower().strip(".,:!?")
                start=w.get("start",w.get("start_time",w.get("begin")))
                end=w.get("end",w.get("end_time"))
                if txt and start is not None: norm.append((txt,float(start),float(end) if end is not None else float(start)+0.3))
        if norm:
            starts=[]; cursor=0
            for sid,n,_,anchor in SHOTS:
                first=anchor.split()[0]
                found=None
                for i in range(cursor,len(norm)):
                    if norm[i][0]==first:
                        # verify next anchor word nearby if present
                        if len(anchor.split())>1 and i+1<len(norm) and norm[i+1][0]!=anchor.split()[1]:
                            continue
                        found=i; break
                if found is None:
                    starts.append(None)
                else:
                    starts.append(norm[found][1]); cursor=found+1
            # S22 anchor is inside S21 sentence; S27 'padahal' appears also S19 - sequential cursor handles
            total_dur=norm[-1][2]+1.2
            if os.path.exists(mix_path):
                total_dur=max(total_dur,probe_duration(mix_path))
            # fill missing by interpolation of plan proportions
            plan_total=sum(n for _,n,_,_ in SHOTS); acc=0; plan_starts=[]
            for _,n,_,_ in SHOTS: plan_starts.append(acc/plan_total*total_dur); acc+=n
            starts=[s if s is not None else plan_starts[i] for i,s in enumerate(starts)]
            starts[0]=0.0
            for i in range(1,len(starts)): starts[i]=max(starts[i],starts[i-1]+1.2)  # min 36f
            bounds=starts+[total_dur]
            for i,s in enumerate(shots):
                s["frames"]=max(36,int(round((bounds[i+1]-bounds[i])*30)))
            source=f"vo-words ({len(norm)} words, total {total_dur:.2f}s)"
    elif os.path.exists(mix_path):
        dur=probe_duration(mix_path); plan_total=sum(n for _,n,_,_ in SHOTS)
        for s in shots: s["frames"]=max(36,int(round(s["frames"]/plan_total*dur*30)))
        source=f"mix.wav scaled ({dur:.2f}s)"
    tl={"source":source,"fps":30,"total_frames":sum(s["frames"] for s in shots),"shots":shots}
    with open(os.path.join(ROOT,"timeline.json"),"w") as fh: json.dump(tl,fh,indent=1)
    print(json.dumps(tl,indent=1))
def probe_duration(path):
    out=subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",path])
    return float(out.decode().strip())
if __name__=="__main__":
    cmd=sys.argv[1] if len(sys.argv)>1 else "stills"
    if cmd=="stills": cmd_stills(sys.argv[2] if len(sys.argv)>2 else os.path.join(ROOT,"stills"))
    elif cmd=="still":
        sid,frac,out=sys.argv[2],float(sys.argv[3]),sys.argv[4]
        n=dict((s,n) for s,n,_,_ in SHOTS)[sid]
        render_shot_frame(sid,frac,int(n*frac),n).save(out); print(out)
    elif cmd=="chunk": cmd_chunk(sys.argv[2],sys.argv[3])
    elif cmd=="timeline": cmd_timeline()
    else: raise SystemExit(__doc__)
