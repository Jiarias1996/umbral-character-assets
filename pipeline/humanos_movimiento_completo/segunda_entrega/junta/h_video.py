"""plays the delivered GLBs themselves (not the working files) and renders the tiles of one human.
h_video.py NN outdir plan.json      plan: [{id, clips:[...], face, view, w, h, frames}]"""
import bpy,sys,os,json,struct,re,numpy as np
from mathutils import Matrix,Vector
sys.path.insert(0,'/home/claude/scripts')
from scipy.spatial.transform import Rotation as Ro
n,OUT,plan=sys.argv[1:4];PL=json.load(open(plan));only=sys.argv[4] if len(sys.argv)>4 else '.'
O='/home/claude/work/F/out/';F={k:O+f'humano_{n}_{v}.glb' for k,v in dict(loco='locomocion',pis='pistola',esc='escopeta').items()}
A4=np.eye(4);A4[:3,:3]=[[1,0,0],[0,0,1],[0,-1,0]];T={5126:('<f4',1.),5123:('<u2',1.),5121:('u1',1.),5122:('<i2',32767.)}
class Glb:
    def __init__(s,p):
        b=open(p,'rb').read();k=struct.unpack('<I',b[12:16])[0];s.J=json.loads(b[20:20+k]);s.B=b[28+k:];s.N=s.J['nodes'];s.par={c:i for i,x in enumerate(s.N) for c in x.get('children',[])};s.AN={a['name']:a for a in s.J.get('animations',[])};s.b=b;s.k=k
        s.jn=s.J['skins'][0]['joints'];s.ord=[];
        def add(i):
            if i in s.ord: return
            if i in s.par and s.par[i] in s.jn: add(s.par[i])
            s.ord.append(i)
        for i in s.jn: add(i)
        s.nm={i:s.N[i]['name'] for i in s.jn}
    def acc(s,i):
        a=s.J['accessors'][i];v=s.J['bufferViews'][a['bufferView']];c={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];t,d=T[a['componentType']];return np.frombuffer(s.B,t,a['count']*c,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c)/d
    def dur(s,k): return max(s.acc(x['input'])[-1,0] for x in s.AN[k]['samplers'])
    def tr(s,k):
        o={}
        for c in s.AN[k]['channels']: q=s.AN[k]['samplers'][c['sampler']];o[c['target'].get('node'),c['target']['path']]=(s.acc(q['input'])[:,0],s.acc(q['output']))
        return o
    def pose(s,tr_,t,extra={}):
        M={}
        for i in s.ord:
            x=s.N[i];q=extra.get((i,'rotation')) if (i,'rotation') in extra else tr_.get((i,'rotation'));p=tr_.get((i,'translation'));r=smp(q,t,True) if q else x.get('rotation',[0,0,0,1]);v=smp(p,t) if p else x.get('translation',[0,0,0]);m=np.eye(4);m[:3,:3]=Ro.from_quat(r).as_matrix();m[:3,3]=v;M[i]=M[s.par[i]]@m if s.par.get(i) in M else m
        return M
def smp(c,t,q=False):
    a,b=c;j=int(np.clip(np.searchsorted(a,t,'right')-1,0,max(len(a)-2,0)));
    if len(a)==1: return b[0]
    u=np.clip((t-a[j])/(a[j+1]-a[j]),0,1);x,y=b[j],b[j+1]
    if q and x@y<0: y=-y
    v=x*(1-u)+y*u;return v/np.linalg.norm(v) if q else v
G={k:Glb(p) for k,p in F.items()};L=G['loco']
# scene: the body of the file, without its animations
bpy.ops.wm.read_factory_settings(use_empty=True);J=dict(L.J);J.pop('animations',None);j=json.dumps(J).encode();j+=b' '*(-len(j)%4);tmp=f'/tmp/vid_{n}_{os.getpid()}.glb';open(tmp,'wb').write(b'glTF'+struct.pack('<II',2,20+len(j)+len(L.b)-20-L.k)+struct.pack('<I',len(j))+b'JSON'+j+L.b[20+L.k:]);bpy.ops.import_scene.gltf(filepath=tmp,bone_heuristic='BLENDER');os.remove(tmp)
ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];face=[o for o in bpy.data.objects if o.type=='MESH' and o.data.shape_keys];face=face[0] if face else None;PB=ob.pose.bones;rest={b.name:np.array(b.matrix_local) for b in ob.data.bones};pr={b.name:b.parent.name if b.parent else None for b in ob.data.bones}
for o in list(bpy.data.objects):
    if o.type=='MESH' and o.parent!=ob and not any(m.type=='ARMATURE' for m in o.modifiers): bpy.data.objects.remove(o)
