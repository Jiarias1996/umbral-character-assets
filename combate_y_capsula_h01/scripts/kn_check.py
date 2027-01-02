"""measures of the knife clips: joins, floor, slide, arms, legs, blade against her own body and the other arm, limits, spikes. kn_check.py [clip...] -> KN/check.json"""
import sys;sys.path.insert(0,'/home/claude/scripts')
import kn_build as K
from kn_build import *
from kn_build import _sk
import pk_check as C,json,glob
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from multiprocessing import Pool
C.PK=KN;tri=rig['tri']
def sub(f): q=(SW[:,[i for i,b in enumerate(N) if f(b)]].sum(1)>.6)[tri].all(1);return tri[q]
armR=lambda b:b.startswith('Right') and any(k in b for k in('LowerArm','Hand','Thumb','Index','Middle','Ring','Little'))
PARTS={'cuerpo':sub(lambda b:not any(k in b for k in('Arm','Hand','Elbow','Thumb','Index','Middle','Ring','Little'))),'brazo izq':sub(lambda b:b.startswith('Left') and any(k in b for k in('Arm','Hand','Elbow','Thumb','Index','Middle','Ring','Little'))),'antebrazo der':sub(lambda b:b in('RightLowerArm','RightUpperArm','RightElbowHelper','RightLowerArmTwist'))}
HNDL=np.stack([np.array([kn_prop.RX*.9*np.cos(a),kn_prop.RY*.9*np.sin(a),z]) for z in(-.055,) for a in np.linspace(0,2*np.pi,8,endpoint=False)])@KNIFE[:3,:3].T+KNIFE[:3,3]
def blade_(Y,G,H,f):
    o={};B_=np.concatenate([knifepts(G[f:f+1],H[f:f+1])[0],knifepts(G[f:f+1],H[f:f+1],HNDL)[0]])
    for nm,T in PARTS.items():
        vb=np.unique(T);r=np.full(len(V),-1);r[vb]=np.arange(len(vb));t=BVHTree.FromPolygons([tuple(p) for p in Y[vb]],[tuple(x) for x in r[T]]);m=(9,0)
        for p in B_:
            l,nn,_,d=t.find_nearest(Vector(p),.4)
            if l is None: continue
            if (Vector(p)-l).dot(nn)<0 and d<.12 and PC.inside(t,p): d=-d
            m=min(m,(d,0))
        o[nm]=m[0]*1000
    return o
def go(k):
    PC.skin=_sk
    k,o=C.go(k);PC.skin=_sk;z=np.load(OUT+k+'.npz');G,H=z['G'].astype(float),z['H'].astype(float);n=len(G);kn=z['knife'] if 'knife' in z.files else np.ones(n,bool);fr=[f for f in range(0,n,3) if kn[f]];R=[blade_(_sk(G[f:f+1],H[f:f+1],np.arange(len(V)))[0],G,H,f) for f in fr]
    o['hoja_distancia_min_mm']={p:[round(min(r[p] for r in R),1),fr[int(np.argmin([r[p] for r in R]))]] for p in PARTS}
    A=np.array([handang(tr(G[f,I['RightLowerArm']])@G[f,I['RightHand']]) for f in range(0,n,3)]);o['muneca_der']=dict(giro=[round(float(x)) for x in(A[:,0].min(),A[:,0].max())],flex=[round(float(x)) for x in(A[:,1].min(),A[:,1].max())],desv=[round(float(x)) for x in(A[:,2].min(),A[:,2].max())])
    return k,o
if __name__=='__main__':
    cl=sys.argv[1:] or sorted(os.path.basename(f)[:-4] for f in glob.glob(OUT+'*.npz'));g=np.load(OUT+'Knife_Idle.npz');gd=(g['G'][0].astype(float),g['H'][0].astype(float));J=KN+'check.json';R=json.load(open(J)) if os.path.exists(J) else {}
    with Pool(2) as P:
        for k,o in P.imap(go,cl):
            z=np.load(OUT+k+'.npz');R[k]={}
            for e,nm in((0,'empieza'),(-1,'termina')):
                G,H=z['G'][e].astype(float),z['H'][e].astype(float);b=min(((C.ang(G[1:],q[0][1:]),np.linalg.norm(H-H[0]-q[1]+q[1][0],axis=1).max()*1000,w) for w,q in(('Idle',C.ID),('Knife_Idle',gd))));R[k][nm]=[b[2],round(b[0],4),round(b[1],3)]
            v=lambda e:float(np.linalg.norm(np.diff(z['H'][e],axis=0)[0]-0,axis=1).max()*120);R[k]['vel_punta_clip_m_s']=[round(v(slice(0,2)),2),round(v(slice(-2,None)),2)]
            R[k].update(o);r=R[k];print(f"{k} {r['empieza'][0]} {r['empieza'][1]:.3f}g {r['empieza'][2]:.2f}mm > {r['termina'][0]} {r['termina'][1]:.3f}g {r['termina'][2]:.2f}mm | piso {o['entra_piso_mm']} flota {o['flota_mm']} desliza {o['desliza_mm_cuadro']} | roces {o['roces_mm']} | hoja {o['hoja_distancia_min_mm']} | rod {o['rodilla']} codo {o['codo']} | tiron {o['tiron_giro_grados']} | apoyo {o['peso_sobre_el_apoyo_cm']} | muñeca {o['muneca_der']} | acel "+' '.join(f'{a}{b[0]}@{b[1]}' for a,b in o['acel_g'].items()),flush=True)
            json.dump(R,open(J,'w'),indent=1,ensure_ascii=False)
