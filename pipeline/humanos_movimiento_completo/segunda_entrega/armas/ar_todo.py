"""everything of one human.  ar_todo.py NN [arm|cmp|capas] [regex]   -> /home/claude/work/V2/armas/H/NN/{cmp,arm,capas}"""
import sys;sys.path[:0]=['/home/claude/work/V2/armas/sc'];from ar_arma import *;import h_rt,h_estilos,ar_manera,ar_h_arm,time,re
from h_tempo import KP,base as tb
n=sys.argv[1];what=sys.argv[2].split(',') if len(sys.argv)>2 else ['cmp','arm','capas'];rx_=sys.argv[3] if len(sys.argv)>3 else '.';O=f'/home/claude/work/V2/armas/H/{n}';S=rbase();T=h_rt.target(n) if n!='01' else S;st=h_estilos.E.get(n,{});k_=st.get('stride',1.)*T.leg/S.leg;t0=time.time()
def pack(p,**k):   # np.load reads it as any other npz
    import zipfile,io
    with zipfile.ZipFile(p,'w',zipfile.ZIP_LZMA) as z:
        for q,a in k.items(): b=io.BytesIO();np.save(b,np.asfortranarray(np.asarray(a)));z.writestr(q+'.npy',b.getvalue())
def save(p,G,H,d):
    TV=(np.array(d['TV'],float) if 'TV' in d else np.array([0,-float(d['travel']),0]))*k_;os.makedirs(os.path.dirname(p),exist_ok=True);f=lambda a:np.round(np.asarray(a,np.float64),5).astype(np.float32)
    pack(p,names=T.N,G=f(G),H=f(H),TV=TV,travel=float(d['travel'])*k_ if 'cmp' in p else -TV[1],**{k:np.asarray(d[k]) for k in('fps','yaw','turn') if k in d})
GAIT=['Walk','Run']+[c for c in ENDS if '@' not in c and {'Walk','Run'}&{e.split('@')[0] for e in ENDS[c]}]
if 'cmp' in what:
    for c in GAIT+list(CARR)+['Turn_Left_90','Turn_Right_90','Turn_Left_180','Turn_Right_180']:
        if not re.match(rx_,c): continue
        d=layer(c,ar_manera.G[n]);d['keys']=KP.get(tb(c),());G,H,i=h_rt.retarget(d,T,st);G,H=knee(G,H,T,d['keys']);save(f'{O}/cmp/{c}.npz',G,H,d)
DUR=('Punch_Desperate','Knee_Strike')   # a planted leg that goes dead straight for one frame on the long-legged ones
if 'cmp' in what:
    import ar_punos as PU
    for c in PU.CL:
        if not re.match(rx_,c): continue
        d=PU.make(c,PU.M[n]);d['keys']=KP.get(tb(c),());G,H,i=h_rt.retarget(d,T,st);G,H=knee(G,H,T,d['keys'],3. if c in DUR else 4.,c in DUR);save(f'{O}/cmp/{c}.npz',G,H,d)
        if c in DUR: import ar_gait;print(n,c,'pie corrido mm',{k:round(v*1000,1) for k,v in ar_gait.MX.items()})
if 'arm' in what or 'capas' in what:
    cf,f=ar_manera.cfgs(n);setup(ar_manera.G[n],cf,f);print(n,'mira',zero_sights(ar_manera.W[n]['mP'],ar_manera.W[n]['mS']));e=ar_h_arm.eye(T,n);al=[]
    for c in NAMES:
        if not re.match(rx_,c) or ('arm' not in what and c not in ACTS): continue
        b,G,H,x=one(c,ar_manera.A[n]);d=dict(G=G,H=H,keys=KP.get(tb(c),()));d.update({q:b.d[q] for q in('TV','travel','fps','yaw','turn') if q in b.d});G,H,i=ar_h_arm.armed(d,T,st,c,e);G,H=knee(G,H,T,d['keys']);al.append((i['al'],c))
        if 'arm' in what: save(f'{O}/arm/{c}.npz',G,H,d)
        if c in ACTS and '_Aim_' in c:   # additive layer: what the action adds to its own first pose
            h=[q for q in T.N if q in arma.UP];g=np.tile(T.RR,(len(G),1,1,1));
            for q in T.N:
                if q=='Root': continue
                j=T.I[q];p=T.par[j];l=tr(G[:,p])@G[:,j];g[:,j]=g[:,p]@(T.RR[p].T@T.RR[j])@((tr(l[:1])@l) if q in h else np.eye(3))
            m=len(G);os.makedirs(f'{O}/capas',exist_ok=True);np.savez_compressed(f'{O}/capas/Add_{c}.npz',names=T.N,G=g.astype(np.float32),H=T.fk(g,np.zeros((m,3)),np.tile(T.RH[T.I['Hips']],(m,1))),TV=np.zeros(3),travel=0.,fps=120.,huesos=h)
    print(n,'alcance peor',max(al)[:2] if al else '')
print(n,'hecho',round(time.time()-t0),'s')
