"""h_glbchk.py NN file.glb npzdir prefixes out.json  (each human has his own timing)   checks straight from the delivered GLB, no Blender: every clip against its npz, every exact join of the exit table, layers and face weights. glball.py file.glb npzdir prefixes(comma, - for none) out.json"""
import sys,json,struct,os,numpy as np
from scipy.spatial.transform import Rotation as Ro
sys.path[:0]=['/home/claude/scripts/v2','/home/claude/scripts'];from h_tempo import frames,seg
n_,g,D,pre,o=sys.argv[1:6];b=open(g,'rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);B=b[20+n+8:];N=J['nodes'];par={c:i for i,x in enumerate(N) for c in x.get('children',[])}
T={5126:('<f4',4),5123:('<u2',2),5121:('u1',1),5122:('<i2',2),5125:('<u4',4)}
def acc(i):
    a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];c={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];t=T[a['componentType']][0];x=np.frombuffer(B,t,a['count']*c,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c);return x/32767. if t=='<i2' else x
jn=[i for i in J['skins'][0]['joints'] if not N[i]['name'].startswith('Eye_')];nm=[N[i]['name'] for i in jn];order=[];
def add(i):
    if i in order: return
    if i in par: add(par[i])
    order.append(i)
for i in jn: add(i)
AN={a['name']:a for a in J['animations']};C={};root=[i for i in jn if N[i]['name']=='Root'][0]
def play(k):
    if k in C: return C[k]
    a=AN[k];ch={};L=0
    for q in a['channels']: s=a['samplers'][q['sampler']];t=acc(s['input'])[:,0];L=max(L,round(t[-1]*60));ch[q['target']['node'],q['target']['path']]=(t,acc(s['output']))
    f=np.arange(L+1)/60.;R={};P={}
    for i in order:
        q=ch.get((i,'rotation'));p=ch.get((i,'translation'))
        def smp(c,d): 
            if c is None: return np.tile(np.array(d,float),(L+1,1))
            x=np.clip(np.round(f*60-c[0][0]*60).astype(int),0,len(c[1])-1) if len(c[0])==L+1 else np.searchsorted(c[0],f-1e-4).clip(0,len(c[1])-1);return c[1][x].astype(float)
        r=Ro.from_quat(smp(q,N[i].get('rotation',[0,0,0,1])));t=smp(p,N[i].get('translation',[0,0,0]))
        if i in par: R[i]=R[par[i]]*r;P[i]=P[par[i]]+R[par[i]].apply(t)
        else: R[i]=r;P[i]=t
    C[k]=(np.stack([P[i] for i in jn],1),[R[i] for i in jn],P[root],R[root]);return C[k]
def rel(k,f):   # relative to the root bone, as the engine plays it
    P,R,p,r=play(k);f=f%len(p) if f>=0 else len(p)+f;ri=r[f].inv();h=ri.apply(P[f]-p[f]);return h,[ri*x[f] for x in R]
out=dict(clips=len(AN),contra_npz={},empalmes={});w=0
A=np.array([[1,0,0],[0,0,1],[0,-1,0]],float)
for k in AN:
    if k.endswith('_InPlace') or k.startswith(('Add_','Look_','Breath_')) or not os.path.exists(f'{D}/{k}.npz'): continue
    d=np.load(f'{D}/{k}.npz');H=d['H'];L=len(H)-1;n2=len(play(k)[2])-1;t=frames(n_,k,L) if len(frames(n_,k,L))==n2+1 else 1/0;i0=np.minimum(t.astype(int),L-1);u=(t-i0)[:,None,None];h=(H[i0]*(1-u)+H[i0+1]*u)@A.T;ix=[[str(x) for x in d['names']].index(x) for x in nm];e=np.linalg.norm(play(k)[0]-h[:,ix],axis=2).max()*1000;out['contra_npz'][k]=round(float(e),2)
TR=json.load(open(f'/home/claude/work/F/{n_}/joins.json'))['J'];LN={}
def ln(k):
    if k not in LN: LN[k]=len(np.load(f'{D}/{k}.npz')['H'])-1
    return LN[k]
miss=0
for a,x,b_,y in TR:
    if a not in AN or b_ not in AN: miss+=1;continue
    fr=lambda c,s:s if s in(-1,0) else int(round(seg(n_,c,ln(c),s/120)*60));p,r=rel(a,fr(a,x));q,s=rel(b_,fr(b_,y));e=np.linalg.norm(p-q,axis=1).max()*1000;g_=max(np.degrees((u.inv()*v).magnitude()) for u,v,m in zip(r,s,nm) if m!='Root');out['empalmes'][f'{a}@{x} -> {b_}@{y}']=(round(float(e),3),round(float(g_),3))
v=sorted(out['empalmes'].items(),key=lambda x:-x[1][0]);print(os.path.basename(g),len(AN),'animaciones |',len(v),'empalmes, peores',v[:4],'| contra npz',sorted(out['contra_npz'].items(),key=lambda x:-x[1])[:3],'| fuera de este archivo:',miss)
json.dump(out,open(o,'w'),indent=1)
