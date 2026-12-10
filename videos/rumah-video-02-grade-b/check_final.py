"""Retain lossless 1:1 crops from delivered MP4 pixels and the phone-sized proof."""
import json,subprocess
from pathlib import Path
from qc import sheets
from finish import keys
root=Path(__file__).resolve().parents[1]
target=root/'qc'/'decoded';target.mkdir(parents=True,exist_ok=True)
for i,k in enumerate(keys):
    # Input-side seek is accurate with transcoding. Use PNG to preserve decoded pixels.
    subprocess.run(['ffmpeg','-loglevel','error','-y','-ss',f'{(k-1)/30:.8f}','-i',str(root/'video-02-grade-b.mp4'),'-frames:v','1','-threads','1',str(target/f'f{k:04d}.png')],check=True)
from PIL import Image,ImageDraw
for start in range(0,len(keys),4):
    ks=keys[start:start+4];can=Image.new('RGB',(960,336*len(ks)),(20,21,21));draw=ImageDraw.Draw(can)
    for i,k in enumerate(ks):
        with Image.open(target/f'f{k:04d}.png') as img:
            for j,(x,y) in enumerate([(60,415),(410,900),(715,1320)]):
                can.paste(img.crop((x,y,x+320,y+312)),(j*320,i*336+24));draw.text((j*320+5,i*336+4),f'F{k}  1:1  ({x}, {y})')
    can.save(target/f'crop-{ks[0]:04d}.png')
