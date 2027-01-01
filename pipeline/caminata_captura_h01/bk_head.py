"""the person of CMU 113_01 walks backwards looking over the right shoulder. She has to keep her eyes on what is in front: the slow part of the
head turn is reduced (HK, default .2), the small captured movements stay. Neck takes half.   bk_head.py [cyc:]file"""
import sys,os;_v=sys.argv[1:];sys.argv=['x'];sys.path.insert(0,'/home/claude/scripts');from polish import *;from scipy.spatial.transform import Rotation as Ro
k=float(os.environ.get('HK','.2'));ub=lambda b:np.einsum('nij,kj->nik',G[:,I[b]],RR[I[b]])
for f in _v:
    cyc=f.startswith('cyc:');f=f[4:] if cyc else f;d=dict(np.load(f));G,H=d['G'].copy(),d['H'].copy();T=ub('UpperChest');h=np.einsum('nji,njk->nik',T,ub('Head'));y=np.degrees(np.unwrap(np.arctan2(h[:,0,1]*-1,h[:,1,1])))
    lo=np.r_[gf(y[:-1],40,mode='wrap'),0] if cyc else gf(y,40,mode='nearest');lo[-1]=lo[0] if cyc else lo[-1];a=-(1-k)*lo;Z=lambda w:Ro.from_rotvec(np.radians(a*w)[:,None]*T[:,:,2]).as_matrix();G[:,I['Neck']]=Z(.5)@G[:,I['Neck']];G[:,I['Head']]=Z(1.)@G[:,I['Head']]
    for b in('Neck','Head'): i=I[b];p=par[i];H[:,i]=H[:,p]+np.einsum('nij,kj,k->ni',G[:,p],RR[p],RH[i]-RH[p])
    print(f,'giro de cabeza respecto del pecho antes',y[::40].round().tolist(),'ahora',(y+a)[::40].round().tolist());d['G'],d['H']=G,H;np.savez(f,**d)
