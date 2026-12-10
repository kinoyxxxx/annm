from pathlib import Path
from PIL import Image,ImageDraw
from finish import trimsheet
import sys
def sheets(root,keys,contact=None):
    trimsheet(root,keys,contact or root/'contact.jpg',240,5)
    # Coordinates refer to the rendered 1080 x 1920 frame, with no resampling.
    for start in range(0,len(keys),4):
        numbers=keys[start:start+4];out=Image.new('RGB',(960,340*len(numbers)),(25,26,27));d=ImageDraw.Draw(out)
        for i,k in enumerate(numbers):
            with Image.open(root/f'f{k:04d}.jpg') as im:
                for j,(x,y) in enumerate([(60,415),(410,900),(715,1320)]):
                    out.paste(im.crop((x,y,x+320,y+316)),(j*320,i*340+24))
                    d.text((j*320+5,i*340+5),f'F{k}  1:1  ({x}, {y})')
        out.save(root/f'crop-{numbers[0]:04d}.png')
if __name__=='__main__':
    root=Path(sys.argv[1]);sheets(root,sorted(int(p.stem[1:]) for p in root.glob('f*.jpg')))
