"""keep the face from pointing at the ceiling: gaze elevation above 10 deg is softly limited to 20 (pure function of the pose, so joins stay exact; only the Head bone turns).
fc_head.py outdir clip.npz ...   clips already treated carry the key fc_head and are skipped"""
import sys,os,numpy as np
from scipy.spatial.transform import Rotation as Ro
r=np.load('/home/claude/work/rig.npz');h=list(r['names']).index('Head');R0=r['R'][h].astype(float);out=sys.argv[1];os.makedirs(out,exist_ok=True)
for f in sys.argv[2:]:
    d=dict(np.load(f));G=d['G'].astype(float);o=f'{out}/{os.path.basename(f)}'
    if 'fc_head' in d: np.savez(o,**d);continue
    D=G[:,h]@R0.T;u=D@[0,-1,0];p=np.degrees(np.arcsin(np.clip(u[:,2],-1,1)));q=np.where(p>10,10+10*np.tanh((p-10)/10),p);ax=np.cross(u,[0,0,1]);ax/=np.linalg.norm(ax,axis=1,keepdims=True)
    N=Ro.from_rotvec(np.radians(q-p)[:,None]*ax).as_matrix()@G[:,h];d['G']=d['G'].copy();d['G'][:,h]=N;d['fc_head']=1;np.savez(o,**d)
    a=lambda X:float(np.linalg.norm(np.diff(Ro.from_matrix(X).as_rotvec(),0,axis=0)).max()) if 0 else float(np.degrees(np.abs(np.diff((Ro.from_matrix(X[:-1]).inv()*Ro.from_matrix(X[1:])).as_rotvec(),axis=0))).max()*120*120/1000)
    print(os.path.basename(f)[:-4],'arriba max %.1f > %.1f, giro max %.1f, acel cabeza %.1f > %.1f k/s2'%(p.max(),q.max(),(p-q).max(),a(G[:,h]),a(N)))
