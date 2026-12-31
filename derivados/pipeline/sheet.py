import sys,glob
from PIL import Image,ImageDraw
files=sys.argv[2:];cols=7;w=220
rows=(len(files)+cols-1)//cols
S=Image.new('RGB',(cols*w,rows*(w+18)),(30,30,30));d=ImageDraw.Draw(S)
for i,f in enumerate(files):
    im=Image.open(f).convert('RGB').resize((w,w));x=(i%cols)*w;y=(i//cols)*(w+18)
    S.paste(im,(x,y+18));d.text((x+4,y+3),f.split('/')[-1].replace('_front.png','').replace('_side.png',' side'),fill=(255,255,255))
S.save(sys.argv[1])
