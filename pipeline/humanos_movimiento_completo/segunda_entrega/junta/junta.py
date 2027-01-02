"""everything of batch 2 in one place: work/F/NN/{cmp,arm,capas}, newest first; joins.json per person; joins that are not exact are pinned on the clip that comes in (or goes out).  junta.py NN"""
import sys,os,glob,json,re;sys.path.insert(0,'/home/claude/scripts');import numpy as np
from v2_lib import *
n=sys.argv[1];W='/home/claude/work/';V=W+'V2/';O=f'{W}F/{n}/'
SRC={'cmp':([f'{W}M/cmp',f'{W}PK2'] if n=='01' else [f'{W}H/{n}/cmp'])+[f'{V}{p}/H/{n}/cmp' for p in('armas','heridos','muertes','estados','pelea')],'arm':([f'{W}N/arm'] if n=='01' else [f'{W}H/{n}/arm'])+[f'{V}armas/H/{n}/arm'],'capas':([f'{W}M/capas'] if n=='01' else [f'{W}H/{n}/capas'])+[f'{V}armas/H/{n}/capas']}
F={}
for k,L in SRC.items():
    os.makedirs(O+k,exist_ok=True)
    for f in glob.glob(O+k+'/*.npz'): os.remove(f)
    for d in L:
        for f in glob.glob(d+'/*.npz'): F[k,os.path.basename(f)[:-4]]=f
for (k,c),f in F.items(): os.symlink(f,f'{O}{k}/{c}.npz')
C={c for k,c in F if k!='capas'};P={c:f for (k,c),f in F.items() if k!='capas'};LN={}
sh=lambda c:LN.setdefault(c,np.load(P[c])['H'].shape[0])
J=[];ad=lambda a,x,b,y:J.append((a,x,b,y)) if a in C and b in C else None
q=json.load(open(W+'RS/puntos_de_salida.json'))['transiciones'];TR=[(x['desde'],x['salida_s'],x['a'],x['entrada_s']) for x in q if x['tipo']=='exacto'];fr=lambda s:-1 if s==-1 else int(round(s*120))
for p in('','Pistol_Low_','Pistol_Aim_','Shotgun_Low_','Shotgun_Aim_'):
    for a,x,b,y in TR: ad(p+a,fr(x),p+b,fr(y))
    for a,x,b,y in (('Idle',0,'Walk_Back_Start',0),('Walk_Back_Start',-1,'Walk_Back',0),('Walk_Back',0,'Walk_Back',-1),('Walk_Back',0,'Walk_Back_Stop',0),('Walk_Back_Stop',-1,'Idle',0),('Idle',0,'Idle',-1)): ad(p+a,x,p+b,y)
for k in sorted(C):
    for s in('_Fire_Pump','_Fire','_Reload','_Load','_Pump'):
        if k.endswith(s):
            b=k[:-len(s)];b=b if b in C else b+'_Idle';ad(b,0,k,0);ad(k,-1,b,0);break
    if k.endswith(('_Raise','_Lower')): w=k.split('_')[0];l,a=w+'_Low_Idle',w+'_Aim_Idle';x,y=(l,a) if 'Raise' in k else (a,l);ad(x,0,k,0);ad(k,-1,y,0)
    if k.startswith('Idle_Gesture'): ad('Idle',0,k,0);ad(k,-1,'Idle',0)
e=json.load(open(V+'estados/empalmes.json'));KP={k:v for k,v in e['cuadros_de_salida'][n].items() if v}
for L in(json.load(open(V+'heridos/empalmes.json')),json.load(open(V+'muertes/empalmes.json')),e['empalmes']):
    for x in L: v=x['fin_cuadro'];v=v[n] if isinstance(v,dict) else v;ad(x['de'],v,x['a'],x['cuadro'])
