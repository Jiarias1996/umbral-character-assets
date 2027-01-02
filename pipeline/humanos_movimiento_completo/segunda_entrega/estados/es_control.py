"""control de todo lo entregado en los 14: uniones, cierre de bucles, tirones de un cuadro, pies, piso.  es_control.py [NN,..]"""
import sys,os,json,glob;sys.path.insert(0,'/home/claude/work/V2/estados/scr');sys.path.insert(0,'/home/claude/scripts')
import numpy as np;from scipy.spatial.transform import Rotation as Ro;from scipy.ndimage import maximum_filter1d as mf
import es_mano as M
O='/home/claude/work/V2/estados/H/';NNS=[f'{i:02d}' for i in range(1,15)]
def f_(nn,c):
    p=f'{O}{nn}/cmp/{c}.npz'
    if os.path.exists(p): return p
    for q in(f'/home/claude/work/H/{nn}/cmp/{c}.npz' if nn!='01' else '',f'/home/claude/work/M/cmp/{c}.npz' if nn=='01' else ''):
        if q and os.path.exists(q): return q
_c={}
def ld(nn,c):
    if (nn,c) not in _c: p=f_(nn,c);_c[nn,c]=dict(np.load(p)) if p else None
    return _c[nn,c]
def rel(d,f):
    G,H=d['G'][f].astype(float),d['H'][f].astype(float);R0=Ro.from_matrix(G[0]);q=R0.inv();return q.apply(H-H[0]),q*Ro.from_matrix(G)
def une(nn,a,fa,b,fb):
    x,y=ld(nn,a),ld(nn,b)
    if x is None or y is None: return None
    (p,r),(q,s)=rel(x,fa),rel(y,fb);return float(np.linalg.norm(p-q,axis=1).max()*1000),float(np.degrees((r.inv()*s).magnitude()).max())
def lista(nn):
    E=[('Idle',-1,'Idle',0),('Idle',0,'Walk_Start',0),('Walk_Stop',-1,'Idle',0)]
    for z in'ABC': E+=[('Idle',0,'Idle_Gesture_'+z,0),('Idle_Gesture_'+z,-1,'Idle',0)]
    E+=[('Idle',0,'Idle_Look_Around',0),('Idle_Look_Around',-1,'Idle',0)]
    for a,b,c in(('Scared_Enter','Scared_Idle','Scared_Exit'),('Idle_Alert_Enter','Idle_Alert','Idle_Alert_Exit'),('Cower_Enter','Cower_Idle','Cower_Exit')):
        x=ld(nn,c);sa=int(x['sale_de']) if 'sale_de' in x else {'Scared_Exit':275,'Idle_Alert_Exit':0,'Cower_Exit':184}[c];E+=[('Idle',0,a,0),(a,-1,b,0),(b,-1,b,0),(b,sa,c,0),(c,-1,'Idle',0)]
    for w in('Scared_Walk','Scared_Run'): E+=[('Idle',0,w+'_Start',0),(w+'_Start',-1,w,0),(w,-1,w,0),(w,0,w+'_Stop',0),(w+'_Stop',-1,'Idle',0)]
    return E
if __name__=='__main__':
    nns=sys.argv[1].split(',') if len(sys.argv)>1 else NNS;tot=[]
    for nn in nns:
        C=M.Cuerpo(nn);I=C.I;w=[];
        for a,fa,b,fb in lista(nn):
            e=une(nn,a,fa,b,fb)
            if e is None: print(nn,'FALTA',a,b);continue
            tot.append((e[0],e[1],nn,a,fa,b));
            if e[0]>.5 or e[1]>.05: print(nn,'UNION',a,fa,b,np.round(e,3))
        # the seam of Idle equals today's
        old=np.load(f'/home/claude/work/H/{nn}/cmp/Idle.npz' if nn!='01' else '/home/claude/work/M/cmp/Idle.npz');d=ld(nn,'Idle');print(nn,'Idle contra el de hoy mm',round(float(np.abs(d['H'][0]-old['H'][0]).max()*1000),4),round(float(np.abs(d['H'][-1]-old['H'][0]).max()*1000),4),end=' | ')
        for p in sorted(glob.glob(f'{O}{nn}/cmp/*.npz')):
            c=os.path.basename(p)[:-4];d=ld(nn,c);H=d['H'].astype(float);K=H-H[:,1:2];a=np.linalg.norm(np.diff(K,2,axis=0),axis=2)*14400;base_=mf(np.minimum(a,np.percentile(a,97,axis=0)),15,axis=0);j=[I[x] for x in('LeftHand','RightHand','LeftLowerArm','RightLowerArm','LeftLowerLeg','RightLowerLeg','Head','UpperChest','LeftFoot','RightFoot')];m=a[:,j].max(0);k=int(m.argmax());ah=np.linalg.norm(np.diff(H[:,1],2,axis=0),axis=1).max()*14400
            sl=0.
            for F in('Left','Right'):
                t=H[:,I[F+'Toes']];v=np.linalg.norm(np.diff(t[:,:2],axis=0),axis=1)*120;low=t[1:,2]<t[:,2].min()+.006;q=low&(v<.25);sl=max(sl,float(v[q].max()) if q.any() else 0)
            if m[k]>130 or ah>60: w.append(f'{c}:{C.N[j[k]]}@{int(a[:,j[k]].argmax())}={m[k]:.0f}/cad{ah:.0f}')
        print('tirones',w,flush=True)
    tot.sort(reverse=True);print('uniones',len(tot),'peor mm',tot[0]);print('peor grados',max(tot,key=lambda x:x[1]))
