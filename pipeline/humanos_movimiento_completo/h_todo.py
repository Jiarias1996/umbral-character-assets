"""all the unarmed clips of one human + measurements.   h_todo.py NN [regex]   -> H/NN/cmp, H/NN/medidas.json"""
import sys,os,glob,re,json;sys.path.insert(0,'/home/claude/scripts')
from h_rt import *;import h_estilos
from h_tempo import KP,base as tbase
n=sys.argv[1];rx_=sys.argv[2] if len(sys.argv)>2 else '.';T=target(n);S=base();O=f'{HW}{n}/cmp';os.makedirs(O,exist_ok=True);st=h_estilos.E.get(n,{});R={}
SEL=np.random.default_rng(3).choice(len(T.P),2000,replace=False)
def shinfield(B):
    B.shin={};B.lp={}
    for k,F in FULL.items():
        i=B.I[F+'LowerLeg'];q=B.g(F+'LowerLeg',F+'KneeHelper')>.5;L=(B.P[q]-B.RH[i])@B.RR[i];B.shin[k]=B.field(np.arctan2(L[:,0],L[:,2]),L[:,1],np.hypot(L[:,0],L[:,2]),.02,B.LS[k]-.02);q=np.where((B.g(F+'LowerLeg',F+'KneeHelper',F+'Foot',F+'Toes')>.8)|((B.g(F+'UpperLeg')>.9)&(B.P[:,2]<B.RH[i][2]+.18)))[0];B.lp[k]=np.random.default_rng(4).choice(q,500,replace=False)
def skin(B,G,H,ix):
    o=0;P,W=B.P[ix],B.PW[ix]
    for i in range(len(B.N)):
        w=W[:,i]
        if w.max()<1e-3: continue
        o=o+(np.einsum('nab,vb->nva',G[:,i]@B.RR[i].T,P-B.RH[i])+H[:,i][:,None])*w[None,:,None]
    return o
def legleg(B,G,H):
    g=[]
    for k,o in(('L','R'),('R','L')):
        p=skin(B,G,H,B.lp[k]);F=FULL[o]
        for bn,fl,a,b in(('UpperLeg',B.thigh[o],-.06,B.LT[o]),('LowerLeg',B.shin[o],.02,B.LS[o]-.02)):
            i=B.I[F+bn];l=np.einsum('ncb,nmc->nmb',G[:,i],p-H[:,i][:,None]);r=np.hypot(l[...,0],l[...,2]);lo=.10 if bn=='UpperLeg' else a;ins=(l[...,1]>lo)&(l[...,1]<b);g.append(np.where(ins,r-bil(fl,np.arctan2(l[...,0],l[...,2])/(2*np.pi)*NT,(l[...,1]-a)/(b-a)*(NZ-1)),1.).min(1))
    return np.min(g,0)
