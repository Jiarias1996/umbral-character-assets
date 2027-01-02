"""measures every clip: cr_check.py [clip...]  -> CR/check.json"""
import sys;sys.path.insert(0,'/home/claude/scripts')
from cr_lib import *
import pk_check as C,glob
from multiprocessing import Pool
AL=np.arange(len(V));DV=np.where(~C.pony)[0]
ST=6
OKPAIR={}
def go(k):
    z=np.load(OUT+k+'.npz');G,H=z['G'].astype(float),z['H'].astype(float);n=len(G);o={'s':round((n-1)/120,2)};cap0=z['cap0'];con=json.loads(str(z['contactos']))
    Z=np.concatenate([skinv(G[a:a+40],H[a:a+40],AL) for a in range(0,n,40)]).astype(np.float32);lo=Z[:,DV,2].min(1)*1000;o['entra_piso_mm']=[round(float(-lo.min()),1),int(lo.argmin())];o['flota_mm']=[round(float(lo.max()),1),int(lo.argmax())]
    w=0
    for s in'LR':
        q=SOLE[s];Y=Z[:,q];lo_=Y[...,2].min(1);d=np.linalg.norm(np.diff(Y[...,:2],axis=0),axis=2)*1000
        for f in range(n-1):
            if max(lo_[f],lo_[f+1])<.0022: i=np.argsort(Y[f,:,2])[:8];m=float(np.median(d[f][i]));w=max(w,(m,f)) if w else (m,f)
    o['desliza_mm_cuadro']=[round(w[0],2),w[1]] if w else None
    c=np.radians(cap0[2]);R_=np.array([[np.cos(c),-np.sin(c)],[np.sin(c),np.cos(c)]]);X=Z[...,:2]@R_.T.astype(np.float32)+cap0[:2].astype(np.float32);r=np.linalg.norm(X[:,DV],axis=2).max(1);o['coleta_radio_m']=round(float(np.linalg.norm(X[:,np.where(C.pony)[0]],axis=2).max()),3);o['radio_max_m']=[round(float(r.max()),3),int(r.argmax())];o['alto_max_m']=round(float(Z[...,2].max()),2)
    fr=sorted(set(range(0,n,ST)));E={}
    for a,b in(('armL','armR'),('armL','legL'),('armR','legR'),('armL','legR'),('armR','legL'),('legL','legR')):
        v=[C.depth(Z[f],C.TP[a],C.TP[b]) for f in fr]
        if max(v)>3: E[a+'>'+b]=[round(max(v)),int(fr[int(np.argmax(v))]),round(float(np.mean(np.array(v)>10)),2)]
    PC.skin=skinv;v=[max(x[0] for x in PC.need(G,H,f).values())*1000 for f in fr];E['brazo>cuerpo']=[round(max(v)),int(fr[int(np.argmax(v))]),round(float(np.mean(np.array(v)>10)),2)];o['roces_mm']=E
    for nm,(u,l,sg) in {'rodilla':('UpperLeg','LowerLeg',-1),'codo':('UpperArm','LowerArm',1)}.items():
        q=[]
        for F in('Left','Right'): a,b=G[:,I[F+u]],G[:,I[F+l]];be=np.degrees(np.arctan2((np.cross(a[:,:,1],b[:,:,1])*a[:,:,0]).sum(1),(a[:,:,1]*b[:,:,1]).sum(1)))*sg;q+=[be.min(),be.max()]
        o[nm]=[round(float(min(q))),round(float(max(q)))]
    j=[I[b] for b in('Hips','Head','LeftHand','RightHand','LeftFoot','RightFoot')];a=np.linalg.norm(H[2:,j]-2*H[1:-1,j]+H[:-2,j],axis=2)*120**2/9.81;o['acel_g']={N[x]:[round(float(a[:,q].max()),1),int(a[:,q].argmax())+1] for q,x in enumerate(j)}
    rv=Ro.from_matrix((tr(G[:-1])@G[1:]).reshape(-1,3,3)).as_rotvec().reshape(n-1,-1,3);w=np.degrees(np.linalg.norm(np.diff(rv,axis=0),axis=2));q=[i for i in range(len(N)) if i not in FING];m=np.unravel_index(w[:,q].argmax(),w[:,q].shape);o['tiron_giro_grados']=[round(float(w[:,q].max()),1),N[q[m[1]]],int(m[0])+1]
    co=[]
    for a,b,part,su in con:
        if part in('seat','head','back'): 
            fs=range(a,min(b,n),10)
            if part=='seat': i=np.where(SW[:,[I[x] for x in('Hips','LeftUpperLeg','RightUpperLeg')]].sum(1)>.6)[0];d=[-Z[f,i,2].min()*1000 for f in fs];co.append([part,su,round(min(d),1),round(max(d),1)])
            continue
        F=full[part[-1]];p=dict(hand='hand',fore='fore',both='both')[part[:-1]];P=H[:,1];d=[sdepth(G,P,F,f,su,p,cap0)[0]*1000 for f in range(a,min(b,n),10)];co.append([part,su,round(float(min(d)),1),round(float(np.median(d)),1),round(float(max(d)),1)])
    o['contacto_mm_min_med_max (+ dentro)']=co
    z_=lowz(G,H[:,1],['Hips','LeftUpperLeg','RightUpperLeg']);q=np.where(SW[:,[I[x] for x in('Hips','LeftUpperLeg','RightUpperLeg')]].sum(1)>.6)[0][::4];t=Z[:,q,2];sl2=[float(np.median(np.linalg.norm(Z[f+1,q[k_],:2]-Z[f,q[k_],:2],axis=1)))*1000 for f in range(n-1) if z_[f]<.003 and z_[f+1]<.003 for k_ in[np.argsort(t[f])[:8]]];o['cola_desliza_mm_cuadro']=round(max(sl2),2) if sl2 else None
    o['bucle']=bool(np.abs(G[0]-G[-1]).max()<1e-4);return k,o
