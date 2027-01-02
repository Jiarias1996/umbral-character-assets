"""fits the knife handle and the fingers of the right hand, measured on the skin. -> KN/src/grip.npz. Everything in the frame of WeaponSocket_R (x+ back of the hand, palm at x-; y+ along the forearm towards the fingers; z+ thumb / index side)"""
import sys;sys.path.insert(0,'/home/claude/scripts')
from pk_build import *
from scipy.optimize import least_squares
KN=W+'KN/';i0=I['WeaponSocket_R'];S0=RR[i0];O0=RH[i0]
RX,RY,HL=.0088,.0122,.112          # half thickness, half height (edge to spine) and length of the handle
def frame_(t,a):                    # blade axis b: +z tilted t towards +y (and a towards +x); edge e perpendicular to it, on the side of the fingertips (+y)
    b=unit(np.array([np.sin(a),np.sin(t)*np.cos(a),np.cos(t)*np.cos(a)]));e=np.array([0,1,0])-b*b[1];e=unit(e);return np.stack([np.cross(e,b),e,b],1)      # columns: side, edge, blade
def sd(p,c,A):                       # signed distance to the handle (oval, straight)
    q=(p-c)@A;k=np.linalg.norm(q[...,:2]/[RX,RY],axis=-1);r=np.linalg.norm(q[...,:2],axis=-1);d=(k-1)*r/np.maximum(k,1e-6);z=np.maximum(np.abs(q[...,2]+ZC)-HL/2,0);return np.where(z>0,np.hypot(np.maximum(d,0),z),d)
ZC=.0
HV=np.where(SW[:,[i for i in range(len(N)) if N[i].startswith('Right') and (i in FING or N[i]=='RightHand')]].sum(1)>.6)[0]
def handskin(ang):
    """ang: dict finger -> (abd, a,b,c) degrees"""
    G=RR.copy()[None];L=IL.copy()
    for nm,(ab,*c) in ang.items():
        for s,x in zip(('Metacarpal','Proximal','Distal') if nm=='Thumb' else('Proximal','Intermediate','Distal'),c if nm!='Thumb' else c[:3]):
            j=I['Right'+nm+s];rr=RR[par[j]].T@RR[j]
            if nm=='Thumb' and s=='Metacarpal': L[j]=rr@eu('x',-x)@eu('y',ang[nm][0])@eu('z',ang[nm][4])
            else: L[j]=rr@(eu('z',ab) if s=='Proximal' and nm!='Thumb' else np.eye(3))@eu('x',-x)
    for j in FING: G[:,j]=G[:,par[j]]@L[j]
    H=FK(G,RH[1][None],np.zeros((1,3)));return (skinv(G,H,HV)[0]-O0)@S0,L
def phal(nm): return [np.where(SW[HV][:,I['Right'+nm+s]]>.5)[0] for s in(('Metacarpal','Proximal','Distal') if nm=='Thumb' else('Proximal','Intermediate','Distal'))]
PALM=np.where(SW[HV][:,I['RightHand']]>.6)[0]
F4=('Index','Middle','Ring','Little')
def fit(t,sg=1):
    """sg 1: blade out of the thumb side (hammer); the same handle serves the inverted grip"""
    Y0,_=handskin({});best=None
    def pal(x): A=frame_(np.radians(t),x[2]);d=sd(Y0[PALM],np.array([x[0],x[1],0]),A);return d
    # handle against the palm: 1 cm behind the heads of the metacarpals
    f=lambda x:np.r_[np.minimum(pal(x)-.0002,0)*40,(np.sort(pal(x))[:5].mean()-.0005)*40,(x[1]+YH)*6,x[2]*.03]
    r=least_squares(f,[-.01,-YH,0.]);x=r.x;c=np.array([x[0],x[1],0.]);A=frame_(np.radians(t),x[2]);ang={}
    print('tilt',t,'centro mm',(c*1000).round(1),'a',np.degrees(x[2]).round(1),'palma min mm',(pal(x).min()*1000).round(2))
    for nm in F4:
        ph=phal(nm)
        def g(a):
            Y,_=handskin({nm:a});d=[sd(Y[q],c,A) for q in ph];pen=np.concatenate([np.minimum(x_+.0002,0) for x_ in d])*60;gap=[(max(x_.min(),0))*60 for x_ in d];return np.r_[pen,gap,(a[3]-.62*a[2])*.0012,a[0]*.004,np.minimum(a[1:]-10,0)*.02,np.maximum(a[1:]-[88,108,75],0)*.02]
        rs=[least_squares(g,a0,diff_step=.01) for a0 in([0,55,70,40],[0,75,85,50],[0,40,90,55])];r=min(rs,key=lambda r:r.cost);ang[nm]=r.x
    nm='Thumb';ph=phal(nm);ot=np.concatenate([q for k in('Index','Middle') for q in phal(k)])
    def g(a):
        Y,_=handskin({**ang,nm:a});d=[sd(Y[q],c,A) for q in ph];pen=np.concatenate([np.minimum(x_+.0002,0) for x_ in d])*60;gap=[max(d[2].min(),0)*60,max(d[1].min()-.004,0)*25]
        D=np.linalg.norm(Y[ph[2]][:,None]-Y[ot][None],axis=2).min(1);co=np.minimum(D-.0035,0)*25      # it lies next to the index and middle, not inside them
        return np.r_[pen,gap,co,np.maximum(np.abs(a)-[30,45,45,60,45],0)*.02,(a-THUMB0)*.0008]
    rs=[least_squares(g,np.array(a0,float),diff_step=.01) for a0 in(THUMB0,[0,20,20,20,-20],[10,0,30,40,20],[-15,10,10,30,-35])];r=min(rs,key=lambda r:r.cost);ang[nm]=r.x
    Y,L=handskin(ang);out={}
    for nm in(*F4,'Thumb'): out[nm]=[(round(float(sd(Y[q],c,A).min()*1000),1)) for q in phal(nm)];print(' ',nm,'angulos',ang[nm].round(0),'piel-mango mm por falange',out[nm],'costo')
    print('  dedos: punta vs palma mm',{nm:round(float(np.linalg.norm(Y[phal(nm)[2]][:,None]-Y[PALM][None],axis=2).min()*1000),1) for nm in F4});return c,A,ang,L,out
YH=.030;THUMB0=np.array([0,5,25,35,0.])
if __name__=='__main__':
    for t in [float(x) for x in sys.argv[1:]]:
        c,A,ang,L,o=fit(t);os.makedirs(KN+'src',exist_ok=True);np.savez(KN+f'src/grip_{int(t)}.npz',c=c,A=A,L=L)
