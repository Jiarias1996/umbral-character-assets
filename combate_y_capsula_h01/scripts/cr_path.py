"""plan view of the pelvis path of takes: cr_path.py out.png take ..."""
import sys;sys.path.insert(0,'/home/claude/scripts')
from src import *;from cr_over import path
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter1d as gf
T=sys.argv[2:];C=5;W=360;R=-(-len(T)//C);im=Image.new('RGB',(W*C,W*R),(20,24,28));D=ImageDraw.Draw(im)
for k,t in enumerate(T):
    S=Src(path(t),heading=np.array([0,-1,0.]));p=gf(S.J['hips'][:,:2],30,axis=0);ox,oy=W*(k%C),W*(k//C);lo,hi=p.min(0),p.max(0);s=(W-60)/max((hi-lo).max(),2.);q=(p-lo)*s+30
    l=S.J['Lth']-S.J['Rth'];a=np.unwrap(np.arctan2(l[:,1],l[:,0]));
    D.line([(ox+x,oy+W-y) for x,y in q[::6]],fill=(120,190,120),width=2)
    for f in range(0,S.n,60):
        x,y=q[f];D.text((ox+x,oy+W-y),str(f) if f%120==0 else '.',fill=(255,220,120))
    v=np.linalg.norm(np.gradient(p,axis=0),axis=1)*120;D.text((ox+4,oy+4),f'{t} n{S.n} escala {1/s*100:.1f}m/100px  v {np.median(v):.2f}',fill=(255,255,255));D.rectangle([ox,oy,ox+W-1,oy+W-1],outline=(70,70,70))
    w=np.degrees(gf(np.gradient(a),25))*120;kk=np.where((np.abs(w)>45))[0]
    seg=np.split(kk,np.where(np.diff(kk)>20)[0]+1) if len(kk) else [];print(t,S.n,[(int(s[0]),int(s[-1]),int(np.degrees(a[s[-1]]-a[s[0]])),round(float(v[s].mean()),2)) for s in seg if len(s)>20])
im.save(sys.argv[1])
