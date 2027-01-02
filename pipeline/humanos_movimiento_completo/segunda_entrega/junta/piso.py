"""lowest point of the real mesh, every 4 frames: piso.py NN"""
import sys,glob,os;sys.path.insert(0,'/home/claude/scripts')
from v2_lib import *
n=sys.argv[1];B=body(n);ix=np.random.default_rng(3).choice(len(B.P),1800,replace=False);P,W=B.P[ix],B.PW[ix];R=[]
for f in sorted(glob.glob(f'/home/claude/work/F/{n}/cmp/*.npz')):
    d=np.load(f);G,H=d['G'][::4].astype(float),d['H'][::4].astype(float);z=0
    for i in range(len(B.N)):
        w=W[:,i]
        if w.max()<1e-3: continue
        z=z+(np.einsum('nb,vb->nv',(G[:,i]@B.RR[i].T)[:,2],P-B.RH[i])+H[:,i,2][:,None])*w
    m=z.min(1);R.append((round(float(m.min()*1000)),os.path.basename(f)[:-4],int(m.argmin()*4)));
R.sort();up=sorted(((round(float(0)),)));print(n,'hundidos >15 mm:',sum(r[0]<-15 for r in R),R[:7],flush=True)
