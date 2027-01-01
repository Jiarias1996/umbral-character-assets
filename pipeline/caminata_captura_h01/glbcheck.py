"""play the delivered GLB without Blender and compare every joint with the retarget. args: glb out.json Clip=npz ..."""
import sys,json,struct,numpy as np
from scipy.spatial.transform import Rotation as Ro,Slerp
b=open(sys.argv[1],'rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);B=b[20+n+8:]
def acc(i):
    a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];c={'SCALAR':1,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']];return np.frombuffer(B,'<f4',a['count']*c,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c)
N=J['nodes'];par={c:i for i,x in enumerate(N) for c in x.get('children',[])};nm={x.get('name'):i for i,x in enumerate(N)}
out={}
for c in sys.argv[3:]:
    k,z=c.split('=');d=np.load(z);A=[a for a in J['animations'] if a['name']==k][0];T=[np.tile(x.get('translation',[0,0,0]),(1,1)) for x in N];ch={}
    dur=0
    for q in A['channels']: s=A['samplers'][q['sampler']];t=acc(s['input'])[:,0];dur=max(dur,t[-1]);ch[(q['target']['node'],q['target']['path'])]=(t,acc(s['output']))
    L=len(d['G'])-1;fps=float(d['fps']);tt=np.linspace(0,dur,L+1);M={}
    def glob(i):
        if i in M: return M[i]
        x=N[i];t=np.tile(np.array(x.get('translation',[0,0,0]),float),(L+1,1));r=Ro.from_quat(np.tile(x.get('rotation',[0,0,0,1]),(L+1,1)))
        if (i,'translation') in ch: a,v=ch[(i,'translation')];t=np.stack([np.interp(tt,a,v[:,j]) for j in range(3)],1)
        if (i,'rotation') in ch:
            a,v=ch[(i,'rotation')];r=Slerp(a,Ro.from_quat(v))(np.clip(tt,a[0],a[-1])) if len(a)>1 else Ro.from_quat(np.tile(v[0],(L+1,1)))
        if i in par: R,P=glob(par[i]);M[i]=(R*r,P+R.apply(t))
        else: M[i]=(r,t)
        return M[i]
    e=[];jump=[];TV=np.array(d['TV']) if 'TV' in d else np.array([0,-float(d['travel']),0])
    for j,b_ in enumerate(d['names']):
        b_=str(b_)
        if b_ not in nm: continue
        p=glob(nm[b_])[1];p=np.stack([p[:,0],-p[:,2],p[:,1]],1);e.append(np.linalg.norm(p-d['H'][:,j],axis=1).max());jump.append(np.linalg.norm(p[-1]-p[0]-TV))
    out[k]=dict(duracion_s=round(float(dur),4),huesos=len(e),salto_al_repetir_mm=round(max(jump)*1000,3) if k not in('Walk_Start','Walk_Stop','Walk_To_Run','Run_To_Walk','Run_Stop') and 'Turn' not in k else None,diferencia_max_mm=round(max(e)*1000,3));print(k,out[k])
json.dump(out,open(sys.argv[2],'w'),indent=1)