M0=L.pose({},0);Zr=None;IB={}
ib=L.J['accessors'][L.J['skins'][0]['inverseBindMatrices']];v=L.J['bufferViews'][ib['bufferView']];ibm=np.frombuffer(L.B,'<f4',ib['count']*16,v.get('byteOffset',0)+ib.get('byteOffset',0)).reshape(-1,4,4).transpose(0,2,1);Ai=np.linalg.inv(A4)
C={L.nm[i]:np.linalg.inv(Ai@np.linalg.inv(ibm[k].astype(float)))@rest[L.nm[i]] for k,i in enumerate(L.jn)}
from props2 import make
PR={k:make(k) for k in('pistol','shotgun')};
bpy.ops.import_scene.gltf(filepath='/mnt/project-files/umbral-piloto/combate_y_capsula/cuchillo_de_prueba.glb');KN=[o for o in bpy.context.selected_objects if o.type=='MESH'];KL={o.name:np.array(o.matrix_world) for o in KN}
for o in KN: o.parent=None;o.rotation_mode='QUATERNION'
sc=bpy.context.scene
sc.render.engine='CYCLES';sc.cycles.samples=int(os.environ.get("SPP","8"));sc.cycles.use_denoising=True;sc.cycles.denoiser='OPENIMAGEDENOISE';sc.cycles.max_bounces=2;sc.render.threads_mode='FIXED';sc.render.threads=int(os.environ.get('TH','1'));sc.render.use_persistent_data=True;sc.view_settings.view_transform='Standard';sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=94
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.42,.45,.5,1);w.node_tree.nodes['Background'].inputs[1].default_value=.75
sun=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));sun.data.energy=2.6;sun.data.angle=.15;sun.rotation_euler=(.75,.15,.6);sc.collection.objects.link(sun)
bpy.ops.mesh.primitive_plane_add(size=80);fl=bpy.context.object;m=bpy.data.materials.new('f');m.use_nodes=True;nt=m.node_tree;ck=nt.nodes.new('ShaderNodeTexChecker');gc=nt.nodes.new('ShaderNodeNewGeometry');ck.inputs['Scale'].default_value=2;ck.inputs['Color1'].default_value=(.16,.17,.19,1);ck.inputs['Color2'].default_value=(.20,.212,.235,1);nt.links.new(gc.outputs['Position'],ck.inputs['Vector']);nt.links.new(ck.outputs['Color'],nt.nodes['Principled BSDF'].inputs['Base Color']);nt.nodes['Principled BSDF'].inputs['Roughness'].default_value=.9;fl.data.materials.append(m)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam
def setup(g,tr_,t,base,ft):
    ex={}
    for (i,p),c in (ft or {}).items():
        if p=='rotation': ex[L.nm[i]]=c
    M=g.pose(tr_,t,{(i,'rotation'):ex[g.nm[i]] for i in g.jn if g.nm[i] in ex});W={g.nm[i]:base@Ai@M[i] for i in M};Pm={k:W[k]@C[k] for k in W}
    for b in PB:
        k=b.name;p=pr[k];x=np.linalg.inv(rest[k])@Pm[k] if p is None else np.linalg.inv(np.linalg.inv(rest[p])@rest[k])@np.linalg.inv(Pm[p])@Pm[k];b.matrix_basis=Matrix(x.tolist())
    return W
