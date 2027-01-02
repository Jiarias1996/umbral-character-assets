"""last file on starts, stops and the stumble: where a leg locks straight for an instant the hips come down a few millimetres, and a foot in the air loses what is left of a one-frame jump. Ends untouched.  hr_lima.py file ..."""
import sys;_v=sys.argv[1:];sys.argv=['x'];sys.path.insert(0,'/home/claude/scripts')
import os;os.environ['W_']='/home/claude/work/'
from polish import *;from compose import solve,smoothstep
from scipy.ndimage import maximum_filter1d
for f in _v:
    d=dict(np.load(f));G,H=d['G'].astype(float),d['H'].astype(float);n=len(G);root=H[:,0].copy();DR=np.einsum('nij,kj->nik',G[:,1],RR[1]);P=H[:,1]-np.einsum('nij,j->ni',DR,RH[1]-hc);A={s:H[:,I[F+'Foot']].copy() for s,F in full.items()};t=np.arange(n);hold=smoothstep(t/16)*smoothstep((n-1-t)/16);need=np.zeros(n)
    for s,F in full.items():
        D=np.linalg.norm(A[s]-H[:,I[F+'UpperLeg']],axis=1);need=np.maximum(need,D-(LT[s]+LS[s])*.986)
    need=np.maximum(need,0);P[:,2]-=gf(maximum_filter1d(need,13),6)*hold*1.1;cl=clearance(G,H);rep=[]
    for s,F in full.items():
        for _ in range(3):
            r=A[s]-P;a=np.r_[0,np.linalg.norm(np.diff(r,2,axis=0),axis=1)*14400,0];loc=np.array([np.r_[a[max(0,i-9):max(0,i-2)],a[i+3:i+10],0].max() for i in range(n)]);e=(a-1.8*loc-22)*(hold>.9);i=int(e.argmax())
            if e[i]<=0: break
            w=np.exp(-((t-i)/6.)**2)*hold;A2=A[s]*(1-w[:,None])+(P+gf(r,2.6,axis=0))*w[:,None];a2=np.linalg.norm(np.diff(A2-P,2,axis=0),axis=1).max()*14400;rep.append((s,i,round(float(a[i])),round(float(a2))));A[s]=A2
    G,H,ov=solve(G,P,A);c2=clearance(G,H)
    for s in full:
        low=np.maximum(-c2[s]-.0005,0)*hold
        if low.max()>.0003: A[s][:,2]+=gf(low,2)*1.2
    G,H,ov=solve(G,P,A);G[:,0]=d['G'][:,0];H[:,0]=root;e=(0,n-1);G[[0,-1]],H[[0,-1]]=d['G'][[0,-1]],d['H'][[0,-1]];d['G'],d['H']=G,H;np.savez(f,**d);print('lima',os.path.basename(f)[:-4],'baja mm',round(float(need.max()*1000),1),rep)
