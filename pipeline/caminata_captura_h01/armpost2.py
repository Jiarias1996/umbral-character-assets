"""arm clearance on a finished clip: smallest extra abduction / outward roll per frame (mesh test), eased to zero at both ends so the joins stay exact
   armpost.py clip.npz solution.npz"""
import sys,numpy as np
from scipy.spatial.transform import Rotation as Ro
f,z=sys.argv[1:3];M_=sys.argv[3] if len(sys.argv)>3 else 'open';d=dict(np.load(f));c=np.load(z);r=np.load('/home/claude/work/rig.npz');N=[str(x) for x in d['names']];I={n:i for i,n in enumerate(N)};G=d['G'];H=d['H'];n=len(G);t=np.arange(n);e=np.clip(np.minimum(t,n-1-t)/12,0,1);e=e*e*(3-2*e) if M_=='open' else e*0+1
for s,F,sg in(('L','Left',1),('R','Right',-1)):
    al=c[s][:n]*e;ro=c['r'+s][:n]*e
    if M_=='const': al=al*0+c[s].max()+3.5;ro=ro*0+c['r'+s].max()
    th=np.einsum('nij,kj->nik',G[:,I['UpperChest']],r['R'][I['UpperChest']]);o=H[:,I[F+'UpperArm']].copy();up=o-H[:,I[F+'LowerArm']];up/=np.linalg.norm(up,axis=1,keepdims=True)
    M=Ro.from_rotvec(np.radians(-sg*al)[:,None]*th[:,:,1]).as_matrix()@Ro.from_rotvec(np.radians(sg*ro)[:,None]*up).as_matrix()
    ks=[I[F+'UpperArm']]
    for i in range(len(N)):
        if r['par'][i] in ks: ks.append(i)
    for i in ks: G[:,i]=M@G[:,i];H[:,i]=o+np.einsum('nij,nj->ni',M,H[:,i]-o)
    print(s,'abd máx',al.max().round(1),'giro máx',ro.max().round(1))
d['G']=G;d['H']=H;np.savez(f,**d)
