"""dibujo rapido de poses con la malla de cada uno (puntos con profundidad). tira(out, [(NN,npz,titulo,vistas)], K, ...)   es_ver.py out.png K 'NN:npz:vistas[:f0:f1]' ..."""
import sys,os;sys.path.insert(0,'/home/claude/scripts');sys.path.insert(0,'/home/claude/work/V2/estados/scr')
import numpy as np;from PIL import Image,ImageDraw
HW='/home/claude/work/H/'
COL=[(.72,.50,.38),(.35,.45,.60),(.45,.55,.38),(.62,.42,.45),(.50,.44,.62),(.40,.40,.44),(.66,.60,.42),(.36,.56,.56),(.55,.36,.30),(.45,.48,.34),(.34,.38,.55),(.60,.48,.34),(.48,.44,.42),(.44,.34,.48),(.56,.40,.52)]
class Mal:
    def __init__(s,nn,m=70000):
        r=np.load('/home/claude/work/FC/rig.npz' if nn=='01' else f'{HW}{nn}/rig.npz');N=[str(x) for x in r['names']];v,W,tri=r['v'].astype(float),r['W'].astype(float),r['tri'];s.RH,s.RR=r['head'].astype(float),r['R'].astype(float);T=v[tri];nr=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);ar=np.linalg.norm(nr,axis=1);g=np.random.default_rng(1);k=g.choice(len(tri),m,p=ar/ar.sum());u=g.random((m,2));u=np.where(u.sum(1,keepdims=True)>1,1-u,u)
        s.P=(T[k,0]+u[:,:1]*(T[k,1]-T[k,0])+u[:,1:]*(T[k,2]-T[k,0]));s.n=nr[k]/ar[k][:,None];w=W[tri[k,0]];ix=np.argsort(-w,1)[:,:4];ww=np.take_along_axis(w,ix,1);s.ix=ix;s.w=ww/ww.sum(1,keepdims=True)
        t=np.array([0 if n in('Head','Neck') or 'Hand' in n or any(q in n for q in('Thumb','Index','Middle','Ring','Little')) else 2 if any(q in n for q in('UpperLeg','LowerLeg','Knee')) or n=='Hips' else 3 if 'Foot' in n or 'Toes' in n else 1 for n in N])[ix[:,0]];c=np.array(COL[int(nn)]);s.c=np.array([(.80,.62,.52),c,c*.45+.08,(.16,.14,.13)])[t]
        hd=(ix[:,0]==N.index('Head'));z=s.P[:,2];y=s.P[:,1];hz=s.RH[N.index('Head')];s.c[hd&((z>hz[2]+.14)|(y>hz[1]+.035))]=(.20,.15,.12)
    def pose(s,G,H):
        A=G@np.swapaxes(s.RR,1,2);t=H-np.einsum('bij,bj->bi',A,s.RH);M=(A[s.ix]*s.w[...,None,None]).sum(1);return np.einsum('vij,vj->vi',M,s.P)+(t[s.ix]*s.w[...,None]).sum(1),np.einsum('vij,vj->vi',M,s.n)
_M={}
def dibujo(nn,G,H,vista,W=90,Hh=170,esc=None,cx=0.,cy=0.,z0=-.06):
    if nn not in _M: _M[nn]=Mal(nn)
    m=_M[nn];P,n=m.pose(G,H);a=np.radians({'f':0,'s':90,'q':35,'b':180,'z':-90}[vista] if isinstance(vista,str) else vista);c,q=np.cos(a),np.sin(a);X=(P[:,0]-cx)*c+(P[:,1]-cy)*q;Y=-(P[:,0]-cx)*q+(P[:,1]-cy)*c;esc=esc or Hh/2.05;k=2
    nx=n[:,0]*c+n[:,1]*q;ny=-n[:,0]*q+n[:,1]*c;L=np.clip(.38+.62*np.clip(-ny*.62+n[:,2]*.55-nx*.45,0,1),0,1)
    px=((X*esc+W/2)*k).astype(int);py=(((Hh-(P[:,2]-z0)*esc))*k).astype(int);ok=(px>=0)&(px<W*k-1)&(py>=0)&(py<Hh*k-1)&(ny<.35);o=np.argsort(-Y[ok])[::1];px,py=px[ok][o],py[ok][o];col=(m.c[ok][o]*L[ok][o][:,None]*255)
    im=np.full((Hh*k,W*k,3),232,np.uint8);gy=int((Hh+z0*esc)*k);im[gy:]=(205,205,200)
    for dx,dy in((1,1),(0,1),(1,0),(0,0)): pass
    zb=np.full((Hh*k,W*k),9e9);d=Y[ok][o]
    idx=np.concatenate([(py+dy)*W*k+px+dx for dx in(-1,0,1) for dy in(-1,0,1)]);dd=np.tile(d,9);cc=np.tile(col,(9,1));od=np.argsort(-dd,kind='stable');im.reshape(-1,3)[idx[od]]=cc[od];return Image.fromarray(im).resize((W,Hh),Image.BOX)
def tira(out,filas,K=14,W=90,Hh=170,esc=None):
    sh=Image.new('RGB',(W*K,sum(len(f[3]) for f in filas)*Hh),(255,255,255));D=ImageDraw.Draw(sh);y=0
    for nn,src,tit,vs,*r in filas:
        d=np.load(src) if isinstance(src,str) else src;G,H=np.asarray(d['G']),np.asarray(d['H']);n=len(G);f0=r[0] if r else 0;f1=r[1] if r else n-1;fs=np.linspace(f0,f1,K).astype(int)
        for v in vs:
            for j,f in enumerate(fs):
                c=H[f,1]*.0+[H[f,0,0],H[f,0,1],0] if 1 else 0;sh.paste(dibujo(nn,G[f].astype(float),H[f].astype(float),v,W,Hh,esc,c[0],c[1]),(j*W,y));D.text((j*W+2,y+1),f'{tit} {f}' if j==0 else f'{f}',fill=(150,20,20) if j==0 else (90,90,90))
            y+=Hh
    sh.save(out)
if __name__=='__main__':
    F=[]
    for q in sys.argv[3:]: nn,f,v,*r=q.split(':');F.append((nn,f,nn+' '+os.path.basename(f)[:-4],v,*[int(x) for x in r]))
    tira(sys.argv[1],F,int(sys.argv[2]),int(os.environ.get('W',90)),int(os.environ.get('H',170)),float(os.environ['E']) if 'E' in os.environ else None)
