"""quick shaded look at npz clips with the real mesh (software points, no Blender): front and side. tr_show.py out.png K clip[:f0-f1] ..."""
import sys,os,numpy as np
from PIL import Image,ImageDraw
r=np.load(os.environ.get('RIG','/home/claude/work/FC/rig.npz'));V=r['v'].astype(np.float32);W=r['W'].astype(np.float32);W/=np.maximum(W.sum(1,keepdims=True),1e-9);T=r['tri'];RR=r['R'].astype(np.float32);RH=r['head'].astype(np.float32);N=[str(x) for x in r['names']]
nb=W.argmax(1);COL=np.full((len(V),3),150.);
for i,n in enumerate(N):
    c=(205,170,150) if n=='Head' else (200,80,70) if n.startswith('Right') and any(k in n for k in('LowerArm','Hand','Thumb','Index','Middle','Ring','Little')) else (90,140,200) if n.startswith('Left') and any(k in n for k in('LowerArm','Hand','Thumb','Index','Middle','Ring','Little')) else (110,120,110) if 'Leg' in n or 'Foot' in n or 'Toe' in n or 'Knee' in n else (140,140,130)
    COL[nb==i]=c
def skin(G,H):
    A=np.einsum('bij,bkj->bik',G.astype(np.float32),RR);t=H.astype(np.float32)-np.einsum('bij,bj->bi',A,RH);return np.einsum('vij,vj->vi',np.einsum('vb,bij->vij',W,A),V)+W@t
def draw(P,yaw,w,h,s,cx,cy,z0=0.,col=COL):
    a=np.radians(yaw);d=np.array([np.sin(a),-np.cos(a),0]);x=np.array([np.cos(a),np.sin(a),0]);q=P-np.array([cx,cy,0]);X=(q@x)*s+w/2;Y=h-6-(q[:,2]-z0)*s;Z=q@d
    t=T;n=np.cross(P[t[:,1]]-P[t[:,0]],P[t[:,2]]-P[t[:,0]]);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9);L=np.clip(n@((d+np.array([0,0,.6])+x*-.4)/1.25),0,1)*.75+.25;f=(n@d)>0;t=t[f];L=L[f];zc=Z[t].mean(1);o=np.argsort(zc);im=Image.new('RGB',(w,h),(58,66,74));D=ImageDraw.Draw(im);D.line([(0,h-6),(w,h-6)],fill=(90,100,110));C=(col[t].mean(1)*L[:,None]).astype(int);XY=np.stack([X[t],Y[t]],-1)
    for i in o: D.polygon([tuple(p) for p in XY[i]],fill=tuple(C[i]))
    return im
if __name__=='__main__':
    out=sys.argv[1];K=int(sys.argv[2]);R=[];w,h=int(os.environ.get('W',150)),int(os.environ.get('H',210));views=[float(x) for x in os.environ.get('VIEWS','0,-90').split(',')];s=(h-14)/float(os.environ.get('TOP','1.82'));Z0=float(os.environ.get('Z0','0'))
    for j in sys.argv[3:]:
        f,*q=j.split(':');d=np.load(f);n=len(d['G']);a,b=map(int,q[0].split('-')) if q else(0,n-1);fr=np.linspace(a,b,K).round().astype(int)
        for v in views:
            for f_ in fr:
                P=skin(d['G'][f_],d['H'][f_]);c=d['H'][f_][N.index('Hips')];i=draw(P,v,w,h,s,c[0],c[1],Z0);ImageDraw.Draw(i).text((3,2),f"{f_}" if f_!=fr[0] else os.path.basename(f)[:-4]+f' {f_}',fill='yellow');R.append(i)
    im=Image.new('RGB',(w*K,h*(len(R)//K)))
    for i,x in enumerate(R): im.paste(x,(i%K*w,i//K*h))
    im.save(out)