LOOK=dict(f=(0,-1,.12),q=(.62,-.78,.16),s=(1,0,.06),z=(-1,0,.06),b=(0,1,.12),k=(.35,-.94,.02))
for e in PL:
    if not re.match(only,e['id']): continue
    d=f"{OUT}/{e['id']}/{n}";os.makedirs(d,exist_ok=True);kind=e.get('arma','loco');g=G[kind];CL=[(c if c in g.AN else c.replace('Right','Left')) for c in e['clips']];TR={k:g.tr(k) for k in set(CL)};DU={k:float(g.dur(k)) for k in set(CL)};sc.render.resolution_x,sc.render.resolution_y=e['w'],e['h'];cam.data.lens_unit='FOV';cam.data.sensor_fit='VERTICAL';cam.data.angle=np.radians(24)
    for k,os_ in PR.items():
        for o in os_: o.hide_render=not((kind=='pis' and k=='pistol') or (kind=='esc' and k=='shotgun'))
    for o in KN: o.hide_render=not e.get('cuchillo')
    FC=L.tr(e['face']) if e.get('face') else None;FD=float(L.dur(e['face'])) if FC else 0
    names=L.J['meshes'][L.N[[i for i,x in enumerate(L.N) if x.get('name')=='UMBRAL_Face'][0]]['mesh']]['extras']['targetNames'];KB=face.data.shape_keys.key_blocks
    base=np.eye(4);ci=0;vel=None;
    if e.get('loop') and len(CL)==1:   # the camera goes at his mean speed
        q=[(Ai@g.pose(TR[CL[0]],x)[g.ord[0]])[:3,3] for x in(0,DU[CL[0]])];vel=(q[1]-q[0])/DU[CL[0]];hp=[i for i in g.jn if g.nm[i]=='Hips'][0];c0=np.mean([(Ai@g.pose(TR[CL[0]],x)[hp])[:3,3]-vel*x for x in np.linspace(0,DU[CL[0]],12)],0)
    t0=0.;prev=None;rng=None;cen=None
    import time;tc=[0,0]
    for fr in range(e['frames']):
        t_0=time.time()
        t=fr/30-t0+e.get('t0',0)
        while t>=DU[CL[ci]]-1e-4 and (ci<len(CL)-1 or e.get('loop')):
            k=CL[ci];a=Ai@g.pose(TR[k],DU[k])[g.ord[0]];ci=(ci+1)%len(CL);b=Ai@g.pose(TR[CL[ci]],0)[g.ord[0]];base=base@a@np.linalg.inv(b);t0+=DU[k];t=fr/30-t0+e.get('t0',0)
        k=CL[ci];t=min(t,DU[k]);W=setup(g,TR[k],t,base,FC)
        if FC:
            ft=(fr/30)%FD if FD>0 else 0;wt=[c for (i,p),c in FC.items() if p=='weights'][0];wv=np.asarray(wt[1]).reshape(len(wt[0]),-1);x=smp((wt[0],wv),ft)
            for a_,v_ in zip(names,x): KB[a_].value=float(np.clip(v_,0,1))
        for kk,os_ in PR.items():
            for o in os_: o.matrix_world=Matrix(W['WeaponSocket_R'].tolist())
        for o in KN: o.matrix_world=Matrix((W['WeaponSocket_R']@A4@KL[o.name]).tolist())
        c=W['Hips'][:3,3].copy() if e.get('sigue')!='cabeza' else W['Head'][:3,3].copy()
        if e.get('sigue')=='cabeza': tg=c+[0,-.02,.075];dist=e.get('dist',1.15);hd=W['Head'];yw=0
        else:
            rt=W['Root'][:3,3];cen=(c0+(rt-c0)*0+vel*(fr/30) if vel is not None else (c if cen is None else cen*.82+c*.18));tg=np.array([cen[0],cen[1],e.get('zc',.88)]);dist=e.get('dist',5.0)
        l=np.array(LOOK[e['view']]);l=l/np.linalg.norm(l);pos=tg+l*dist;cam.location=pos.tolist();cam.rotation_euler=Vector((-l).tolist()).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=f'{d}/{fr:04d}.jpg'
        if os.path.exists(sc.render.filepath) and not os.environ.get('REDO'): continue
        t_1=time.time();bpy.ops.render.render(write_still=True);tc[0]+=t_1-t_0;tc[1]+=time.time()-t_1
    for kb in KB[1:]: kb.value=0
    print('LISTO',n,e['id'],'pose',round(tc[0]/e['frames'],3),'dibujo',round(tc[1]/e['frames'],3),flush=True)
