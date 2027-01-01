import sys
from PIL import Image,ImageDraw,ImageFont
out,c,*f=sys.argv[1:];c=int(c);f_=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',18);I=[Image.open(p).convert('RGB') for p in f];w,h=I[0].size;im=Image.new('RGB',(c*w,-(-len(f)//c)*h));D=ImageDraw.Draw(im)
for i,(p,x) in enumerate(zip(f,I)): im.paste(x,(i%c*w,i//c*h));D.text((i%c*w+6,i//c*h+6),p.split('/')[-1][:-4],fill='white',font=f_)
im.save(out,quality=92)
