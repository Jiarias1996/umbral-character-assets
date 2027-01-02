"""ex_check.py for the faces whose lips are not rebuilt (05, 06, 12); same checks: hf_check.py before.glb after.glb out.json   (before = the GLB given to ex_export.py)"""
import sys,json,os,numpy as np;sys.path.insert(0,'/home/claude/scripts');from ex_export import read,CT,NC,yup,EXD
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Ro
a,b,o=sys.argv[1:4];Ja,Ba=read(a);Jb,Bb=read(b);R={}
def acc(J,B,i,raw=False):
    q=J['accessors'][i];t=CT[q['componentType']][0];c=NC[q['type']]
    if 'bufferView' in q: v=J['bufferViews'][q['bufferView']];x=np.frombuffer(B,t,q['count']*c,v.get('byteOffset',0)+q.get('byteOffset',0)).reshape(-1,c)
    else: x=np.zeros((q['count'],c),t)
    if 'sparse' in q:
        s=q['sparse'];x=x.copy();f=lambda d,t_,n,c_:np.frombuffer(B,t_,n*c_,J['bufferViews'][d['bufferView']]['byteOffset']).reshape(-1,c_);x[f(s['indices'],CT[s['indices']['componentType']][0],s['count'],1)[:,0]]=f(s['values'],t,s['count'],c)
    return x
# 1 body animations and rig
na=[x['name'] for x in Ja['nodes']];nb=[x['name'] for x in Jb['nodes']];B2={x['name']:x for x in Jb['animations']};dif=0
for A in Ja['animations']:
    C=B2[A['name']];assert len(C['channels'])==len(A['channels'])
    for p,q in zip(A['channels'],C['channels']):
        s,t=A['samplers'][p['sampler']],C['samplers'][q['sampler']];dif+=not(p['target']==q['target'] and s['interpolation']==t['interpolation'] and all(acc(Ja,Ba,s[k]).tobytes()==acc(Jb,Bb,t[k]).tobytes() for k in('input','output')))
sa,sb=Ja['skins'][0],Jb['skins'][0];n=len(sa['joints']);R['animaciones del cuerpo']=len(Ja['animations']);R['canales del cuerpo distintos']=int(dif);R['huesos de siempre iguales']=bool([na[i] for i in sa['joints']]==[nb[i] for i in sb['joints'][:n]] and (acc(Ja,Ba,sa['inverseBindMatrices'])==acc(Jb,Bb,sb['inverseBindMatrices'])[:n]).all() and all({k:v for k,v in Ja['nodes'][i].items() if k!='children'}=={k:v for k,v in Jb['nodes'][i].items() if k!='children'} for i in sa['joints']));R['huesos nuevos']=[nb[i] for i in sb['joints'][n:]]
pa=Ja['meshes'][0]['primitives'][0];pb=Jb['meshes'][0]['primitives'][0];ka=np.concatenate([acc(Ja,Ba,pa['attributes'][k]).astype('<f4') for k in sorted(pa['attributes'])],1);kb=np.concatenate([acc(Jb,Bb,pb['attributes'][k]).astype('<f4') for k in sorted(pa['attributes'])],1);S={x.tobytes() for x in ka};R['vertices del cuerpo que no estaban antes']=int(sum(x.tobytes() not in S for x in kb));R['triangulos cuerpo + cara']=[Jb['accessors'][pb['indices']]['count']//3,sum(Jb['accessors'][p['indices']]['count']//3 for p in Jb['meshes'][1]['primitives'])];R['triangulos antes']=Ja['accessors'][pa['indices']]['count']//3
# 2 rest: old surface against the new one
d=np.load(EXD+'face.npz');k=np.load(EXD+'skin.npz');V=d['V']*1000;F=d['F'];pt=d['part'];O=k['V']*1000;OF=k['F']
def sample(V,F,m,sd=0):
    g=np.random.default_rng(sd);T=V[F];ar=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1);i=g.choice(len(F),m,p=ar/ar.sum());r=g.random((m,2));r=np.where(r.sum(1,keepdims=True)>1,1-r,r);return T[i,0]+r[:,:1]*(T[i,1]-T[i,0])+r[:,1:]*(T[i,2]-T[i,0]),i
so,_=sample(O,OF,1500000);so=np.concatenate([so,O[np.unique(OF)]]+[O[OF[:,i]]*(1-f)+O[OF[:,(i+1)%3]]*f for i in range(3) for f in np.arange(1,16)/16])
t=cKDTree(so);sk=pt[F].max(1)==0;q=V[np.unique(F[sk])];dv,_=t.query(q);T=O[OF].astype(float)
for i in np.where(dv>.01)[0]:   # exact distance to the planes of the old triangles that hold the point
    p=q[i];u,v,w=T[:,1]-T[:,0],T[:,2]-T[:,0],p-T[:,0];a_,b_,c_,d_,e_=(u*u).sum(1),(u*v).sum(1),(v*v).sum(1),(w*u).sum(1),(w*v).sum(1);de=np.maximum(a_*c_-b_*b_,1e-9);s_=(c_*d_-b_*e_)/de;t_=(a_*e_-b_*d_)/de;k_=(s_>-1e-3)&(t_>-1e-3)&(s_+t_<1.001);nn=np.cross(u,v);h=np.abs((w*nn).sum(1))/np.maximum(np.linalg.norm(nn,axis=1),1e-9);dv[i]=min(dv[i],h[k_].min() if k_.any() else 9)
