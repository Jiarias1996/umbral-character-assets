"""cc_export: as ex_export.py, but a facial clip with the name of a body clip goes inside it.
adds the face to a GLB already exported by deliver4.py (or any GLB of humano 01 made from base_2k_cara.blend). No Blender needed.
ex_export.py in.glb out.glb [clips.json] [regex of clips]
- the skin of the head leaves the body mesh (the rest of its vertices stay byte for byte) and becomes the node UMBRAL_Face: same rig, 28 morph targets, a second material for eyes and mouth
- two joints, Eye_L and Eye_R, children of Head, go at the END of the joint list: the 61 of always keep name, order and rest
- one animation per facial clip, with only `weights` of UMBRAL_Face and, where the gaze moves, the rotation of the two eyes
- the animations that were there are not touched"""
import sys,os,json,struct,re,numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Ro
EXD=os.environ.get('EXD','/home/claude/work/EX/');CT={5126:('<f4',4),5125:('<u4',4),5123:('<u2',2),5121:('u1',1)};NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16};yup=lambda a:np.stack([a[...,0],a[...,2],-a[...,1]],-1)
def read(p): b=open(p,'rb').read();n=struct.unpack('<I',b[12:16])[0];return json.loads(b[20:20+n]),b[28+n:28+n+struct.unpack('<I',b[20+n:24+n])[0]]
def main(src,out,clips=None,rx='.*'):
    J,B=read(src);d=np.load(EXD+'face.npz');TG=np.load(EXD+'tan.npy').astype(np.float32);N=J['nodes'];assert not any(x.get('name')=='UMBRAL_Face' for x in N),'este GLB ya tiene la cara'
    views=[B[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']] for v in J['bufferViews']];A=J['accessors']
    def acc(i): a=A[i];t,_=CT[a['componentType']];c=NC[a['type']];return np.frombuffer(views[a['bufferView']],t,a['count']*c,a.get('byteOffset',0)).reshape(-1,c)
    def view(b,target=None): v={'buffer':0,'byteLength':len(b)};(v.__setitem__('target',target) if target else None);J['bufferViews'].append(v);views.append(bytes(b));return len(views)-1
    def new(x,ty,ct=5126,target=None,mm=False):
        x=np.ascontiguousarray(x,CT[ct][0]);a=dict(bufferView=view(x.tobytes(),target),componentType=ct,count=len(x),type=ty)
        if mm: q=x.reshape(len(x),-1);a['min']=q.min(0).tolist();a['max']=q.max(0).tolist()
        A.append(a);return len(A)-1
    def sparse(x):   # morph target: only the vertices that move
        x=np.ascontiguousarray(x,'<f4');k=np.where(np.abs(x).max(1)>1e-7)[0]
        if len(k)==0: k=np.array([0])
        a=dict(componentType=5126,count=len(x),type='VEC3',min=x.min(0).tolist(),max=x.max(0).tolist());big=len(x)>65535;s=dict(count=len(k),indices=dict(bufferView=view(k.astype('<u4' if big else '<u2').tobytes()),componentType=5125 if big else 5123),values=dict(bufferView=view(x[k].tobytes())))
        a['min']=np.minimum(x[k].min(0),0).tolist() if len(k)<len(x) else a['min'];a['max']=np.maximum(x[k].max(0),0).tolist() if len(k)<len(x) else a['max'];a['sparse']=s;A.append(a);return len(A)-1
    # ---- body without the old skin
    bn=[i for i,x in enumerate(N) if x.get('name')=='UMBRAL_Body'][0];bm=J['meshes'][N[bn]['mesh']];P=bm['primitives'][0];ix=acc(P['indices'])[:,0].astype(int).reshape(-1,3);X=acc(P['attributes']['POSITION']);k=np.load(EXD+'skin.npz');T0=yup(k['V'][k['F']]).reshape(-1,3,3);dd,_=cKDTree(T0.mean(1)).query(X[ix].mean(1));sk=dd<2e-6
    if sk.sum()!=len(T0):   # triangles that share their centre with something else
        t1=cKDTree(np.sort(T0.reshape(-1,9),1));dd,_=t1.query(np.sort(X[ix].reshape(-1,9),1));sk=dd<2e-5
    assert sk.sum()==len(T0),(int(sk.sum()),len(T0));keep=ix[~sk];u,inv=np.unique(keep,return_inverse=True);drop=set();lim=len(u)<65536
    for n,i in P['attributes'].items():
        x=acc(i)[u];a=A[i];drop.add(a['bufferView']);v=view(x.tobytes(),34962);a.update(bufferView=v,count=len(x));a.pop('byteOffset',None)
        if 'min' in a: a['min']=x.min(0).tolist();a['max']=x.max(0).tolist()
    a=A[P['indices']];drop.add(a['bufferView']);y=inv.reshape(-1).astype('<u2' if lim else '<u4');a.update(bufferView=view(y.tobytes(),34963),count=len(y),componentType=5123 if lim else 5125);a.pop('byteOffset',None)
    # ---- joints of the eyes
    S=J['skins'][N[bn]['skin']];nm=[N[i]['name'] for i in S['joints']];hj=S['joints'][nm.index('Head')];ib=acc(S['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(float);HG=np.linalg.inv(ib[nm.index('Head')]);nj=len(nm);IB=[];EG=np.array([[-1,0,0],[0,0,1],[0,1,0]],float)   # bone axis forward, as in the .blend
    for s in'LR':
        M=np.eye(4);M[:3,:3]=EG;M[:3,3]=yup(d['eye'+s]);l=np.linalg.inv(HG)@M;N.append(dict(name='Eye_'+s,translation=[float(v) for v in l[:3,3]],rotation=[float(v) for v in Ro.from_matrix(l[:3,:3]).as_quat()]));N[hj].setdefault('children',[]).append(len(N)-1);S['joints'].append(len(N)-1);IB.append(np.linalg.inv(M))
    eR=Ro.from_matrix(EG);eL0={s:Ro.from_quat(N[-2 if s=='L' else -1]['rotation']) for s in'LR'}
    a=A[S['inverseBindMatrices']];drop.add(a['bufferView']);m=np.concatenate([ib,np.array(IB)]).transpose(0,2,1).astype('<f4');m[:nj]=acc(S['inverseBindMatrices']).reshape(-1,4,4);a.update(bufferView=view(m.tobytes()),count=len(m));a.pop('byteOffset',None)
    # ---- face
    V=yup(d['V']).astype(np.float32);F=d['F'];UV=d['UV'].astype(np.float32).copy();UV[...,1]=1-UV[...,1];CNf=d['CN'];CN=yup(CNf/np.linalg.norm(CNf,axis=-1,keepdims=True)).astype(np.float32);TN=np.concatenate([yup(TG[...,:3]),TG[...,3:]],-1);DP=yup(d['DP']);DN=yup(d['DN']);wn=[str(x) for x in d['wn']];W=d['SW'].astype(float);ji=np.array([nm.index(x) for x in wn]);W=np.concatenate([W,(d['part']==10)[:,None]*1.,(d['part']==11)[:,None]*1.],1);ji=np.r_[ji,nj,nj+1];o=np.argsort(-W,1,kind='stable')[:,:4];w4=np.take_along_axis(W,o,1);assert np.abs(W.sum(1)-w4.sum(1)).max()<1e-3;w4=w4/w4.sum(1,keepdims=True);j4=np.where(w4>0,ji[o],0);names=[str(x) for x in d['names']];pr=[];mats=[P['material'],len(J['materials'])]
    for mt in(0,1):
        f=np.where(d['MT']==mt)[0];c=np.concatenate([F[f].reshape(-1,1),np.round(np.concatenate([UV[f]*40000,CN[f]*3000,TN[f]*300],-1)).reshape(-1,9)],1);_,i0,inv=np.unique(c,axis=0,return_index=True,return_inverse=True);inv=inv.ravel();vi=F[f].reshape(-1)[i0];n_=CN[f].reshape(-1,3)[i0];tt=TN[f].reshape(-1,4)[i0].copy();tt[:,:3]-=n_*(tt[:,:3]*n_).sum(1,keepdims=True);bad=np.linalg.norm(tt[:,:3],axis=1)<1e-3;q=np.cross(n_,np.where(np.abs(n_[:,:1])<.8,[[1.,0,0]],[[0,1.,0]]));tt[bad,:3]=q[bad];tt[:,:3]/=np.linalg.norm(tt[:,:3],axis=1,keepdims=True);tt[:,3]=np.where(tt[:,3]<0,-1,1);ct=5123 if len(vi)<65536 else 5125
        pr.append(dict(attributes=dict(POSITION=new(V[vi],'VEC3',target=34962,mm=True),NORMAL=new(n_,'VEC3',target=34962),TEXCOORD_0=new(UV[f].reshape(-1,2)[i0],'VEC2',target=34962),TANGENT=new(tt,'VEC4',target=34962),JOINTS_0=new(j4[vi],'VEC4',5121,34962),WEIGHTS_0=new(w4[vi],'VEC4',target=34962)),indices=new(inv,'SCALAR',ct,34963),material=mats[mt],targets=[dict(POSITION=sparse(DP[i][vi]),NORMAL=sparse(DN[i][vi])) for i in range(len(names))]))
    J['meshes'].append(dict(name='UMBRAL_Face',primitives=pr,weights=[0.]*len(names),extras=dict(targetNames=names)));fn=len(N);N.append(dict(name='UMBRAL_Face',mesh=len(J['meshes'])-1,skin=N[bn]['skin']));[x['children'].append(fn) for x in N if bn in x.get('children',[])];(J['scenes'][0]['nodes'].append(fn) if bn in J['scenes'][0]['nodes'] else None)
    sm=J['textures'][0].get('sampler',0);ti=[]
    for n in('normal','color','orm'): J['images'].append(dict(bufferView=view(open(EXD+f'atlas_{n}.png','rb').read()),mimeType='image/png',name='UMBRAL_Face_'+n));J['textures'].append(dict(sampler=sm,source=len(J['images'])-1));ti.append(len(J['textures'])-1)
    J['materials'].append(dict(name='UMBRAL_FaceExtra',doubleSided=True,normalTexture=dict(index=ti[0]),pbrMetallicRoughness=dict(baseColorTexture=dict(index=ti[1]),metallicRoughnessTexture=dict(index=ti[2]))))
    # ---- clips
    done=[]
    if clips:
        C=json.load(open(clips));have={a['name'] for a in J.get('animations',[])};TM={};pos={k:i for i,k in enumerate(names)};cz=lambda x:np.concatenate([x[:1],x[-1:]]) if len(x)>2 and np.ptp(x,axis=0).max()==0 else x
        for c,q in C['clips'].items():
            if not re.match(rx,c): continue
            t=np.array(q['tiempos_s'],np.float32);w=np.zeros((len(t),len(names)),np.float32)
            for k_,v in q['formas'].items(): w[:,pos[k_]]=v
            still=np.ptp(w,axis=0).max()==0 and (q['ojos'] is None or max(np.ptp(np.array(v),axis=0).max() for v in q['ojos'].values())==0)
            if still: t=t[[0,-1]];w=w[[0,-1]]
            kt=t.tobytes();TM[kt]=TM.get(kt) if kt in TM else new(t[:,None],'SCALAR',mm=True);sa=[dict(input=TM[kt],interpolation='LINEAR',output=new(w.reshape(-1,1),'SCALAR'))];ch=[dict(sampler=0,target=dict(node=fn,path='weights'))]
            for s in'LR':
                if q['ojos'] is None and not c.startswith('Face_'): continue
                g=np.radians(np.array(q['ojos'][s] if q['ojos'] else [[0,0]]*len(q['tiempos_s'])));g=g[[0,-1]] if still or np.ptp(g,axis=0).max()==0 else g;R=Ro.from_rotvec(g[:,:1]*[[0,1.,0]])*Ro.from_rotvec(g[:,1:]*[[1.,0,0]]);r=eL0[s]*(eR.inv()*R*eR);r=r.as_quat();r*=np.where(np.cumprod(np.r_[1,np.sign((r[1:]*r[:-1]).sum(1))])<0,-1,1)[:,None];ti_=sa[0]['input']
                if len(g)!=len(t): t2=t[[0,-1]];k2=t2.tobytes();TM[k2]=TM.get(k2) if k2 in TM else new(t2[:,None],'SCALAR',mm=True);ti_=TM[k2]
                sa.append(dict(input=ti_,interpolation='LINEAR',output=new(r,'VEC4')));ch.append(dict(sampler=len(sa)-1,target=dict(node=[i for i,x in enumerate(N) if x.get('name')=='Eye_'+s][0],path='rotation')))
            if c in have:   # the face goes inside the body clip (and its _InPlace copy)
                for an in J['animations']:
                    if an['name'] in(c,c+'_InPlace'):
                        o_=len(an['samplers']);an['channels']=[q_ for q_ in an['channels'] if N[q_['target']['node']].get('name') not in('Eye_L','Eye_R')]+[dict(sampler=q_['sampler']+o_,target=q_['target']) for q_ in ch];an['samplers']+=sa
            else: J.setdefault('animations',[]).append(dict(name=c,channels=ch,samplers=sa))
            done.append(c)
    # ---- write
    used=[i for i in range(len(views)) if i not in drop];mp={o_:i for i,o_ in enumerate(used)};bv=[];bb=bytearray()
    for i in used: v=dict(J['bufferViews'][i]);bb+=b'\0'*(-len(bb)%4);v['byteOffset']=len(bb);v['byteLength']=len(views[i]);bb+=views[i];bv.append(v)
    for a in A:
        if 'bufferView' in a: a['bufferView']=mp[a['bufferView']]
        if 'sparse' in a: [a['sparse'][k_].__setitem__('bufferView',mp[a['sparse'][k_]['bufferView']]) for k_ in('indices','values')]
    for im in J['images']: im['bufferView']=mp[im['bufferView']]
    J['bufferViews']=bv;bb+=b'\0'*(-len(bb)%4);J['buffers']=[dict(byteLength=len(bb))];j=json.dumps(J,separators=(',',':')).encode();j+=b' '*(-len(j)%4);open(out,'wb').write(b'glTF'+struct.pack('<II',2,28+len(j)+len(bb))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(bb),0x004E4942)+bb)
    print('OK',os.path.basename(out),'cuerpo',len(u),'vertices, cara',[A[p['attributes']['POSITION']]['count'] for p in pr],'vertices',[A[p['indices']]['count']//3 for p in pr],'triangulos |',len(done),'clips de cara |',round(os.path.getsize(src)/1e6,2),'->',round(os.path.getsize(out)/1e6,2),'MB')
if __name__=='__main__': main(*sys.argv[1:])
