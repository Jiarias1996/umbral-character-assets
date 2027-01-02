"""p2_strip.py out.jpg w N dir[:a:b] ...   rows of frames"""
import sys,glob
from PIL import Image,ImageDraw
out,w,N=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);R=[]
for a in sys.argv[4:]:
    d,*ab=a.split(':');fs=sorted(glob.glob(d+'/*.png'))
    if ab: fs=[f for f in fs if int(ab[0])<=int(f[-9:-4])<=int(ab[1])]
    k=min(N,len(fs));fs=[fs[round(i*(len(fs)-1)/max(k-1,1))] for i in range(k)];r=[]
    for i,f in enumerate(fs):
        x=Image.open(f).convert('RGB');x=x.resize((w,round(x.height*w/x.width)));ImageDraw.Draw(x).text((3,3),(d.split('/')[-1]+' ' if i==0 else '')+f[-9:-4],fill=(255,255,0));r.append(x)
    R.append(r)
H=sum(r[0].height for r in R);S=Image.new('RGB',(w*N,H));y=0
for r in R:
    for i,x in enumerate(r): S.paste(x,(i*w,y))
    y+=r[0].height
S.save(out,quality=86);print(S.size)
