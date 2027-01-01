"""stick figures of a capture, two views. ustick.py out.png take:a:b ..."""
import sys;sys.path.insert(0,'/home/claude/scripts')
from src import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
Q=sys.argv[2:];F,ax=plt.subplots(2*len(Q),1,figsize=(26,4.6*len(Q)))
ch=[('hips','sp1','sp2','sp3','neck','head','headend')]+[tuple(s+k for k in c) for s in'LR' for c in(('cla','ua','fa','hand'),('th','sh','ft','toe','toeend'))]
for i,q in enumerate(Q):
    k,A,B=q.split(':');A,B=int(A),int(B);J=Src(f'/home/claude/mocap/cmu/{k}.bvh',heading=np.array([0,-1,0.])).J;lt=J['Lth'][A]-J['Rth'][A];c=np.arctan2(lt[1],lt[0]);M=np.array([[np.cos(c),-np.sin(c),0],[np.sin(c),np.cos(c),0],[0,0,1]])
    for v in(0,1):
        a=ax[2*i+v]
        for n,f in enumerate(np.linspace(A,B,16).astype(int)):
            o=J['hips'][A]*[1,1,0]
            for w in ch:
                p=(np.array([J[x][f] for x in w])-o)@M;a.plot((p[:,0] if v==0 else p[:,1])*(1 if v==0 else 1)+n*1.15,p[:,2],color='k' if w[0]=='hips' else('tab:orange' if w[0][0]=='L' else 'tab:blue'),lw=2.2)
            a.text(n*1.15-.1,-.16,str(f),fontsize=9)
        a.set_aspect('equal');a.axis('off');a.set_title(q+(' frente' if v==0 else ' perfil'),fontsize=9)
plt.tight_layout(pad=.2);plt.savefig(sys.argv[1],dpi=62)
