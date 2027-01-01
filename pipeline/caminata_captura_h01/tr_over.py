"""a layer over a clip, as the engine would add it.  tr_over.py clip.npz layer.npz out.npz [weight] [cycles] [layer weight list]"""
import sys,numpy as np
from scipy.spatial.transform import Rotation as Ro
r=np.load('/home/claude/work/FC/rig.npz');N=[str(x) for x in r['names']];I={n:i for i,n in enumerate(N)};par=r['par'];RR=r['R'].astype(float);RH=r['head'].astype(float)
def over(G,H,LG,hu,t,w):
    """G,H base frames; t frame of the layer for each; w weight"""
    G0=G.copy();H=H.copy();G=G.copy();m=len(LG)-1;k=np.asarray(t)%m if m>2 else np.zeros(len(t),int)
    for b in map(str,hu):
        i=I[b];p=par[i];l=np.einsum('nji,njk->nik',G0[:,p],G0[:,i]);d=(RR[p].T@RR[i]).T@np.einsum('nji,njk->nik',LG[:,p],LG[:,i])[k];d=Ro.from_rotvec(Ro.from_matrix(d).as_rotvec()*np.reshape(w,(-1,1))).as_matrix();G[:,i]=G[:,p]@l@d;H[:,i]=H[:,p]+np.einsum('nij,j->ni',G[:,p]@RR[p].T,RH[i]-RH[p])
    return G,H
if __name__=='__main__':
    a=sys.argv;c=np.load(a[1]);l=np.load(a[2]);w=float(a[4]) if len(a)>4 else 1.;q=int(a[5]) if len(a)>5 else 1;G=c['G'].astype(float);H=c['H'].astype(float);n=len(G)-1;G=np.concatenate([G[:-1]]*q+[G[:1]]);H=np.concatenate([H[:-1]]*q+[H[:1]]);g,h=over(G,H,l['G'].astype(float),l['huesos'],np.arange(len(G)),np.full(len(G),w));np.savez(a[3],names=N,G=g,H=h,fps=120.,travel=0.)
