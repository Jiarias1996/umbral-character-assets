"""all the clips of one human written straight into the GLB (no Blender): h_glb.py NN loco|pistola|escopeta out.glb
rotations as normalized int16, constant channels with two keys, the _InPlace version shares every curve but the root's"""
import sys,os,re,glob,json,struct;sys.path[:0]=['/home/claude/scripts/v2','/home/claude/scripts'];import numpy as np
from scipy.spatial.transform import Rotation as Ro
from h_tempo import frames
n,kind,out=sys.argv[1:4];D=f'/home/claude/work/F/{n}/'
fs=dict(loco=glob.glob(D+'cmp/*.npz')+[f for f in glob.glob(D+'capas/*.npz') if re.match('.*/(Add_Hit|Breath|Look)',f)],pistola=glob.glob(D+'arm/Pistol*.npz')+glob.glob(D+'capas/*.npz'),escopeta=glob.glob(D+'arm/Shotgun*.npz')+glob.glob(D+'capas/*.npz'))[kind]
if kind=='pistola': fs=[f for f in fs if 'Shotgun' not in f]
if kind=='escopeta': fs=[f for f in fs if 'Add_Pistol' not in f]
b=open(f'/home/claude/work/H/{n}/cuerpo.glb','rb').read();k=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+k]);B=bytearray(b[28+k:28+k+struct.unpack('<I',b[20+k:24+k])[0]]);N=J['nodes'];nid={x['name']:i for i,x in enumerate(N) if 'name' in x};par={c:N[i].get('name') for i,x in enumerate(N) for c in x.get('children',[])};A_=np.array([[1,0,0],[0,0,1],[0,-1,0]],float);AC=J['accessors'];BV=J['bufferViews'];J.setdefault('animations',[]);TM={}
def view(x):
    while len(B)%4: B.append(0)
    BV.append(dict(buffer=0,byteOffset=len(B),byteLength=len(x)));B.extend(x);return len(BV)-1
def quat(q):
    i=np.round(np.clip(q,-1,1)*32767).astype('<i2');AC.append(dict(bufferView=view(i.tobytes()),componentType=5122,normalized=True,count=len(i),type='VEC4'));return len(AC)-1
def vec(p): p=p.astype('<f4');AC.append(dict(bufferView=view(p.tobytes()),componentType=5126,count=len(p),type='VEC3'));return len(AC)-1
def tim(t):
    t=np.asarray(t,'<f4');y=t.tobytes()
    if y not in TM: AC.append(dict(bufferView=view(y),componentType=5126,count=len(t),type='SCALAR',min=[float(t[0])],max=[float(t[-1])]));TM[y]=len(AC)-1
    return TM[y]
STILL=('Idle','Fire','Reload','Pump','Load');err=0;nc=0
for f in sorted(fs,key=lambda f:os.path.basename(f)):
    c=os.path.basename(f)[:-4];d=np.load(f);nm=[str(x) for x in d['names']];I={x:i for i,x in enumerate(nm)};G=d['G'].astype(float);H=d['H'].astype(float);L=len(G)-1;t=frames(n,c,L);i0=np.minimum(t.astype(int),max(L-1,0));i1=np.minimum(i0+1,L);u=t-i0;lay=set(map(str,d['huesos'])) if 'huesos' in d.files else None
    T=np.arange(len(t))/60. if len(t)>1 else np.array([0.]);ch=[];sa=[]
    def key(node,path,v,fn):
        if len(v)>2 and np.ptp(v,axis=0).max()<2e-6: v=v[[0,-1]];tt=tim(T[[0,-1]])
        else: tt=tim(T)
        sa.append(dict(input=tt,interpolation='LINEAR',output=fn(v)));ch.append(dict(sampler=len(sa)-1,target=dict(node=node,path=path)))
    h=H[i0]*(1-u)[:,None,None]+H[i1]*u[:,None,None]
    for x in nm:
        if lay is not None and x not in lay: continue
        j=nid[x];p=par.get(j);p=p if p in I else None;g=G[:,I[x]] if p is None else np.einsum('nba,nbc->nac',G[:,I[p]],G[:,I[x]])
        if p is None: g=A_@g
        q=Ro.from_matrix(g).as_quat();
        for s in range(1,len(q)):
            if q[s]@q[s-1]<0: q[s]*=-1
        v=q[i0]*(1-u)[:,None]+q[i1]*u[:,None];v/=np.linalg.norm(v,axis=1,keepdims=True);key(j,'rotation',v,quat)
        if x in('Root','Hips') and lay is None:
            if p is None: o=h[:,I[x]]@A_.T
            else: gp=np.stack([G[a,I[p]] for a in i0])if np.abs(G[i1,I[p]]-G[i0,I[p]]).max()<1e-9 else None;gp=gp if gp is not None else Ro.from_matrix(G[i0,I[p]]).as_matrix();r=Ro.from_matrix(G[i0,I[p]]);dq=(r.inv()*Ro.from_matrix(G[i1,I[p]])).as_rotvec();gp=(r*Ro.from_rotvec(dq*u[:,None])).as_matrix();o=np.einsum('nba,nb->na',gp,h[:,I[x]]-h[:,I[p]])
            key(j,'translation',o,vec)
    J['animations'].append(dict(name=c,samplers=sa,channels=ch));nc+=1
    sfx=re.sub(r'^[^_]+_[^_]+_','',c);quiet=c!='Idle' and not c.startswith(('Pistol','Shotgun')) and np.abs(H[:,0]-H[0,0]).max()<1e-4
    if lay is not None or quiet or c.endswith(('Raise','Lower')) or (c.startswith(('Pistol','Shotgun')) and sfx in STILL): continue
    s2=list(sa);r=nid['Root']
    for q in ch:
        if q['target']['node']==r:
            s=sa[q['sampler']];a=AC[s['output']];w={'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']];sz=2 if a['componentType']==5122 else 4;o=BV[a['bufferView']]['byteOffset'];v=bytes(B[o:o+w*sz]);e=dict(bufferView=view(v+v),componentType=a['componentType'],count=2,type=a['type']);e.update(normalized=True) if sz==2 else None;ti0=tim(T[[0,-1]]);AC.append(e);s2[q['sampler']]=dict(input=ti0,interpolation='LINEAR',output=len(AC)-1)
    J['animations'].append(dict(name=c+'_InPlace',samplers=s2,channels=ch))
while len(B)%4: B.append(0)
J['buffers']=[dict(byteLength=len(B))];j=json.dumps(J,separators=(',',':')).encode();j+=b' '*(-len(j)%4);open(out,'wb').write(b'glTF'+struct.pack('<II',2,28+len(j)+len(B))+struct.pack('<I',len(j))+b'JSON'+j+struct.pack('<I',len(B))+b'BIN\0'+B);print('GLB',n,kind,nc,'clips',len(J['animations']),'animaciones',round(os.path.getsize(out)/1e6,1),'MB')
