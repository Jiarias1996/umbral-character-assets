"""sequences for the video of the three batches: body chains with their face track. seqter.py outdir"""
import sys;sys.path.insert(0,'/home/claude/scripts');_o=sys.argv[1];sys.argv=['x','x'];import seqtodo_lib as T;from arma import *;import json
C=json.load(open('/home/claude/work/M/ex/clips.json'))['clips'];FN=sorted({k for c in C.values() for k in c['formas']});n_=lambda c:len(next(iter(C[c]['formas'].values()))) if C[c]['formas'] else len(C[c]['ojos']['L'])
def samp(c,t):   # seconds since the clip began; loops wrap, the rest hold the last frame
    n=n_(c);i=t*60;loop=c in('Face_Neutral','Face_Alert','Face_Fear','Face_Pain','Face_Effort','Face_Dead','Blink_Auto');i=i%(n-1) if loop else min(max(i,0),n-1);a=int(i);b=min(a+1,n-1);u=i-a;q=C[c];w=np.array([(q['formas'][k][a]*(1-u)+q['formas'][k][b]*u) if k in q['formas'] else 0 for k in FN]);e=[np.array(q['ojos'][s][a])*(1-u)+np.array(q['ojos'][s][b])*u if q['ojos'] else np.zeros(2) for s in'LR'];return w,e
def track(n,parts):   # parts: (start_s, clip, offset_s, weight, fade_s)
    W=np.zeros((n,len(FN)));E=np.zeros((n,2,2))
    for f in range(n):
        t=f/120.;w=np.zeros(len(FN));e=np.zeros((2,2))
        for s,c,o,k,fd in parts:
            if t<s: break
            a,b=samp(c,t-s+o);u=1. if fd==0 else min(1,(t-s)/fd);u=u*u*(3-2*u);w=w*(1-u)+a*k*u;e=e*(1-u)+np.array(b)*k*u
        W[f]=w;E[f]=e
    return dict(fn=np.array(FN),fw=W,eyL=E[:,0],eyR=E[:,1])
def w(nm,parts,face): 
    T.w(nm,parts);d=dict(np.load(f'{_o}/{nm}.npz'));d.update(track(len(d['G']),face));np.savez(f'{_o}/{nm}.npz',**d)