ad('Pistol_Low_Idle',0,'Pistol_Injured_Idle',0) if 0 else None
ad('Pistol_Injured_Idle',0,'Pistol_Injured_Walk_Start',0);ad('Pistol_Injured_Walk_Start',-1,'Pistol_Injured_Walk',0);ad('Pistol_Injured_Walk',0,'Pistol_Injured_Walk',-1);ad('Pistol_Injured_Walk',0,'Pistol_Injured_Walk_Stop',0);ad('Pistol_Injured_Walk_Stop',-1,'Pistol_Injured_Idle',0);ad('Pistol_Injured_Idle',0,'Pistol_Injured_Idle',-1)
for G_ in('Fight','Knife'):
    I_=G_+'_Idle';ad('Idle',0,G_+'_Enter',0);ad(G_+'_Enter',-1,I_,0);ad(I_,0,G_+'_Exit',0);ad(G_+'_Exit',-1,'Idle',0);ad(I_,0,I_,-1)
    ev=json.load(open('/mnt/project-files/umbral-piloto/combate_y_capsula/eventos.json'))['punos_y_patadas' if G_=='Fight' else 'cuchillo']
    for c,v in ev.items():
        if not isinstance(v,dict) or 'segundos' not in v or c.endswith(('_Enter','_Exit','_Idle')): continue
        ad('Idle' if v['entra'].startswith('Idle') else I_,0,c,0);ad(c,-1,'Idle' if v['sale'].startswith('Idle') else I_,0)
J=sorted(set((a,-1 if x==sh(a)-1 and x>0 else x,b,-1 if y==sh(b)-1 and y>0 else y) for a,x,b,y in J));J=[j for j in J if j[1]<sh(j[0]) and j[3]<sh(j[2])]
B=body(n);D={}
def get(c):
    if c not in D: d=np.load(P[c]);g=d['G'].astype(float);D[c]=[Ro.from_matrix(g.reshape(-1,3,3)).as_matrix().reshape(g.shape) if ('cmp',c) in F else g,d['H'],False]
    return D[c]
def err(a,x,b,y):
    (g,h),(g2,h2)=rel(get(a)[0],get(a)[1],x),rel(get(b)[0],get(b)[1],y);return np.linalg.norm(h-h2,axis=1).max()*1000,np.degrees(np.linalg.norm((g[1:]-g2[1:]).reshape(len(g)-1,-1),axis=1)/2**.5).max()
HUB=lambda c:c.endswith('Idle') or c in('Walk','Run') or re.search('(Low|Aim)_(Walk|Run)$',c) is not None
def pin(c,f,ref,rf,k=14):   # clip c takes, at its end f (0 or -1), the pose of ref at rf
    G,H,_=get(c);G=G.astype(float);H=H.astype(float);L=loc(B,G);Of=off(B,G,H);Gr,Hr,_=get(ref);Lr=loc(B,Gr[[rf]].astype(float))[0];Or=off(B,Gr[[rf]].astype(float),Hr[[rf]].astype(float))[0];Lr[0]=L[f,0];m=len(G);t=np.arange(m) if f==0 else np.arange(m)[::-1];w=np.clip(1-t/min(k,m//2),0,1);w=w*w*(3-2*w);dv=Ro.from_matrix(tr(L[f])@Lr).as_rotvec();L=L@Ro.from_rotvec((w[:,None,None]*dv).reshape(-1,3)).as_matrix().reshape(L.shape);Of=Of+w[:,None,None]*(Or-Of[f]);G2,H2=glo(B,L,Of,H[:,0]);D[c]=[G2,H2,True]
R=[];bad=0
for it in range(3):
    w=(0,0,'')
    for a,x,b,y in J:
        e1,e2=err(a,x,b,y);w=max(w,(round(float(e1),3),round(float(e2),3),f'{a}@{x}>{b}@{y}'))
        if it<2 and (e1>.05 or e2>.03):
            R.append((round(float(e1),2),round(float(e2),2),a,x,b,y))
            if y in(0,-1) and not HUB(b): pin(b,y,a,x)
            elif x in(0,-1) and not HUB(a): pin(a,x,b,y)
            elif y in(0,-1): pin(b,y,a,x)
            else: bad+=1
    if it==0: w0=w
    w1=w
for c,(G,H,ch) in D.items():
    if ch: d=dict(np.load(P[c]));d['G'],d['H']=G.astype(np.float32),H;k='arm' if ('arm',c) in F else 'cmp';p=f'{O}{k}/{c}.npz';os.remove(p);np.savez(p,**d)
json.dump(dict(J=J,KP=KP),open(O+'joins.json','w'));R.sort(reverse=True);print(n,'cmp',sum(k=='cmp' for k,c in F),'arm',sum(k=='arm' for k,c in F),'capas',sum(k=='capas' for k,c in F),'empalmes',len(J),'antes',w0,'ahora',w,'fijados',len(R),R[:14],flush=True)
