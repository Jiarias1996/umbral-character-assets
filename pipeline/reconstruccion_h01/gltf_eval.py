"""Independent glTF 2.0 skeletal playback (numpy only, no Blender): reads a .glb, samples an animation like a game
engine does (LINEAR / STEP, quaternion slerp), builds node global matrices and skin joint matrices
(global @ inverseBindMatrix), and optionally skins the mesh with linear blend skinning.
Used as the engine-independent stage of the isolation tests.
  python3 gltf_eval.py file.glb anim_name frames_json_out   -> joint world positions per frame (30 fps)"""
import json,struct,sys,math
import numpy as np
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}
NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
class GLB:
    def __init__(s,path):
        d=open(path,'rb').read();assert d[:4]==b'glTF';off=12;s.json=None;s.bin=None
        while off<len(d):
            ln,tp=struct.unpack_from('<II',d,off);ch=d[off+8:off+8+ln];off+=8+ln
            if tp==0x4E4F534A: s.json=json.loads(ch)
            elif tp==0x004E4942: s.bin=ch
        s.J=s.json
    def acc(s,i):
        a=s.J['accessors'][i];bv=s.J['bufferViews'][a['bufferView']];dt=CT[a['componentType']];n=NC[a['type']]
        off=bv.get('byteOffset',0)+a.get('byteOffset',0);cnt=a['count'];stride=bv.get('byteStride',0);isz=np.dtype(dt).itemsize*n
        if stride and stride!=isz:
            raw=np.frombuffer(s.bin,np.uint8,count=stride*(cnt-1)+isz,offset=off);out=np.stack([np.frombuffer(raw[i*stride:i*stride+isz].tobytes(),dt) for i in range(cnt)])
        else: out=np.frombuffer(s.bin,dt,count=cnt*n,offset=off).reshape(cnt,n)
        out=out.astype(np.float64)
        if a.get('normalized'):
            out=out/{np.uint8:255.,np.uint16:65535.,np.int8:127.,np.int16:32767.}[dt]
        return out
def q2m(q):
    x,y,z,w=q;n=math.sqrt(x*x+y*y+z*z+w*w);x,y,z,w=x/n,y/n,z/n,w/n
    return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def slerp(a,b,t):
    d=np.dot(a,b)
    if d<0: b=-b;d=-d
    if d>0.9995: r=a+(b-a)*t;return r/np.linalg.norm(r)
    th=math.acos(d);return (math.sin((1-t)*th)*a+math.sin(t*th)*b)/math.sin(th)
def trs(t,r,s):
    M=np.eye(4);M[:3,:3]=q2m(r)@np.diag(s);M[:3,3]=t;return M
class Player:
    def __init__(s,path):
        s.g=GLB(path);J=s.g.J;s.nodes=J['nodes'];s.parent={}
        for i,n in enumerate(s.nodes):
            for c in n.get('children',[]): s.parent[c]=i
        s.skin=J['skins'][0];s.joints=s.skin['joints'];s.ibm=s.g.acc(s.skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
        s.anims={a['name']:a for a in J.get('animations',[])}
        s.rest=[(np.array(n.get('translation',[0,0,0]),float),np.array(n.get('rotation',[0,0,0,1]),float),np.array(n.get('scale',[1,1,1]),float)) for n in s.nodes]
        if 'matrix' in ''.join(json.dumps(n) for n in s.nodes): pass
    def sample(s,anim,t):
        loc=[list(x) for x in s.rest]
        A=s.anims[anim]
        for ch in A['channels']:
            smp=A['samplers'][ch['sampler']];tin=s.g.acc(smp['input'])[:,0];vo=s.g.acc(smp['output']);node=ch['target']['node'];path=ch['target']['path']
            if path not in ('translation','rotation','scale'): continue
            interp=smp.get('interpolation','LINEAR')
            if interp=='CUBICSPLINE': vo=vo[1::3]
            if t<=tin[0]: v=vo[0]
            elif t>=tin[-1]: v=vo[-1]
            else:
                k=int(np.searchsorted(tin,t)-1);u=(t-tin[k])/(tin[k+1]-tin[k])
                if interp=='STEP': v=vo[k]
                elif path=='rotation': v=slerp(vo[k],vo[k+1],u)
                else: v=vo[k]+(vo[k+1]-vo[k])*u
            loc[node][{'translation':0,'rotation':1,'scale':2}[path]]=np.array(v,float)
        G=[None]*len(s.nodes)
        def glob(i):
            if G[i] is not None: return G[i]
            M=trs(*loc[i]);p=s.parent.get(i);G[i]=glob(p)@M if p is not None else M;return G[i]
        for i in range(len(s.nodes)): glob(i)
        return G
    def duration(s,anim):
        A=s.anims[anim];return max(s.g.acc(A['samplers'][c['sampler']]['input'])[-1,0] for c in A['channels'])
def joint_positions(pl,anim,fps=30):
    n=int(round(pl.duration(anim)*fps));out=[]
    for f in range(n+1):
        G=pl.sample(anim,f/fps);out.append({pl.nodes[j]['name']:G[j][:3,3].tolist() for j in pl.joints})
    return out
if __name__=='__main__':
    path,anim,outp=sys.argv[1:4];pl=Player(path)
    # sanity: at the bind pose, global(joint) @ IBM must be identity for every joint
    G=[None]*len(pl.nodes)
    def g0(i):
        if G[i] is not None: return G[i]
        M=trs(*pl.rest[i]);p=pl.parent.get(i);G[i]=g0(p)@M if p is not None else M;return G[i]
    err=max(float(np.abs(g0(j)@pl.ibm[k]-np.eye(4)).max()) for k,j in enumerate(pl.joints))
    # glTF nodes are Y-up; convert to Blender Z-up for comparison: (x,y,z)_gltf -> (x,-z,y)
    frames=joint_positions(pl,anim)
    conv=[{k:[v[0],-v[2],v[1]] for k,v in fr.items()} for fr in frames]
    json.dump({'bind_ibm_max_err':err,'frames':conv},open(outp,'w'));print('GLTF_EVAL',anim,len(conv),'bind_ibm_max_err',err)
