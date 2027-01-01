import sys,glob
from PIL import Image,ImageDraw,ImageFont
out,cols=sys.argv[1],int(sys.argv[2]);rows=[x.split('=') for x in sys.argv[3:]];f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',20);I=[(t,sorted(glob.glob(d+'/*.png'))) for t,d in rows];w=Image.open(I[0][1][0]).width;n=len(I[0][1]);B=(n+cols-1)//cols
im=Image.new('RGB',(cols*w,B*len(I)*w),(14,18,22));D=ImageDraw.Draw(im)
for r,(t,fs) in enumerate(I):
    for i,p in enumerate(fs): x,y=i%cols*w,(i//cols*len(I)+r)*w;im.paste(Image.open(p).convert('RGB'),(x,y));D.text((x+8,y+8),f'{t} {i}',fill='white',font=f)
im.save(out,quality=92)
