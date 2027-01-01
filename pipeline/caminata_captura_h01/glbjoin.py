"""joins between clips read straight from the delivered GLB (no Blender)"""
import sys,json,struct,numpy as np
from scipy.spatial.transform import Rotation as Ro
b=open(sys.argv[1],'rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);B=b[20+n+8:];N=J['nodes'];par={c:i for i,x in enumerate(N) for c in x.get('children',[])}
def acc(i): a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];c={'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']];return np.frombuffer(B,'<f4',a['count']*c,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c)
root=[i for i,x in enumerate(N) if x.get('name')=='Root'][0];jn=J['skins'][0]['joints']
def pose(clip,k):
    A=[a for a in J['animations'] if a['name']==clip][0];c={(q['target']['node'],q['target']['path']):acc(A['samplers'][q['sampler']]['output'])[k] for q in A['channels']};M={}
    def g(i):
        if i not in M:
            t=np.array(c.get((i,'translation'),N[i].get('translation',[0,0,0])),float);r=Ro.from_quat(c.get((i,'rotation'),N[i].get('rotation',[0,0,0,1])))
            if i==root: r=Ro.from_quat(N[i].get('rotation',[0,0,0,1]));t=np.array([0,t[1],0])   # relative to the root bone, as the engine plays it
            M[i]=(r,t) if i not in par else (g(par[i])[0]*r,g(par[i])[1]+g(par[i])[0].apply(t))
        return M[i]
    return np.array([g(i)[1] for i in jn]),[g(i)[0] for i in jn]
out={}
for a,b_ in (('Idle','Idle'),('Idle','Walk_Start'),('Walk_Start','Walk'),('Walk','Walk_Stop'),('Walk_Stop','Idle'),('Walk','Walk_To_Run'),('Walk_To_Run','Run'),('Run','Run_To_Walk'),('Run_To_Walk','Walk'),('Run','Run_Stop'),('Run_Stop','Idle'),('Idle','Turn_Left_90'),('Turn_Left_90','Idle'),('Idle','Turn_Right_90'),('Turn_Right_90','Idle'),('Walk','Walk_Turn_Left_90'),('Walk_Turn_Left_90','Walk'),('Walk','Walk_Turn_Right_90'),('Walk_Turn_Right_90','Walk'),('Idle','Turn_Left_180'),('Turn_Left_180','Idle'),('Idle','Turn_Right_180'),('Turn_Right_180','Idle'),('Walk','Walk_Turn_Left_180'),('Walk_Turn_Left_180','Walk'),('Walk','Walk_Turn_Right_180'),('Walk_Turn_Right_180','Walk')):
    p,r=pose(a,-1);q,s=pose(b_,0);e=np.linalg.norm(p-q,axis=1).max()*1000;d=max(np.degrees((x.inv()*y).magnitude()) for x,y in zip(r,s));out[f'{a} -> {b_}']=dict(mm=round(float(e),3),grados=round(float(d),3));print(a,'->',b_,out[f'{a} -> {b_}'])
json.dump(out,open(sys.argv[2],'w'),indent=1)
