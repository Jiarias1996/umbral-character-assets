"""the 26 facial clips of humano 01 on another face: same names, same lengths; only the amounts change with the character (table AM).  hf_clips.py NN"""
import numpy as np,json,os,sys
n_=sys.argv[1];W_=f'/home/claude/work/H/{n_}/ex/';FPS=60;ss=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1))
NM=[str(x) for x in np.load(W_+'face.npz')['names']]
LR=lambda n,l,r=None:{n+'_L':l,n+'_R':l if r is None else r}
POSE={
 'Neutral':{},
 'Alert':{**LR('Eye_Wide',.50,.45),**LR('Brow_OuterUp',.22,.15),'Brow_InnerUp':.30,**LR('Brow_Down',.18),'Lips_Part':.38,'Jaw_Open':.05,'Nostril_Flare':.35},
 'Fear':{'Brow_InnerUp':.95,**LR('Brow_Down',.42,.50),**LR('Brow_OuterUp',.12,.05),**LR('Eye_Wide',.95,.88),**LR('Cheek_Raise',.10),'Jaw_Open':.26,**LR('Mouth_Stretch',.80,.68),**LR('Mouth_Frown',.35,.28),'Lips_Part':.25,'Lower_Lip_Down':.35,'Nostril_Flare':.8},
 'Pain':{**LR('Brow_Down',1.20,1.10),'Brow_InnerUp':.42,**LR('Squint',1.10,1.20),**LR('Cheek_Raise',1.10,1.20),**LR('Nose_Sneer',.85,1.05),'Upper_Lip_Raise':.60,**LR('Mouth_Stretch',.80,1.10),'Lower_Lip_Down':.60,'Jaw_Open':.13,'Nostril_Flare':.6,'Chin_Raise':.15},
 'Effort':{**LR('Brow_Down',.70,.75),**LR('Squint',.50,.55),**LR('Cheek_Raise',.35),**LR('Nose_Sneer',.25,.3),'Lips_Press':.85,**LR('Mouth_Stretch',.25,.3),**LR('Mouth_Frown',.25),'Chin_Raise':.45,'Nostril_Flare':.7},
 'Scream':{'Brow_InnerUp':.85,**LR('Brow_Down',.55,.60),**LR('Eye_Wide',.75,.70),**LR('Cheek_Raise',.45),**LR('Nose_Sneer',.25),'Jaw_Open':.92,**LR('Mouth_Stretch',.75,.70),'Upper_Lip_Raise':.45,'Lower_Lip_Down':.55,'Nostril_Flare':.8},
 'Dead':{**LR('Blink',.40,.50),'Brow_InnerUp':.10,'Jaw_Open':.22,'Lips_Part':.30,**LR('Mouth_Frown',.12,.2)}}
# personality, light: exp = size of the expressions, boca = of the mouth on top, vida = small life, par = length of the blinks, lids = heavier lids, gaz = size of the looks
AM={'02':{},'03':dict(exp=1.10,vida=1.25,gaz=1.15),'04':dict(exp=.95,par=1.08,lids=.06),'05':dict(exp=.92,boca=.92,par=1.10,lids=.08),'06':dict(exp=.88,vida=.8,par=1.12,gaz=.85),'07':dict(exp=1.04,vida=1.1),'08':{},'09':dict(exp=1.02,par=1.05),
    '10':dict(exp=.74,vida=.6,par=1.05,gaz=.7),'11':dict(exp=.94,vida=.95),'12':dict(exp=.86,boca=.92,vida=.8,par=1.32,lids=.16,gaz=.8),'13':dict(exp=1.14,vida=1.4,par=.92,gaz=1.25),'14':dict(exp=.98,vida=1.1)}
A_={**dict(exp=1.,boca=1.,vida=1.,par=1.,lids=0.,gaz=1.),**AM.get(n_,{})};SD=int(n_)*100
for _n,_v in POSE.items():
    if _n in('Neutral','Dead'): continue
    for _k in _v: _v[_k]*=(A_['exp']**(.6 if _n=='Scream' else 1))*(A_['boca'] if _k.startswith(('Jaw','Mouth','Lips','Lower','Upper')) else 1)