T.setup(_o);N0=(0,'Face_Neutral',0,1,0)
L0=('Idle','Quieta',(734,764));hold=lambda k,tx,n:(k,tx,n)
w('g1',[L0,('Hit_Front','Golpe de frente'),('Hit_Left','Golpe de costado'),('Hit_Back','Golpe por la espalda'),('Stagger_Back','Golpe fuerte')],[N0,(.25,'Face_Pain_Hit',0,1,.06),(1.3,'Face_Pain_Hit',0,1,.06),(2.37,'Face_Pain_Hit',0,1,.06),(3.4,'Face_Startle',0,1,.05),(4.0,'Face_Pain',0,.8,.25),(5.0,'Face_Alert',0,1,.4)])
w('g2',[L0,('Knockdown_Back','La tiran de espaldas'),('GetUp_Back','Se levanta')],[N0,(.25,'Face_Startle',0,1,.06),(.72,'Face_Pain_Hit',0,1,.06),(1.5,'Face_Pain',0,1,.2),(2.4,'Face_Effort',0,1,.3),(4.8,'Face_Alert',0,1,.4)])
w('g3',[L0,('Death_Front','Muere hacia adelante'),('Down_Front_Idle','Muere hacia adelante',(0,1))]+[('Down_Front_Idle','Muere hacia adelante',(0,1))]*70,[N0,(.25,'Face_Pain_In',0,1,.08),(.5,'Face_Pain',0,1,.05),(1.35,'Face_Dead_In',0,1,.15),(2.5,'Face_Dead',0,1,.1)])
w('g4',[L0,('Death_Back','Muere hacia atrás')]+[('Death_Back','Muere hacia atrás',(239,240))]*70,[N0,(.25,'Face_Startle',0,1,.06),(.6,'Face_Pain',0,1,.15),(1.45,'Face_Dead_In',0,1,.15),(2.6,'Face_Dead',0,1,.1)])
F0=(0,'Face_Alert',0,1,0)
w('t1',[L0,('Scared_Enter','Se asusta'),('Scared_Idle','Asustada',(0,250))],[N0,(.25,'Face_Startle',0,1,.08),(.95,'Face_Fear',0,1,.3)])
w('t2',[L0,('Cower_Enter','Se acurruca'),('Cower_Idle','Acurrucada',(0,184)),('Cower_Exit','Se levanta')],[F0,(.25,'Face_Startle',0,1,.06),(.8,'Face_Fear',0,1,.2)])
w('t3',[('Scared_Walk_Start','Caminar con miedo'),('Scared_Walk','Caminar con miedo',(0,290))],[(0,'Face_Fear',0,1,0)]);w('t4',[('Scared_Run_Start','Correr escapando'),('Scared_Run','Correr escapando'),('Scared_Run','Correr escapando',(0,100))],[(0,'Face_Fear',2,1,0)])
w('t5',[('Injured_Walk','x'),('Injured_Walk','x',(0,156))],[(0,'Face_Pain',0,.8,0)]);w('t6',[('Limp_Run','x')]*3,[(0,'Face_Effort',0,1,0)]);w('t7',[('Idle_Look_Around','x')],[F0])
P=[(0,'Face_Neutral',.3,1,0),(1.6,'Eyes_Look_Left',.03,1,.1),(2.1,'Eyes_Look_Right',.03,1,.12),(2.6,'Eyes_Look_Up',.03,1,.1),(3.0,'Eyes_Look_Down',.03,1,.1),(3.4,'Face_Startle',0,1,.06),(3.95,'Face_Fear',0,1,.25),(6.0,'Face_Pain_Hit',0,1,.06),(6.6,'Face_Pain',0,1,.2),(8.2,'Face_Scream',0,1,.1),(9.2,'Face_Dead_In',0,1,.25),(10.3,'Face_Dead',0,1,.1)]
w('c1',[('Idle','x'),('Idle','x',(0,560))],P);d=dict(np.load(_o+'/c1.npz'));lb=[];TT=[(0,'Parpadeo'),(1.6,'Mirada'),(3.4,'Sobresalto'),(3.95,'Miedo'),(6.0,'Golpe'),(6.6,'Dolor'),(8.2,'Grito'),(9.2,'Muerta')]
d['lab']=np.array([[x for t,x in TT if f/120>=t][-1] for f in range(1324)]);np.savez(_o+'/c1.npz',**d)
w('c2',[('Shotgun_Aim_Walk','Esfuerzo al apuntar')],[(0,'Face_Effort',0,1,0)])
# hits on top of the aiming walk: additive layer, D = G_layer rest^-1 applied in local space
def add(nm,base,lay):
    d=dict(np.load(f'/home/claude/work/N/arm/{base}.npz'));a=np.load(f'/home/claude/work/M/capas/{lay}.npz');hu=set(map(str,a['huesos']));G=d['G'][:160].copy();H=d['H'][:160].copy();Rr=RR;loc=lambda X,i:X[i] if par[i]<0 else np.swapaxes(X[par[i]],-1,-2)@X[i]
    off=30;G2=G.copy();H2=H.copy()
    for f in range(160):
        k=f-off;k=k if 0<=k<len(a['G']) else None
        for i in range(len(N)):
            p=par[i];l=G[f,i] if p<0 else G[f,p].T@G[f,i]
            if k is not None and N[i] in hu: r0=RR[p].T@RR[i];la=a['G'][k,p].T@a['G'][k,i];l=l@(r0.T@la)
            if p>=0: G2[f,i]=G2[f,p]@l;H2[f,i]=H2[f,p]+G2[f,p]@(G[f,p].T@(H[f,i]-H[f,p]))
    Q=T.Q;Q.write(nm,G2,H2,np.zeros(160),[('Golpe mientras apunta')]*160);d=dict(np.load(f'{_o}/{nm}.npz'));d.update(track(160,[(0,'Face_Alert',0,1,0),(.25,'Face_Pain_Hit',0,1,.06)]));np.savez(f'{_o}/{nm}.npz',**d)
add('a1','Pistol_Aim_Walk','Add_Hit_Front');add('a2','Shotgun_Aim_Walk','Add_Hit_Left')
