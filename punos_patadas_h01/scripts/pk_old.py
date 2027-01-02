"""old formula clips out of the first prototype GLB into npz (same rig)"""
import sys,json,struct;sys.path.insert(0,'/home/claude/scripts')
from pk_lib import *
g='/home/claude/umbral-character-assets/overhaul/glb/humano_01_prototipo.glb';b=open(g,'rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);B=b[28+n:];NO=J['nodes'];pa={c:i for i,x in enumerate(NO) for c in x.get('children',[])}
def acc(i): a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];c={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];return np.frombuffer(B,{5126:'<f4'}[a['componentType']],a['count']*c,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c)
A=np.array([[1,0,0],[0,0,-1],[0,1,0]],float);ix={x['name']:i for i,x in enumerate(NO) if x.get('name') in I}
for a in J['animations']:
    if a['name'] not in('Guard','Punch_Jab','Punch_Cross','Kick_Front'): continue
    ch={(c['target']['node'],c['target']['path']):(acc(a['samplers'][c['sampler']]['input'])[:,0],acc(a['samplers'][c['sampler']]['output'])) for c in a['channels']};T=max(v[0][-1] for v in ch.values());m=int(round(T*120))+1;t=np.arange(m)/120.;R={};P={}
    def go(i):
        if i in R: return
        x=NO[i];q=ch.get((i,'rotation'));p=ch.get((i,'translation'));r=Slerp(q[0],Ro.from_quat(q[1]))(np.clip(t,q[0][0],q[0][-1])).as_matrix() if q and len(q[0])>1 else np.repeat(Ro.from_quat(q[1][0] if q else x.get('rotation',[0,0,0,1])).as_matrix()[None],m,0);l=np.stack([np.interp(t,p[0],p[1][:,k]) for k in range(3)],1) if p else np.repeat(np.array(x.get('translation',[0,0,0.]))[None],m,0)
        if i in pa: go(pa[i]);R[i]=R[pa[i]]@r;P[i]=P[pa[i]]+np.einsum('nij,nj->ni',R[pa[i]],l)
        else: R[i]=r;P[i]=l
    for i in ix.values(): go(i)
    G=np.stack([A@R[ix[b]] for b in N],1);H=np.stack([P[ix[b]]@A.T for b in N],1);np.savez(W+f'seqp/old_{a["name"]}.npz',names=N,G=G,H=H,fps=120.,TV=np.zeros(3),travel=0.,slide=np.zeros(m));print(a['name'],m,np.round(H[0,1],3),np.round(H[0,I['LeftFoot']],3),np.abs(G[0,I['Root']]-RR[0]).max().round(3))
