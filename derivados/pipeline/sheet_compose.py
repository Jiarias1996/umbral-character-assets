import sys,glob,os
from PIL import Image,ImageDraw
d,out,cols=sys.argv[1],sys.argv[2],int(sys.argv[3]);fs=sorted(glob.glob(d+'/*.png'),key=os.path.getmtime)
ims=[Image.open(f).convert('RGB') for f in fs];w,h=ims[0].size;rows=(len(ims)+cols-1)//cols
S=Image.new('RGB',(w*cols,(h+14)*rows),'white');D=ImageDraw.Draw(S)
for i,(f,im) in enumerate(zip(fs,ims)):
    x=(i%cols)*w;y=(i//cols)*(h+14);S.paste(im,(x,y+14));D.text((x+3,y+1),os.path.basename(f)[:-4],fill='black')
S.save(out,quality=85)
