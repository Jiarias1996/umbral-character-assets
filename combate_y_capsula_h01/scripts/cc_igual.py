"""old animations byte for byte in the new GLB, and new clips against their npz. cc_igual.py old.glb new.glb npzdir"""
import sys,json,struct,os,numpy as np
from scipy.spatial.transform import Rotation as Ro
def rd(p): b=open(p,'rb').read();n=struct.unpack('<I',b[12:16])[0];return json.loads(b[20:20+n]),b[28+n:]
T={5126:('<f4',4),5123:('<u2',2),5121:('u1',1)}
class F:
    def __init__(s,p): s.J,s.B=rd(p);s.N=s.J['nodes'];s.A={a['name']:a for a in s.J['animations']}
    def acc(s,i): a=s.J['accessors'][i];v=s.J['bufferViews'][a['bufferView']];c={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']];return np.frombuffer(s.B,T[a['componentType']][0],a['count']*c,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c)
    def ch(s,k): a=s.A[k];return {(s.N[c['target']['node']]['name'],c['target']['path']):(a['samplers'][c['sampler']]['input'],a['samplers'][c['sampler']]['output']) for c in a['channels']}
o,n,D=F(sys.argv[1]),F(sys.argv[2]),sys.argv[3];same=[];dif=[];gone=[]
for k in o.A:
    if k not in n.A: gone.append(k);continue
    a,b=o.ch(k),n.ch(k);ok=set(a)==set(b) and all(np.array_equal(o.acc(a[q][1]),n.acc(b[q][1])) for q in a);(same if ok else dif).append(k)
print('animaciones',len(o.A),'->',len(n.A),'| identicas',len(same),'| cambian',len(dif),[d for d in dif if not d.startswith(('Punch','Kick','Knee','Fight'))],'| faltan',gone)
N=n.N;par={c:i for i,x in enumerate(N) for c in x.get('children',[])};jn=[i for i in n.J['skins'][0]['joints'] if not N[i]['name'].startswith('Eye_')];order=[]
def add(i):
    if i in order: return
    if i in par: add(par[i])
    order.append(i)
[add(i) for i in jn];w=[]
for k in n.A:
    p=f'{D}/{k}.npz'
    if not os.path.exists(p): continue
    d=np.load(p);H=d['H'];nn=[str(x) for x in d['names']];ch=n.ch(k);L=max(float(n.acc(v_[0])[-1,0]) for v_ in ch.values());ts=np.round(np.linspace(0,round(L*60),24))/60.;Z_=(len(H)-1)/L;R={};P={}
    for i in order:
        def g(q,df):
            if (N[i]['name'],q) not in ch: return np.tile(np.array(df,float),(24,1))
            t=n.acc(ch[N[i]['name'],q][0])[:,0];x=n.acc(ch[N[i]['name'],q][1]).astype(float);j=np.clip(np.searchsorted(t,ts)-1,0,max(len(t)-2,0));
            if len(t)<2: return np.repeat(x[:1],24,0)
            u=np.clip((ts-t[j])/(t[j+1]-t[j]),0,1)[:,None];a,b=x[j],x[j+1];b=b*np.where((a*b).sum(1)<0,-1,1)[:,None] if q=='rotation' else b;return a*(1-u)+b*u
        r=Ro.from_quat(g('rotation',N[i].get('rotation',[0,0,0,1])));t_=g('translation',N[i].get('translation',[0,0,0]))
        if i in par: R[i]=R[par[i]]*r;P[i]=P[par[i]]+R[par[i]].apply(t_)
        else: R[i]=r;P[i]=t_
    f=ts*Z_;j=np.minimum(f.astype(int),len(H)-2);h=H[j]*(1-(f-j))[:,None,None]+H[j+1]*(f-j)[:,None,None];h=np.stack([h[...,0],h[...,2],-h[...,1]],-1);e=max(np.linalg.norm(P[i]-h[:,nn.index(N[i]['name'])],axis=1).max() for i in jn);w.append((round(e*1000,2),k))
w.sort(reverse=True);print(len(w),'clips contra npz, peores mm',w[:6]);print('con cara adentro',sum(any(q=='weights' for _,q in n.ch(k)) and os.path.exists(f'{D}/{k}.npz') for k in n.A))
