"""close view: p2_zoom.py out.png size deg_azimuth,elev[;...] clip:frame:bone ...   solid render, arms only"""
import sys,json;sys.path.insert(0,'/home/claude/scripts')
from p2_lib import *
from PIL import Image,ImageDraw
out,S,az=sys.argv[1:4];S=int(S);az=[tuple(map(float,a.split(','))) for a in az.split(';')];J=sys.argv[4:];tri=rig['tri'];R=[]
def rast(Y,c,a,e,span):
    a,e=np.radians(a),np.radians(e);r=np.array([np.cos(a),np.sin(a),0]);f=np.array([-np.sin(a)*np.cos(e),np.cos(a)*np.cos(e),-np.sin(e)]);u=np.cross(r,f);X=np.stack([(Y-c)@r,(Y-c)@u,(Y-c)@f],-1);p=np.stack([X[:,0]/span*S+S/2,S/2-X[:,1]/span*S],-1);T=p[tri];k=((T.max(1)>0)&(T.min(1)<S)).all(1);im=np.full((S,S,3),40,np.uint8);zb=np.full((S,S),1e9);N_=np.cross(Y[tri[:,1]]-Y[tri[:,0]],Y[tri[:,2]]-Y[tri[:,0]]);N_/=np.linalg.norm(N_,axis=1,keepdims=True)+1e-12;L=.35+.65*np.clip(N_@-f*.6+N_@np.array([0,0,1.])*.3+N_@r*.25,0,1)
    dom=DOM[tri[:,0]];rs=np.array([N[j].startswith('Right') for j in range(len(N))])[dom];fg=np.isin(dom,FING)
    for t in np.where(k)[0]:
        q=T[t];x0,y0=np.maximum(np.floor(q.min(0)).astype(int),0);x1,y1=np.minimum(np.ceil(q.max(0)).astype(int),S-1)
        if x1<x0 or y1<y0: continue
        gx,gy=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1));d=(q[1,1]-q[2,1])*(q[0,0]-q[2,0])+(q[2,0]-q[1,0])*(q[0,1]-q[2,1])
        if abs(d)<1e-9: continue
        w0=((q[1,1]-q[2,1])*(gx-q[2,0])+(q[2,0]-q[1,0])*(gy-q[2,1]))/d;w1=((q[2,1]-q[0,1])*(gx-q[2,0])+(q[0,0]-q[2,0])*(gy-q[2,1]))/d;w2=1-w0-w1;m=(w0>=-.01)&(w1>=-.01)&(w2>=-.01);z=w0*X[tri[t,0],2]+w1*X[tri[t,1],2]+w2*X[tri[t,2],2];zz=zb[y0:y1+1,x0:x1+1];m&=z<zz;zz[m]=z[m];im[y0:y1+1,x0:x1+1][m]=np.array((225,120,110) if rs[t] else (170,185,200))*L[t]*(1.1 if fg[t] else .95)
    return im
for j in J:
    k,f,b,*sp=j.split(':');z=np.load(k+'.npz' if '/' in k else f'/home/claude/work/P2/cmp/{k}.npz');f=int(f);Y=skinv(z['G'][f:f+1].astype(float),z['H'][f:f+1].astype(float),np.arange(len(V)))[0];c=z['H'][f,I[b]].astype(float)
    for a,e in az: im=Image.fromarray(rast(Y,c,a,e,float(sp[0]) if sp else .5));ImageDraw.Draw(im).text((3,3),f'{k.split("/")[-1]} {f} az{a:.0f}',fill=(255,255,0));R.append(im)
C=len(az)*max(1,6//len(az));W_=Image.new('RGB',(S*min(C,len(R)),S*(-(-len(R)//C))))
for i,x in enumerate(R): W_.paste(x,(i%C*S,i//C*S))
W_.save(out)
