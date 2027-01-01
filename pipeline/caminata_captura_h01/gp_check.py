"""checks of the clips of blows and falls: joins, floor, slide, joint limits, spikes. gp_check.py [clip...]   writes GP/check.json"""
from gp_solve import *
import json,sys
C=W+'GP/cmp/';ALL=['Hit_Front','Hit_Back','Hit_Left','Hit_Right','Stagger_Back','Knockdown_Back','Down_Back_Idle','Down_Front_Idle','GetUp_Back','GetUp_Front','Death_Back','Death_Front']
Q={k:np.load(C+k+'.npz') for k in ALL};cl=sys.argv[1:] or ALL;dom=WD.argmax(1);pony=np.zeros(len(V),bool);pony[PONY]=1;R_={}
ang=lambda A,B:float(np.degrees(Ro.from_matrix(tr(A)@B).magnitude()).max())
def rel(k,f):   # pose seen from the Root
    z=Q[k];g,h=(IG[0],IH[0]) if k=='Idle' else (z['G'][f],z['H'][f]);return g,h-h[0]*[1,1,0] if k!='Idle' else h-h[0]*[1,1,0]
Q['Idle']=None
print('== uniones (grados, mm)')
for a,fa,b,fb in [('Idle',0,k,0) for k in ALL if k.startswith(('Hit','Stag','Knock','Death'))]+[(k,-1,'Idle',0) for k in ALL if k.startswith(('Hit','Stag','GetUp'))]+[('Knockdown_Back',-1,'Down_Back_Idle',0),('Down_Back_Idle',-1,'Down_Back_Idle',0),('Down_Back_Idle',0,'GetUp_Back',0),('Knockdown_Back',-1,'GetUp_Back',0),('Death_Front',-1,'Down_Front_Idle',0),('Down_Front_Idle',-1,'Down_Front_Idle',0),('Down_Front_Idle',0,'GetUp_Front',0),('Death_Front',-1,'GetUp_Front',0)]:
    (g,h),(g2,h2)=rel(a,fa),rel(b,fb);e=(ang(g[1:],g2[1:]),float(np.linalg.norm(h[1:]-h2[1:],axis=1).max()*1000));R_.setdefault('uniones',{})[a+'>'+b]=e
    print(f'  {a}>{b}: {e[0]:.3f} {e[1]:.2f}'+('   <<<<' if e[0]>.05 or e[1]>.5 else ''))
for k in cl:
    G,H=Q[k]['G'].astype(float),Q[k]['H'].astype(float);n=len(G);Z=np.concatenate([skin(G[a:a+40],H[a:a+40],np.arange(len(V))) for a in range(0,n,40)]).astype(np.float32);z=Z[...,2];lo=z[:,~pony].min(1)*1000;o={}
    o['entra_mm']=round(float(-lo.min()),1);o['cuadro']=int(lo.argmin());o['flota_max_mm']=round(float(lo.max()),1);o['flota_cuadro']=int(lo.argmax());o['cola_mm']=round(float(-z[:,pony].min()*1000))
    # slide of skin that touches the floor in both frames (within 3 mm): the slowest-moving 30% of it must be still when weight is on it
    d=np.linalg.norm(np.diff(Z[...,:2],axis=0),axis=2)*1000;t=(np.maximum(z[1:],z[:-1])<.003)&~pony;s=np.array([np.median(d[f][t[f]]) if t[f].sum()>8 else 0 for f in range(n-1)]);o['desliza_mediana_mm_cuadro']=[round(float(s.max()),1),int(s.argmax())];o['desliza_total_mm']=round(float(s.sum()))
    for nm,(u,l,s_) in {'rodilla':('UpperLeg','LowerLeg',-1),'codo':('UpperArm','LowerArm',1)}.items():
        mn,mx,tw=[],[],[]
        for F in('Left','Right'):
            a,b=G[:,I[F+u]],G[:,I[F+l]];be=np.degrees(np.arctan2((np.cross(a[:,:,1],b[:,:,1])*a[:,:,0]).sum(1),(a[:,:,1]*b[:,:,1]).sum(1)))*s_;mn.append(be.min());mx.append(be.max());h=np.degrees(np.arcsin(np.clip((a[:,:,0]*b[:,:,1]).sum(1),-1,1)));tw.append(np.abs(h).max())
        o[nm]=[round(float(min(mn))),round(float(max(mx))),'fuera de plano',round(float(max(tw)))]
    nh=LOC(G);i=I['Head'];hd_=tr(G[:,I['UpperChest']])@G[:,i];hr=tr(IG[0][I['UpperChest']])@IG[0][i];o['cabeza_vs_pecho_max']=round(float(np.degrees(Ro.from_matrix(hr.T@hd_).magnitude()).max()))
    j=[I[b] for b in('Hips','Head','LeftHand','RightHand','LeftFoot','RightFoot','UpperChest')];a=np.linalg.norm(H[2:,j]-2*H[1:-1,j]+H[:-2,j],axis=2)*120**2/9.81;o['acel_g']={N[x]:[round(float(a[:,q].max()),1),int(a[:,q].argmax())+1] for q,x in enumerate(j)}
    jk=np.linalg.norm(np.diff(H[:,j],3,axis=0),axis=2);med=np.median(jk,0)+2e-4;o['pico_tiron']={N[x]:[round(float(jk[:,q].max()*1000),1),int(jk[:,q].argmax())] for q,x in enumerate(j) if jk[:,q].max()>.012}
    if k.startswith(('Death','Knock')): e=next(f for f in range(n) if np.linalg.norm(H[f:]-H[-1],axis=2).max()<.002);o['quieta_desde']=e
    R_[k]=o;print(k,n,json.dumps(o,ensure_ascii=False))
json.dump(R_,open(W+'GP/check.json','w'),indent=1)
