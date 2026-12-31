import sys,struct,json,os,numpy as np
p=sys.argv[1];f=open(p,'rb');f.read(12);n,_=struct.unpack('<I4s',f.read(8));j=json.loads(f.read(n));L,_=struct.unpack('<I4s',f.read(8));binb=f.read(L)
acc=j['accessors'];bvs=j['bufferViews']
def read(i):
    a=acc[i];bv=bvs[a['bufferView']];ct={5126:np.float32,5121:np.uint8,5123:np.uint16,5125:np.uint32}[a['componentType']];nc={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
    off=bv.get('byteOffset',0)+a.get('byteOffset',0);stride=bv.get('byteStride',0)
    arr=np.frombuffer(binb,dtype=ct,count=a['count']*nc,offset=off).reshape(a['count'],nc) if not stride else None
    if a.get('normalized') and ct!=np.float32: arr=arr/np.iinfo(ct).max
    return arr
pr=j['meshes'][0]['primitives']
out=dict(size_mb=round(os.path.getsize(p)/1e6,1),meshes=len(j['meshes']),primitives=len(pr),joints=len(j['skins'][0]['joints']),animations=[(a['name'],len(a['channels'])) for a in j.get('animations',[])],images=[i.get('mimeType') for i in j.get('images',[])])
ws=[];inf=[]
for q in pr:
    W=read(q['attributes']['WEIGHTS_0']).astype(float);ws.append(W.sum(1));inf.append((W>1e-4).sum(1))
ws=np.concatenate(ws);inf=np.concatenate(inf)
out.update(weight_sum_min=round(float(ws.min()),4),weight_sum_max=round(float(ws.max()),4),max_influences=int(inf.max()),verts=int(len(ws)))
names=[j['nodes'][i]['name'] for i in j['skins'][0]['joints']]
out['joint_names_sample']=names[:8]
print(json.dumps(out))