MED=bool(os.environ.get('MED'))   # without MED: only makes the clips; with MED=1: measures the ones already made
if MED: shinfield(T);shinfield(S)
fs=sorted(glob.glob('/home/claude/work/M/cmp/*.npz')+glob.glob('/home/claude/work/PK/*.npz'))
for f in fs:
    c=os.path.basename(f)[:-4]
    if not re.match(rx_,c): continue
    d=np.load(f);d={k:d[k] for k in d.files};d['keys']=KP.get(tbase(c),());(G,H,i)=retarget(d,T,st) if not MED else (lambda z:(z['G'].astype(float),z['H'].astype(float),{'alcance':{'x':0.}}))(np.load(f'{O}/{c}.npz'));o={k:v for k,v in d.items() if k in('fps','yaw','turn','huesos')};k_=st.get('stride',1.)*T.leg/S.leg
    TV=(np.array(d['TV'],float) if 'TV' in d else np.array([0,-float(d['travel']),0]))*k_;_=None if MED else np.savez(f'{O}/{c}.npz',names=T.N,G=G.astype(np.float32),H=H,TV=TV,travel=float(d['travel'])*k_,**o)
    if not MED: continue
    Gs,Hs=d['G'].astype(float),d['H'].astype(float);m={'n':len(G)};q=slice(None,None,4)
    sl=[];
    for k,F in FULL.items():
        cs=S.clear(k,Gs,Hs);b0,b1=Hs[:,S.I[F+'Toes']],H[:,T.I[F+'Toes']];v0=np.linalg.norm(np.diff(b0[:,:2],axis=0),axis=1)*120;v1=np.linalg.norm(np.diff(b1[:,:2],axis=0),axis=1)*120;p=(cs[:-1]<.004)&(v0<.03);sl.append(float((v1-v0*1.1)[p].max()) if p.any() else 0.)
    m['desliza_cm_s']=round(max(sl)*100,1)
    P=skin(T,G[q],H[q],SEL);Ps=skin(S,Gs[q],Hs[q],SEL);m['piso_mm']=[round(float(x[:,:,2].min()*1000),1) for x in(Ps,P)]
    low=Hs[q][:,S.I['Hips'],2]<.35
    if low.any():
        for nm,bs in(('cabeza',('Head',)),('pecho',('Chest','UpperChest','LeftShoulder','RightShoulder')),('cadera',('Hips','Spine')),('muslo',('LeftUpperLeg','RightUpperLeg'))):
            a=S.PW[SEL][:,[S.I[x] for x in bs]].sum(1)>.6;b=T.PW[SEL][:,[T.I[x] for x in bs]].sum(1)>.6;m['bajo_'+nm]=[[round(float(v*1000)) for v in np.percentile(x[low][:,y,2].min(1),[0,50])] for x,y in((Ps,a),(P,b))]
    A=lambda h,I_,b:float(np.linalg.norm(np.diff(h[:,I_[b]],2,axis=0),axis=1).max()*14400) if len(h)>3 else 0.
    m['acel']={b:(round(A(Hs,S.I,b)),round(A(H,T.I,b))) for b in('LeftHand','RightHand','LeftLowerArm','RightLowerArm','LeftLowerLeg','RightLowerLeg','Hips','Head')}
    ga=[]
    for k,F in FULL.items():
        r=[]
        for B,g,h in((S,Gs[q],Hs[q]),(T,G[q],H[q])): a,e,w=(B.I[F+x] for x in('UpperArm','LowerArm','Hand'));p,rr=B.armpts(k,h[:,a],h[:,e],h[:,w],g[:,w]);r.append(round(float((np.minimum(B.gaptrunk(B.totrunk(g,h,p))[0],B.gapthigh(g,h,p))-rr)[:,1:6].min()*1000)))
        ga.append(r)
    m['brazo_mm']=ga;m['piernas_mm']=[round(float(legleg(B,g,h).min()*1000)) for B,g,h in((S,Gs[q],Hs[q]),(T,G[q],H[q]))];m['alcance']=round(max(i['alcance'].values()),4);R[c]=m
if not MED: print(n,'clips',len(fs));sys.exit()
p=f'{HW}{n}/medidas.json';old=json.load(open(p)) if os.path.exists(p) and rx_!='.' else {};old.update(R);json.dump(old,open(p,'w'),indent=0)
w=lambda f_,t,r=True:', '.join(f'{c}{v}' for c,v in sorted(((c,f_(m)) for c,m in R.items()),key=lambda x:x[1],reverse=r)[:t])
print(n,len(R),'| desliza',w(lambda m:m['desliza_cm_s'],4),'| piso',w(lambda m:m['piso_mm'][1],4,False),'| piernas',w(lambda m:m['piernas_mm'],4,False),'| brazo',w(lambda m:min(x[::-1] for x in m['brazo_mm']),4,False),'| alcance',w(lambda m:m['alcance'],3),'| acel peor',sorted(((c,b,v) for c,m in R.items() for b,v in m['acel'].items() if v[1]>60),key=lambda x:-(x[2][1]/max(x[2][0],40)))[:5])