R['piel vieja: desvio en reposo mm (max)']=round(float(dv.max()),4)
for nm,pc in(('parpados L',1),('parpados R',2),('labios',3)):
    q=np.unique(F[(pt[F]==pc).all(1)])
    if not len(q): continue   # lips opened along the fold, nothing rebuilt
    dv,_=t.query(V[q]);R['parche '+nm+': desvio en reposo mm (mediana, p95)']=[round(float(np.median(dv)),2),round(float(np.percentile(dv,95)),2)]
# 3 facial clips straight from the GLB
fn=nb.index('UMBRAL_Face');M=Jb['meshes'][1];names=M['extras']['targetNames'];C=json.load(open(EXD+'clips.json'))['clips'];e=ee=0;otros=0;hj=nb.index('Head')
ib=acc(Jb,Bb,sb['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1);HR=Ro.from_matrix(np.linalg.inv(ib[[nb[i] for i in sb['joints']].index('Head')])[:3,:3])
for c,q in C.items():
    A=B2[c];L=len(q['tiempos_s'])
    for h in A['channels']:
        s=A['samplers'][h['sampler']];t_=acc(Jb,Bb,s['input'])[:,0];x=acc(Jb,Bb,s['output']);T=np.array(q['tiempos_s'])
        if h['target']['path']=='weights':
            otros+=h['target']['node']!=fn;w=x.reshape(len(t_),len(names));w=np.stack([np.interp(T,t_,w[:,j]) for j in range(len(names))],1);z=np.zeros_like(w)
            for n_,v in q['formas'].items(): z[:,names.index(n_)]=v
            e=max(e,np.abs(w-z).max())
        else:
            nn=nb[h['target']['node']];otros+=nn not in('Eye_L','Eye_R');g=np.array(q['ojos'][nn[-1]] if q['ojos'] else [[0,0]]*L);x=x[np.minimum(np.searchsorted(t_,T-1e-4),len(t_)-1)];f=(HR*Ro.from_quat(x)).apply([0,1,0]);y,p=np.radians(g).T;ee=max(ee,np.degrees(np.arccos(np.clip((f*np.stack([np.cos(p)*np.sin(y),-np.sin(p),np.cos(p)*np.cos(y)],1)).sum(1),-1,1))).max())
R['clips de cara']=len(C);R['error de pesos contra clips.json']=float(round(e,6));R['error de mirada grados']=float(round(ee,3));R['canales de cara que tocan otra cosa']=int(otros);R['clips del cuerpo con canales de cara']=int(sum(h['target']['node'] in(fn,nb.index('Eye_L'),nb.index('Eye_R')) for A in Ja['animations'] for h in B2[A['name']]['channels']))
# 4 lids: opening, closing, and that they never cross in any frame of any clip
bd=np.load(EXD+'build.npz');TG=bd['TG'];V0=bd['V'];DP={str(x):d['DP'][i]*1000 for i,x in enumerate(d['names'])};LG={}
for s,pc in(('L',1),('R',2)):
    r=np.where((pt==pc)&(TG[:,1]<1e-6)&(TG[:,4]==0))[0];r=r[np.argsort(TG[r,5])];n_=len(r);h=n_//2;up=r[1:h];lo=r[h+1:][::-1];assert np.abs(V0[up,0]-V0[lo,0]).max()<1e-3;gp=lambda w:(V0[up]-V0[lo])[:,2]+sum(v*(DP[k_][up]-DP[k_][lo])[:,2] for k_,v in w.items());LG[s]=(up,lo);c0=np.array(d['eye'+s])*1000
    R['ojo '+s+': abertura en reposo mm']=round(float(gp({}).max()),2);x=gp({'Blink_'+s:1});R['ojo '+s+': luz entre parpados con Blink=1 mm (min, max)']=[round(float(x.min()),2),round(float(x.max()),2)]
    al=np.where((pt==pc)&(TG[:,4]==0))[0];rr=[]
    for w in np.linspace(0,1,11): rr.append(np.linalg.norm(V0[al]+DP['Blink_'+s][al]*w-c0,axis=1).min())
    R['ojo '+s+': parpado al centro del ojo, minimo mm (globo 14)']=round(float(min(rr)),2);wm=(9,'');cl=(9,'')
    for c,q in C.items():
        g=(V0[up]-V0[lo])[:,2][None]+sum(np.array(v)[:,None]*(DP[k_][up]-DP[k_][lo])[:,2][None] for k_,v in q['formas'].items()) if q['formas'] else (V0[up]-V0[lo])[:,2][None];wm=min(wm,(round(float(g.min()),2),c))
    R['ojo '+s+': peor cruce de parpados en todos los clips mm']=wm
R['formas: desplazamiento maximo mm']={k_:round(float(np.linalg.norm(v,axis=1).max()),1) for k_,v in DP.items()}
mx={}
for c,q in C.items():
    if not q['formas']: continue
    W=np.array(list(q['formas'].values())).T[::4];D=np.array([DP[k_] for k_ in q['formas']]);m=0
    for w in W: m=max(m,np.linalg.norm(np.tensordot(w,D,1)[pt<=3],axis=1).max())
    mx[c]=round(float(m),1)
R['clips: desplazamiento maximo de la piel mm']=mx;R['MB antes, despues']=[round(os.path.getsize(x)/1e6,2) for x in(a,b)];json.dump(R,open(o,'w'),indent=1,ensure_ascii=False)
for k_,v in R.items(): print(k_,':',v)