REF={}
def refs():
    R={'Idle':(IG[0],IH[0])}
    for nm in('Capsule_Sad_Sit_Idle','Capsule_Sad_Stand_Idle','Capsule_Rest_Idle','Capsule_Sad_Sit_Glass_Idle','Capsule_Sad_Pace_L','Capsule_Sad_Pace_R','Capsule_Rest_Pace','Capsule_Rest_Pace_Tight','Capsule_Sad_Pace_Line'):
        if os.path.exists(OUT+nm+'.npz'): d=np.load(OUT+nm+'.npz');R[nm]=(d['G'][0].astype(float),d['H'][0].astype(float))
    return R
def endsof(k,R):
    z=np.load(OUT+k+'.npz');o={}
    for e,nm in((0,'empieza'),(-1,'termina')):
        G,H=z['G'][e].astype(float),z['H'][e].astype(float);b=[]
        for w,(g,h) in R.items():
            a=hipyaw(G[None])[0]-hipyaw(g[None])[0];M=Rz(np.array([a]))[0];A=M@g[1:];h1=(h[1:]-h[0])@M.T+H[0];b.append((float(np.degrees(Ro.from_matrix(tr(G[1:])@A).magnitude()).max()),float(np.linalg.norm(H[1:]-h1,axis=1).max()*1000),w,round(float(np.degrees((a+np.pi)%(2*np.pi)-np.pi)),2)))
        b=min(b);o[nm]=[b[2],round(b[0],4),round(b[1],3),'giro '+str(b[3])]
    return o
if __name__=='__main__':
    cl=sys.argv[1:] or sorted(os.path.basename(f)[:-4] for f in glob.glob(OUT+'Capsule*.npz'));fn=CR+'check.json';R=json.load(open(fn)) if os.path.exists(fn) else {};rf=refs()
    with Pool(2) as P:
        for k,o in P.imap(go,cl):
            R[k]={**endsof(k,rf),**o};print(k,json.dumps({a:b for a,b in R[k].items()},ensure_ascii=False,default=float).replace('"',''),flush=True)
            json.dump(R,open(fn,'w'),indent=1,ensure_ascii=False,default=float)