for _n in('Neutral','Alert','Effort'): POSE[_n]['Lids_Down']=A_['lids']
for _v in POSE.values():
    for _k in _v: _v[_k]/=1.3 if _k.startswith(('Brow_Down','Squint','Cheek_Raise','Nose_Sneer','Mouth_Stretch')) else 1.
GAZE={'Dead':{'L':(3.5,-5.),'R':(-1.5,-4.)}}       # yaw + = to her left, pitch + = down
T=lambda s:np.arange(round(s*FPS)+1)/FPS
def group(n):   # order in which the face moves: brows, eyes, nose and cheeks, mouth
    return 0. if n.startswith('Brow') else .035 if n.startswith(('Eye','Squint','Blink','Lids')) else .07 if n.startswith(('Cheek','Nose','Nostril')) else .11
def blink(t,t0,c=.10,h=.035,o=.22,a=1.,par=None):
    c,h,o=(x*(A_['par'] if par is None else par) for x in(c,h,o));u=t-t0;return a*np.where(u<c,ss(u/c)**1.15,np.where(u<c+h,1,1-ss((u-c-h)/o)**.8))*((u>0)&(u<c+h+o))
def noise(t,P,seed,lo=1,hi=9,n=6):
    """periodic in P, mean 0, about +-1"""
    g=np.random.default_rng(seed);f=g.choice(np.arange(lo,hi+1),min(n,hi-lo+1),replace=False);return sum(np.sin(2*np.pi*(k*t/P)+g.uniform(0,6.283))/k**.5 for k in f)/sum(1/k**.5 for k in f)**1.*1.6
def steps(t,P,ev):
    """gaze: list of (time, yaw, pitch); saccades of 20 to 60 ms and a slow drift; periodic"""
    ev=sorted(ev);yw=np.full(t.shape,float(ev[-1][1]));pt=np.full(t.shape,float(ev[-1][2]));a=ev[-1]
    for e in ev: d=.022+.0022*np.hypot(e[1]-a[1],e[2]-a[2]);k=ss((t-e[0])/d);yw+=(e[1]-a[1])*k;pt+=(e[2]-a[2])*k;a=e
    return yw,pt
