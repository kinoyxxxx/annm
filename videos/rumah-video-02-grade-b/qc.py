"""Phone-size evidence and lossless crops in original master coordinates."""
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFont

ROOMS=[
    (1,'Pembangunan'),(751,'Carport'),(856,'Teras'),(976,'Ruang keluarga'),
    (1156,'Ruang makan'),(1291,'Dapur'),(1471,'Taman dan selasar'),
    (1621,'Kamar utama'),(1816,'Kamar kedua'),(1996,'Kamar mandi'),
    (2191,'Ceruk cuci'),(2341,'Eksterior senja')]
def title(frame):
    return next(name for start,name in reversed(ROOMS) if start<=frame)
def contact_sheet(root,frames,destination,cols):
    w,h=225,400;pitch=452
    out=Image.new('RGB',(cols*(w+12)+12,((len(frames)+cols-1)//cols)*pitch+8),(35,35,31))
    draw=ImageDraw.Draw(out)
    try:font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',15)
    except OSError:font=ImageFont.load_default()
    for i,f in enumerate(frames):
        x=12+i%cols*(w+12);y=10+i//cols*pitch
        with Image.open(root/f'f{f:04d}.jpg') as im:out.paste(im.resize((w,h),Image.Resampling.LANCZOS),(x,y))
        draw.text((x,y+h+4),title(f),font=font,fill='#f1eddd')
        draw.text((x,y+h+23),f'F{f:04d}   {(f-1)/30:.2f} s',font=font,fill='#c0b59d')
    out.save(destination,quality=95,subsampling=0)
def sheets(root,keys,contact=None):
    contact_sheet(root,keys,contact or root/'contact.jpg',5)
    interior=[k for k in keys if 751<=k<=2340]
    if interior:contact_sheet(root,interior,root/'interior.jpg',4)
    for start in range(0,len(keys),4):
        numbers=keys[start:start+4];out=Image.new('RGB',(960,344*len(numbers)),(26,27,25));d=ImageDraw.Draw(out)
        for i,k in enumerate(numbers):
            coords=[(95,460),(395,890),(665,1195)]
            if k<=750 or k>=2341:coords=[(100,645),(435,915),(620,1350)]
            if k in (1,126,224,336,438,2700):coords[0]=(330,390)
            with Image.open(root/f'f{k:04d}.jpg') as im:
                assert im.size==(1080,1920)
                for j,(x,y) in enumerate(coords):
                    out.paste(im.crop((x,y,x+320,y+316)),(j*320,i*344+28))
                    d.text((j*320+5,i*344+6),f'F{k:04d}  1:1  x{x} y{y}',fill='#f1eddd')
        out.save(root/f'crop-{numbers[0]:04d}.png')
if __name__=='__main__':
    root=Path(sys.argv[1]);sheets(root,sorted(int(p.stem[1:]) for p in root.glob('f*.jpg')))
