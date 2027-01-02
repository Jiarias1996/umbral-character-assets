"""checks of the clips of blows: joins, floor, slide, arms and legs through the body, limits, spikes, balance. pk_check.py [clip...]   writes PK/check.json"""
import sys;sys.path.insert(0,'/home/claude/scripts')
from p2_lib import *;import json,glob
import p2_clip as PC
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from multiprocessing import Pool
ang=lambda A,B:float(np.degrees(Ro.from_matrix(tr(A)@B).magnitude()).max())
ID=(IG[0].astype(float),IH[0].astype(float));AL=np.arange(len(V));pony=(DOM==I['Head'])&(V[:,1]>hd('Head')[1]+.085)
MASS=dict(Hips=.142,Spine=.1,Chest=.1,UpperChest=.17,Neck=.02,Head=.069,UpperArm=.027,LowerArm=.016,Hand=.006,UpperLeg=.1,LowerLeg=.0465,Foot=.0145)
def com(G,H):
    c=0;t=0
    for k,m in MASS.items():
        for b in([k] if k in I else ['Left'+k,'Right'+k]):
            i=I[b];q=SW[:,i]>.6;q=V[q] if q.sum()>20 else V[SW[:,i]>.3];o=q.mean(0);c=c+m*(H[:,i]+np.einsum('nij,j->ni',G[:,i]@RR[i].T,o-RH[i]));t+=m
    return c/t
TP={p:tri[(SW[:,[i for i,b in enumerate(N) if f(b)]].sum(1)>.8)[tri].all(1)] for tri in[rig['tri']] for p,f in dict(legL=lambda b:b in('LeftUpperLeg','LeftLowerLeg','LeftFoot','LeftToes','LeftKneeHelper'),legR=lambda b:b in('RightUpperLeg','RightLowerLeg','RightFoot','RightToes','RightKneeHelper'),armL=lambda b:b.startswith('Left') and any(k in b for k in('LowerArm','Hand','Thumb','Index','Middle','Ring','Little')),armR=lambda b:b.startswith('Right') and any(k in b for k in('LowerArm','Hand','Thumb','Index','Middle','Ring','Little'))).items()}
def depth(Y,ta,tb):
    """how deep a goes into b, mm"""
    vb=np.unique(tb);r=np.full(len(V),-1);r[vb]=np.arange(len(vb));t=BVHTree.FromPolygons([tuple(p) for p in Y[vb]],[tuple(x) for x in r[tb]]);lo,hi=Y[vb].min(0),Y[vb].max(0);m=0
    for v in np.unique(ta)[::3]:
        p=Y[v]
        if not((p>lo)&(p<hi)).all(): continue
        l,nn,_,d=t.find_nearest(Vector(p),.12)
        if l is not None and (Vector(p)-l).dot(nn)<0 and d>m and PC.inside(t,p): m=d
    return m*1000