def loop(nm,P,t,bl,gz,br=None,quiver=0,sd=0,life=.05):
    """the held expression: small life on top of the pose. t can go negative (it is periodic)"""
    life=life*A_["vida"];sd=sd+SD;gz=[(a,b*A_["gaz"],c*A_["gaz"]) for a,b,c in gz];t=np.mod(t+(SD*.0093 if nm=="Neutral" else 0)+1e-9,P);w={k:np.full(t.shape,float(POSE[nm].get(k,0))) for k in NM}
    for i,k in enumerate(NM):
        if w[k][0]>0: w[k]*=1+life*1.6*noise(t,P,sd+i//2*2+7,1,max(2,round(P*.8)),5)
    r=noise(t,P,sd+91,1,max(2,round(P*.7)),5);w['Brow_InnerUp']+=life*.5*(1+r);[w.__setitem__('Squint_'+e,w['Squint_'+e]+life*.35*(1+noise(t,P,sd+92,1,round(P),5))) for e in'LR' if nm in('Neutral','Alert','Effort')]
    if br:   # breaths per loop, jaw, lips, nostrils
        n,j,l,nn=br;ph=np.mod(t*n/P,1);b=np.where(ph<.4,.5-.5*np.cos(np.pi*ph/.4),.5+.5*np.cos(np.pi*(ph-.4)/.6));w['Jaw_Open']+=j*(b-.4);w['Lips_Part']+=l*(b-.3);w['Nostril_Flare']+=nn*(np.sin(np.pi*ph/.4)*(ph<.4)-.2)
    if quiver:
        e=np.clip(noise(t,P,sd+55,1,3,3),0,1);q=np.sin(2*np.pi*round(8.5*P)*t/P)*e;w['Chin_Raise']+=quiver*(.5+.5*q)*e;w['Lower_Lip_Down']+=quiver*.6*q;w['Mouth_Frown_L']+=quiver*.3*q
    y,p=steps(t,P,gz);y=y+.25*noise(t,P,sd+71,2,20,8);p=p+.2*noise(t,P,sd+72,2,20,8);B=sum((blink(t,*b) if isinstance(b,tuple) else blink(t,b)) for b in bl) if bl else 0*t
    return w,y,p,np.asarray(B)
def lids(w,y,p,B):
    """lids follow the gaze; in a blink the lids leave the squint or the wide position, and the brow helps a little"""
    w={k:v.copy() for k,v in w.items()};w['Lids_Down']+=np.clip(p/25,0,1);w['Lids_Up']+=np.clip(-p/20,0,1);B=np.clip(B,0,1)
    for k in('Eye_Wide_L','Eye_Wide_R','Squint_L','Squint_R','Lids_Down','Lids_Up'): w[k]*=1-B
    for e in'LR': w['Cheek_Raise_'+e]*=1-.0*B;w['Blink_'+e]=np.maximum(w['Blink_'+e],B);w['Brow_Down_'+e]+=.06*B
    return {k:np.clip(v,0,1) for k,v in w.items()}
_d=np.load(W_+'face.npz');_b=np.load(W_+'build.npz');_g=_b['TG'];_p=_d['part'][:len(_g)];_D={n:_d['DP'][i][:,2]*1000 for i,n in enumerate(NM)};RIM={}
for _e,_c in(('L',1),('R',2)):
    _r=np.where((_p==_c)&(_g[:,1]<1e-6)&(_g[:,4]==0))[0];_r=_r[np.argsort(_g[_r,5])];_h=len(_r)//2;_u,_l=_r[1:_h],_r[_h+1:][::-1];_o=_b['V'][_u,2]-_b['V'][_l,2];_k=_o>1.;RIM[_e]=(_o[_k],{n:(_D[n][_u]-_D[n][_l])[_k] for n in NM})
def meet(w):
    """the lids meet and stop: if squint, cheek and blink together would make them cross, the blink gives way, then the squint"""
    for e in'LR':
        o,D=RIM[e]
        for k in('Blink_'+e,'Squint_'+e):
            g=o[None]+sum(w[n][:,None]*D[n][None] for n in NM if n!=k);w[k]=np.minimum(w[k],np.clip(((g+(.5 if k[0]=='B' else .1))/-D[k][None]).min(1),0,None))
    return w
OUT={}
def put(name,t,w,eL,eR,lp,nota):
    w=meet({k:np.array(v,float) for k,v in w.items()});u={k:[round(float(x),4) for x in v] for k,v in w.items() if np.abs(v).max()>1e-4};OUT[name]=dict(dur=round(float(t[-1]),4),loop=lp,nota=nota,tiempos_s=[round(float(x),5) for x in t],formas=u,ojos={'L':np.round(np.stack(eL,1),3).tolist(),'R':np.round(np.stack(eR,1),3).tolist()} if max(np.abs(eL).max(),np.abs(eR).max())>1e-3 else None)
def fam(nm,P,tin,tout,sp,nota,**k):
    """In, loop and Out from the same curves, so the joins have no step in place or speed"""
    gz=k['gz'];f=lambda t:loop(nm,P,t,k.get('bl',[]),gz,k.get('br'),k.get('quiver',0),k.get('sd',0),k.get('life',.05));G=GAZE.get(nm)
    def go(t,env,ey):
        w,y,p,B=f(t);w={a:v*env(a) for a,v in w.items()};y=y*ey;p=p*ey;B=B*(ey>.999);eL,eR=((y,p),(y,p)) if G is None else ((y+G['L'][0]*ey,p+G['L'][1]*ey),(y+G['R'][0]*ey,p+G['R'][1]*ey));return lids(w,y,p,B) if G is None else {a:np.clip(v,0,1) for a,v in w.items()},eL,eR
    t=T(P);w,a,b=go(t,lambda n:1.,np.ones(len(t)));put('Face_'+nm,t,w,a,b,True,nota)
    if tin:
        t=T(tin);ln=tin-.11*sp-.02
        def env(n,t=t):   # quick, a little past the pose, then settles
            u=np.clip((t-group(n)*sp)/ln,0,1);e=ss(np.clip(u/.62,0,1))*(1+.10*np.sin(np.pi*np.clip((u-.45)/.55,0,1))**2);return np.where(u>=1,1,e)
        w,a,b=go(t-tin,env,ss((t-.02)/.09));put(f'Face_{nm}_In',t,w,a,b,False,'de la cara neutra a la expresión')
    if tout:
        t=T(tout);d=max(tout-.25,.3)
        def env(n,t=t): s=(.11-group(n))*1.6;return 1-ss((t-s)/(tout-.02-.18) if d>0 else 1)
        w,a,b=go(t,env,1-ss((t-.25*tout)/.08));put(f'Face_{nm}_Out',t,w,a,b,False,'de la expresión a la cara neutra')
Z={k:None for k in NM}
def raw(name,t,w,nota,lp=False,e=None):
    o={k:np.zeros(len(t)) for k in NM};o.update(w);z=np.zeros(len(t));e=e or ((z,z),(z,z));put(name,t,{k:np.clip(v,0,1) for k,v in o.items()},*e,lp,nota)
# --- blinks
def bl2(B): return {'Blink_L':B,'Blink_R':B,'Brow_Down_L':.06*B,'Brow_Down_R':.06*B}
_p1=min(A_['par'],1.1);t=T(.40);raw('Blink',t,bl2(blink(t,.0,par=_p1)),'un parpadeo: cierra en 0,1 s y abre en 0,22 s')
t=T(.80);raw('Blink_Double',t,bl2(np.maximum(blink(t,0.,o=.16,par=_p1),blink(t,.33,o=.24,par=_p1))),'dos seguidos')
t=T(20.);t_=np.mod(t+SD*.0161+1e-9,20.);BA=[1.35,4.6,(7.05,.09,.03,.17),7.42,11.9,14.1,(18.2,.12,.05,.27)];raw('Blink_Auto',t,bl2(np.max([blink(t_,*(b if isinstance(b,tuple) else (b,))) for b in BA],0)),'parpadeo solo, con ritmo desparejo',True)
# --- gaze poses
for n,y,p in(('Center',0,0),('Left',32,0),('Right',-32,0),('Up',0,-22),('Down',0,26)):
    t=T(.1);o=np.ones(len(t));w={'Lids_Down':o*max(p,0)/25,'Lids_Up':o*max(-p,0)/20}
    if y: w.update(Eye_Wide_L=o*.0)
    raw('Eyes_Look_'+n,t,w,'pose para mezclar en un plano de dos ejes',True,((o*y,o*p),(o*y,o*p)))
# --- expressions
fam('Neutral',12.,0,0,1,'cara quieta con vida: parpadeos, mirada y respiración chica',bl=[1.9,(6.1,.09,.03,.17),6.47,10.2],gz=[(0.9,-3,1),(3.2,2.,0),(5.2,0,0),(6.15,4,1.5),(8.8,-1,0),(10.25,0,0)],br=(3,0,.05,.10),sd=10,life=.03)
fam('Alert',10.,.50,.80,1,'atenta: ojos abiertos, mirada que busca',bl=[3.05,8.1],gz=[(.8,-14,0),(1.9,-18,2),(3.1,4,0),(4.6,16,-1),(5.9,20,1),(7.0,3,0),(8.15,0,0)],br=(4,.03,.16,.35),sd=20,life=.045)
fam('Fear',8.,.45,1.20,1,'miedo: respira corto por la boca, le tiembla el mentón, la mirada salta',bl=[(2.3,.08,.03,.16),(2.62,.08,.03,.18),6.4],gz=[(.7,-9,2),(1.25,-12,0),(2.35,3,0),(3.3,10,3),(3.9,7,0),(5.0,-2,-1),(5.6,-7,1),(6.45,0,0)],br=(5,.14,.20,.5),quiver=.35,sd=30,life=.05)
fam('Pain',5.,.25,1.00,.55,'dolor: aprieta los ojos y muestra los dientes',bl=[(1.1,.12,.35,.30),(3.3,.10,.10,.25)],gz=[(.6,3,8),(2.0,-4,10),(3.35,0,6)],br=(2,.10,.05,.35),quiver=.12,sd=40,life=.07)
fam('Effort',4.,.30,.50,.6,'esfuerzo: labios apretados, ceño',bl=[2.4],gz=[(.5,1,2),(2.45,0,0)],br=(2,0,0,.5),sd=50,life=.07)
fam('Dead',2.,1.20,0,1.6,'muerta: fija, párpados a medio cerrar, mandíbula floja',gz=[(0,0,0)],life=0.,sd=60)
for k in('Face_Dead',):   # nothing moves at all
    q=OUT[k]
    for s in q['formas']: q['formas'][s]=[q['formas'][s][0]]*len(q['tiempos_s'])
    q['ojos']={s:[list(GAZE['Dead'][s])]*len(q['tiempos_s']) for s in'LR'}
q=OUT['Face_Dead_In'];
for s in'LR': q['ojos'][s][-1]=list(GAZE['Dead'][s])
# --- one shots that come and go by themselves
def shot(name,nm,dur,at,hold,back,nota,bk=(),sp=.5,gz=(0,0),k=1.):
    t=T(dur);w={}
    for n in NM:
        v=POSE[nm].get(n,0)*k;d=group(n)*sp;u=t-d;w[n]=v*ss(u/at)*(1+.08*np.exp(-((u-at)/.05)**2))*(1-ss((u-at-hold*(1 if d<.03 else .8))/(back*(1.15 if d<.03 else 1))))
    g=ss(t/.05)*(1-ss((t-at-hold)/.1));y,p=g*gz[0],g*gz[1];B=np.max([blink(t,*b,par=min(A_['par'],1.15)) for b in bk],0) if bk else 0*t;w=lids(w,y,p,B);raw(name,t,w,nota,False,((y,p),(y,p)))
shot('Face_Pain_Hit','Pain',.90,.07,.16,.50,'golpe: cierra los ojos y hace la mueca, vuelve sola',bk=[(.0,.07,.12,.30)],gz=(0,6))
shot('Face_Startle','Alert',1.10,.09,.30,.55,'sobresalto: parpadea y abre los ojos de golpe',bk=[(.0,.07,.02,.10)],k=1.9)
shot('Face_Scream','Scream',1.70,.16,.75,.60,'grito: boca abierta, vuelve sola',sp=.5)
if __name__=='__main__':
    json.dump(dict(fps=FPS,formas=NM,clips=OUT),open(W_+'clips.json','w'),separators=(',',':'));jm=0
    for k,q in OUT.items():
        a=np.array(list(q['formas'].values())) if q['formas'] else np.zeros((1,2));d=np.abs(np.diff(a,axis=1)).max();j=np.abs(a[:,0]-a[:,-1]).max() if q['loop'] else 0;print(f"{k:18s} {q['dur']:6.2f} s {'loop' if q['loop'] else '    '} formas {len(q['formas']):2d} paso max {d:.3f} cierre {j:.4f}")
    for n in('Alert','Fear','Pain','Effort','Dead'):
        A=OUT['Face_'+n];g=lambda q,k,i:q['formas'].get(k,[0]*len(q['tiempos_s']))[i];I=OUT[f'Face_{n}_In'];print(n,'empalme entrada',max(abs(g(I,k,-1)-g(A,k,0)) for k in NM),'salida',max(abs(g(OUT[f'Face_{n}_Out'],k,0)-g(A,k,-1)) for k in NM) if f'Face_{n}_Out' in OUT else '-','fin',max(abs(g(OUT[f'Face_{n}_Out'],k,-1)) for k in NM) if f'Face_{n}_Out' in OUT else '-')
