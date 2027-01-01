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
E_={'Walk_Start':('Idle','Walk'),'Walk_Stop':('Walk','Idle'),'Walk_To_Run':('Walk','Run'),'Run_To_Walk':('Run','Walk'),'Run_Stop':('Run','Idle')}
for q in('90','180'):
    for z in('Left','Right'): E_[f'Turn_{z}_{q}']=('Idle','Idle');E_[f'Walk_Turn_{z}_{q}']=('Walk','Walk')
S_=sorted({x['name'] for x in J['animations'] if not x['name'].endswith('_InPlace')});P_=[]
for c in S_:
    k=c.split('_');st='_'.join(k[:2]);t='_'.join(k[2:])
    if k[1] in('Raise','Lower'): lo,ai=k[0]+'_Low_Idle',k[0]+'_Aim_Idle';P_+=[(lo,c),(c,ai)] if k[1]=='Raise' else [(ai,c),(c,lo)]
    elif t in('Fire','Reload','Pump','Load'): P_+=[(st+'_Idle',c),(c,st+'_Idle')]
    elif t in E_: P_+=[(st+'_'+E_[t][0],c),(c,st+'_'+E_[t][1])]
    else: P_.append((c,c))
for a,b_ in P_:
    p,r=pose(a,-1);q,s=pose(b_,0);e=np.linalg.norm(p-q,axis=1).max()*1000;d=max(np.degrees((x.inv()*y).magnitude()) for x,y in zip(r,s));out[f'{a} -> {b_}']=dict(mm=round(float(e),3),grados=round(float(d),3));print(a,'->',b_,out[f'{a} -> {b_}'])
json.dump(out,open(sys.argv[2],'w'),indent=1)

print(len(out),'empalmes, max mm',max(x['mm'] for x in out.values()),'max grados',max(x['grados'] for x in out.values()))
