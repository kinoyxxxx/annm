"""Assemble verified runner stills and produce the two local review copies."""
import json, subprocess, statistics, sys, hashlib
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
ROOT=Path(__file__).resolve().parents[1]
FRAMES=ROOT/'frames'
OUT=ROOT/'qc'
keys=[1,126,224,336,438,580,732,805,917,1051,1220,1310,1444,1540,1710,1900,2024,2164,2250,2355,2500,2700]
def run(args):subprocess.run(list(map(str,args)),check=True)
def trimsheet(source,keys,out,w=220,cols=4):
    h=round(w*16/9);gap=12;label=30
    sheet=Image.new('RGB',(cols*w+(cols+1)*gap,((len(keys)+cols-1)//cols)*(h+label+gap)+gap),(27,29,31))
    draw=ImageDraw.Draw(sheet)
    try:font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',15)
    except OSError:font=ImageFont.load_default()
    for n,k in enumerate(keys):
        if isinstance(source,dict):frame=source[k]
        else:frame=source/f'f{k:04d}.jpg'
        with Image.open(frame) as im:im=im.convert('RGB').resize((w,h),Image.Resampling.LANCZOS)
        x=gap+n%cols*(w+gap);y=gap+n//cols*(h+label+gap);sheet.paste(im,(x,y))
        draw.text((x,y+h+5),f'F{k:03d}    {(k-1)/30:.2f} s',font=font,fill=(230,231,225))
    sheet.save(out,quality=95,subsampling=0)
def finalize():
    expected=[f'f{k:04d}.jpg' for k in range(1,2701)]
    assert sorted(p.name for p in FRAMES.glob('f*.jpg'))==expected
    times={};samples=set();blenders=set();engines=set()
    for p in FRAMES.glob('times-*.json'):
        data=json.loads(p.read_text());assert data['percent']==100
        samples.add(data['samples']);blenders.add(data['blender']);engines.add(data['engine'])
        assert not times.keys()&data['seconds'].keys()
        times.update(data['seconds'])
        for name,sha in data['frame_sha256'].items():
            assert hashlib.sha256((FRAMES/name).read_bytes()).hexdigest()==sha
    assert samples=={22} and blenders=={'4.2.9 LTS'}
    assert set(map(int,times))==set(range(1,2701));assert engines=={'CYCLES'} and len(samples)==1
    master=ROOT/'video-02-grade-b.mp4';web=ROOT/'video-02-grade-b-web.mp4'
    wav=ROOT/'produksi'/'akustik.wav'
    vf="scale=out_color_matrix=bt709:out_range=tv,format=yuv420p"
    run(['ffmpeg','-nostdin','-loglevel','error','-y','-filter_threads','2','-framerate','30','-start_number','1','-i',FRAMES/'f%04d.jpg','-i',wav,'-vf',vf,'-c:v','libx264','-threads','4','-preset','fast','-crf','14','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','160k','-t','90.000','-movflags','+faststart',master])
    run(['ffmpeg','-nostdin','-loglevel','error','-y','-i',master,'-vf','scale=540:960:flags=lanczos','-threads','4','-c:v','libx264','-preset','fast','-crf','17','-c:a','copy','-movflags','+faststart',web])
    with (ROOT/'PROGRESS.md').open('a') as report:
        report.write('\n## Encode selesai\n\nMaster H.264 1080 × 1920 dan web 540 × 960 selesai ditulis dengan audio AAC stereo. Pemeriksaan decode dan frame mengikuti.\n')
    result={}
    for file,wh in [(master,(1080,1920)),(web,(540,960))]:
        cmd=['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(file)]
        d=json.loads(subprocess.check_output(cmd));v,a=d['streams']
        assert (v['width'],v['height'])==wh and v['avg_frame_rate']=='30/1' and v['nb_read_frames']=='2700' and float(v['duration'])==90 and a['codec_name']=='aac' and abs(float(a['duration'])-90)<.002 and float(d['format']['duration'])==90
        run(['ffmpeg','-nostdin','-hide_banner','-v','error','-xerror','-i',file,'-map','0','-f','null','-'])
        result[file.name]={'width':v['width'],'height':v['height'],'frames':int(v['nb_read_frames']),'fps':v['avg_frame_rate'],'seconds':v['duration'],'audio_seconds':a['duration'],'size':file.stat().st_size,'sha256':hashlib.sha256(file.read_bytes()).hexdigest()}
    images=OUT/'master';images.mkdir(parents=True,exist_ok=True)
    select='select='+ '+'.join(f'eq(n\\,{k-1})' for k in keys)
    run(['ffmpeg','-nostdin','-v','error','-y','-i',master,'-vf',select,'-fps_mode','vfr','-q:v','2',images/'p%02d.jpg'])
    trimsheet({k:images/f'p{n:02d}.jpg' for n,k in enumerate(keys,1)},keys,ROOT/'contact-sheet-qc.jpg')
    vals=list(times.values())
    # Check frame continuity from decoded master pixels, including exact repetitions.
    import numpy as np
    proc=subprocess.Popen(['ffmpeg','-v','error','-i',str(master),'-an','-vf','scale=72:128','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE)
    deltas=[];previous=None
    while block:=proc.stdout.read(72*128*3):
        assert len(block)==72*128*3
        current=np.frombuffer(block,dtype=np.uint8).astype(np.int16)
        if previous is not None:deltas.append(float(np.abs(current-previous).mean()))
        previous=current
    assert proc.wait()==0 and len(deltas)==2699
    deltas=np.asarray(deltas)
    result['motion']={'adjacent_exact_duplicates':int((deltas==0).sum()),'largest_change_entering_frame':int(deltas.argmax()+2),'median_adjacent_rgb_difference':round(float(np.median(deltas)),3)}
    assert len({hashlib.sha256((FRAMES/name).read_bytes()).digest() for name in expected})==2700
    result['render']={'samples_max':list(samples)[0],'blender':sorted(blenders),'frames':len(times),'seconds_mean':statistics.mean(vals),'seconds_median':statistics.median(vals),'seconds_min':min(vals),'seconds_max':max(vals),'seconds_total':sum(vals)}
    (OUT/'verification.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if __name__=='__main__':finalize()