def go(k):
    z=np.load(PK+f'cmp/{k}.npz');G,H=z['G'].astype(float),z['H'].astype(float);n=len(G);o={'s':round((n-1)/120,3)}
    Z=np.concatenate([skinv(G[a:a+40],H[a:a+40],AL) for a in range(0,n,40)]).astype(np.float32);lo=Z[:,~pony,2].min(1)*1000;o['entra_piso_mm']=round(float(-lo.min()),1);o['flota_mm']=[round(float(lo.max()),1),int(lo.argmax())]
    # slide: sole vertices within 2 mm of the floor in two frames
    s_=0
    for s in'LR': q=SOLE[s];d=np.linalg.norm(np.diff(Z[:,q,:2],axis=0),axis=2)*1000;t=np.maximum(Z[1:,q,2],Z[:-1,q,2])<.002;s_=max(s_,max([np.median(d[f][t[f]]) if t[f].sum()>12 else 0 for f in range(n-1)]))
    o['desliza_mm_cuadro']=round(float(s_),2);fr=range(0,n,3);X={}
    for a,b in(('armL','armR'),('legL','legR'),('armL','legL'),('armR','legR'),('armL','legR'),('armR','legL')):
        v=[depth(Z[f],TP[a],TP[b]) for f in fr];
        if max(v)>3: X[a+'>'+b]=[round(max(v)),int(fr[int(np.argmax(v))])]
    PC.skin=skinv;v=[max(x[0] for x in PC.need(G,H,f).values())*1000 for f in fr];X['brazo>cuerpo y cara']=[round(max(v)),int(fr[int(np.argmax(v))])];o['roces_mm']=X
    for nm,(u,l,sg) in {'rodilla':('UpperLeg','LowerLeg',-1),'codo':('UpperArm','LowerArm',1)}.items():
        r=[]
        for F in('Left','Right'): a,b=G[:,I[F+u]],G[:,I[F+l]];be=np.degrees(np.arctan2((np.cross(a[:,:,1],b[:,:,1])*a[:,:,0]).sum(1),(a[:,:,1]*b[:,:,1]).sum(1)))*sg;r+=[be.min(),be.max()]
        o[nm]=[round(float(min(r))),round(float(max(r)))]
    j=[I[b] for b in('Hips','Head','LeftHand','RightHand','LeftFoot','RightFoot','UpperChest','LeftLowerLeg','RightLowerLeg')];a=np.linalg.norm(H[2:,j]-2*H[1:-1,j]+H[:-2,j],axis=2)*120**2/9.81;o['acel_g']={N[x]:[round(float(a[:,q].max()),1),int(a[:,q].argmax())+1] for q,x in enumerate(j)}
    w=np.linalg.norm(np.diff(Ro.from_matrix((tr(G[:-1])@G[1:]).reshape(-1,3,3)).as_rotvec().reshape(n-1,-1,3),axis=0),axis=2)*120*120*np.pi/180*0+np.degrees(np.linalg.norm(np.diff(Ro.from_matrix((tr(G[:-1])@G[1:]).reshape(-1,3,3)).as_rotvec().reshape(n-1,-1,3),axis=0),axis=2));q=[i for i in range(len(N)) if i not in FING];m=np.unravel_index(w[:,q].argmax(),w[:,q].shape);o['tiron_giro_grados']=[round(float(w[:,q].max()),1),N[q[m[1]]],int(m[0])+1]
    c=com(G,H);sup=np.array([min([np.linalg.norm(c[f,:2]-Z[f,SOLE[s],:2][Z[f,SOLE[s],2]<.006].mean(0)) for s in'LR' if (Z[f,SOLE[s],2]<.006).sum()>8] or[9]) for f in range(0,n,2)]);one=np.array([sum((Z[f,SOLE[s],2]<.006).sum()>8 for s in'LR')==1 for f in range(0,n,2)]);o['peso_sobre_el_apoyo_cm']=round(float(sup[one].max()*100),1) if one.any() else None;hy=np.degrees(np.arccos(np.clip(np.einsum('nij,nij->n',G[:,I['Head']]@RR[I['Head']].T,(G[:,I['UpperChest']]@RR[I['UpperChest']].T))/2-.5,-1,1)));o['cabeza_pecho_max']=round(float(hy.max()))
    return k,o
if __name__=='__main__':
    cl=sys.argv[1:] or sorted(os.path.basename(f)[:-4] for f in glob.glob(PK+'cmp/*.npz'));g=np.load(PK+'cmp/Fight_Idle.npz');gd=(g['G'][0].astype(float),g['H'][0].astype(float));R=json.load(open(PK+'check.json')) if os.path.exists(PK+'check.json') else {}
    for k in cl:
        z=np.load(PK+f'cmp/{k}.npz')
        for e,nm in((0,'empieza'),(-1,'termina')):
            G,H=z['G'][e].astype(float),z['H'][e].astype(float);b=min(((max(ang(G[1:],q[0][1:]),0),np.linalg.norm(H-H[0]-q[1]+q[1][0],axis=1).max()*1000,w) for w,q in(('Idle',ID),('guardia',gd))));print(f'{k} {nm} {b[2]} {b[0]:.3f} grados {b[1]:.3f} mm',end=' | ');R.setdefault(k,{})[nm]=[b[2],round(b[0],4),round(b[1],3)]
        print()
    with Pool(2) as P:
        for k,o in P.imap(go,cl): R[k].update(o);print(k,json.dumps(o,ensure_ascii=False))
    json.dump(R,open(PK+'check.json','w'),indent=1,ensure_ascii=False)
