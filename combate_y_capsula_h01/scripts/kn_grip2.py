"""grip of the knife: pose of the handle and closed fingers of the right hand, solved together and measured on the skin -> KN/src/grip.npz (KNIFE 4x4 knife -> WeaponSocket_R, L locals of the fingers).
Socket axes: x+ back of the hand (the palm looks to x-), y+ along the forearm to the fingers, z+ side of the thumb."""
import sys;sys.path.insert(0,'/home/claude/scripts')
from pk_build import *
from scipy.optimize import least_squares
from kn_prop import RX,RY,HL
KN=W+'KN/';i0=I['WeaponSocket_R'];S0=RR[i0];O0=RH[i0];F4=('Index','Middle','Ring','Little')
HV=np.where(SW[:,[i for i in range(len(N)) if N[i].startswith('Right') and (i in FING or N[i]=='RightHand')]].sum(1)>.6)[0];WH=SW[HV]
def segs(nm): return ('Metacarpal','Proximal','Distal') if nm=='Thumb' else('Proximal','Intermediate','Distal')
PH={nm:[np.where(WH[:,I['Right'+nm+s]]>.5)[0] for s in segs(nm)] for nm in(*F4,'Thumb')};PALM=np.where(WH[:,I['RightHand']]>.6)[0]
def locs(a):
    """a: dict finger -> angles. fingers: ab, mcp, pip, dip. thumb: meta x y z, prox x, dist x"""
    L=IL.copy()
    for nm in F4:
        ab,*c=a[nm]
        for s,x in zip(segs(nm),c): j=I['Right'+nm+s];L[j]=RR[par[j]].T@RR[j]@(eu('z',ab) if s=='Proximal' else np.eye(3))@eu('x',-x)
    t=a['Thumb'];j=I['RightThumbMetacarpal'];L[j]=RR[par[j]].T@RR[j]@eu('x',t[0])@eu('y',-t[1])@eu('z',-t[2])
    for s,x in(('Proximal',t[3]),('Distal',t[4])): j=I['RightThumb'+s];L[j]=RR[par[j]].T@RR[j]@eu('x',-x)
    return L
def skinh(L):
    G=RR.copy()[None]
    for j in FING: G[:,j]=G[:,par[j]]@L[j]
    return (skinv(G,FK(G,RH[1][None],np.zeros((1,3))),HV)[0]-O0)@S0
def handle(q):
    x,y,t,a,r=q;t,a=np.radians(t),np.radians(a);b=unit(np.array([np.sin(a),np.sin(t)*np.cos(a),np.cos(t)*np.cos(a)]));e=unit(np.array([0,1.,0])-b*b[1]);e=Ro.from_rotvec(b*np.radians(r)).apply(e);return np.array([x,y,0]),np.stack([np.cross(e,b),e,b],1)
def sd(p,c,A):
    q=(p-c)@A;k=np.linalg.norm(q[...,:2]/[RX,RY],axis=-1);r=np.linalg.norm(q[...,:2],axis=-1);d=(k-1)*r/np.maximum(k,1e-6);z=np.maximum(np.abs(q[...,2])-HL/2,0);return np.where(z>0,np.hypot(np.maximum(d,0),z),d)
def unpack(x): return dict(zip(F4,[np.r_[x[5+3*i:8+3*i],x[7+3*i]*.55] for i in range(4)]),Thumb=x[17:22])
PR=dict(Index=(2,36,92),Middle=(0,44,97),Ring=(-2,52,98),Little=(-4,60,98));X0=np.r_[.006,-.026,32.,0,0,np.concatenate([PR[k] for k in F4]),[0,8,30,20,25]]
SC=np.r_[.01,.01,12,10,25,np.tile([4,16,16],4),[14,14,14,18,18]]
def res(u):
    x=X0+u*SC;c,A=handle(x[:5]);Y=skinh(locs(unpack(x)));o=[];P=lambda d:np.minimum(d-.0003,0)*700
    d=sd(Y[PALM],c,A);o.append(P(d));o.append([max(np.sort(d)[:4].mean()-.0008,0)*700])
    for nm in F4:
        for k,q in enumerate(PH[nm]): d=sd(Y[q],c,A);o.append(P(d));o.append([max(d.min()-.0006,0)*(700 if k else 250)])
    for k,q in enumerate(PH['Thumb']): d=sd(Y[q],c,A);o.append(P(d));k and o.append([max(d.min()-.0006,0)*(600 if k==2 else 120)])
    tp=Y[PH['Thumb'][2]]
    for nm in('Index','Middle'): q=Y[np.concatenate(PH[nm][1:])];D=np.linalg.norm(tp[:,None]-q[None],axis=2).min(1);o.append(np.minimum(D-.004,0)*300)
    o.append([(-((Y[PH['Thumb'][2]]-c)@A)[:,2].mean()+.030)*40])      # the thumb closes near the index, not at the butt
    for nm in F4: D=np.linalg.norm(Y[PH[nm][2]][:,None]-Y[PALM][None],axis=2).min(1);o.append(np.minimum(D-.003,0)*300)
    o.append([((c@np.eye(3))[2])*0,np.diff([x[6],x[9],x[12],x[15]]).clip(max=0).sum()*.02]);o.append(u*.55);o.append([max(x[2]-46,0)*.5,max(20-x[2],0)*.5]);return np.concatenate([np.ravel(v) for v in o])
if __name__=='__main__':
    best=None
    for t,x_ in((22,.006),(32,.012),(32,0),(42,.006)):
        u0=np.zeros(len(X0));u0[2]=(t-X0[2])/SC[2];u0[0]=(x_-X0[0])/SC[0];B_=np.r_[3,3,2,2,2,np.tile([1.5,1.1,1.5],4),np.full(5,1.8)];r=least_squares(res,u0,bounds=(-B_,B_),x_scale=.5,diff_step=.02,max_nfev=60);print('inicio',t,'costo',r.cost.round(2),'inclinacion',(X0+r.x*SC)[2].round(1));best=r if best is None or r.cost<best.cost else best
    x=X0+best.x*SC;a=unpack(x);L=locs(a);c,A=handle(x[:5]);Y=skinh(L);print('mango mm',(c*1000).round(1),'incl',x[2:5].round(1));print('palma',round(sd(Y[PALM],c,A).min()*1000,1))
    for nm in(*F4,'Thumb'): print(nm,np.round(a[nm]),'piel-mango mm',[round(float(sd(Y[q],c,A).min()*1000),1) for q in PH[nm]])
    K=np.eye(4);K[:3,:3]=A;K[:3,3]=c;K[:3,3]+=A[:,2]*.0;np.savez(KN+'src/grip.npz',KNIFE=K,L=L,x=x)
    # open / relaxed variants for the fingers that are not frozen
    al={k:v.copy() for k,v in a.items()}
    for nm,k in zip(F4,(9,6,8,13)): al[nm][1:]-=np.array([.9,.8,.5])*k
    al['Thumb'][3:]-=8;np.savez(KN+'src/grip_loose.npz',L=locs(al))
