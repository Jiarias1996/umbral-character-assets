"""quick look: h_show.py out.png NN[:style json] 'clip:frame:view' ...   poses made on the spot by h_rt (view: s side, f front, q three quarters, b back). clip may be a full path"""
import bpy,sys,os,math,json;sys.path.insert(0,'/home/claude/scripts');import numpy as np
from h_rt import *
import h_estilos,h_arm
out=sys.argv[1];n=sys.argv[2];items=sys.argv[3:];T=target(n);S=base();SZ=(int(os.environ.get('SW','230')),int(os.environ.get('SH','300')))
bpy.ops.wm.open_mainfile(filepath='/home/claude/work/FC/base_2k_cara.blend' if n=='01' else f'{HW}{n}/base_2k_cara.blend');ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];me=[o for o in bpy.data.objects if o.type=='MESH' and o.parent==ob][0];me.modifiers.clear();V=T.v;W=T.W
for o in list(bpy.data.objects):
    if o.type in('LIGHT','CAMERA') or (o.type=='MESH' and o!=me): bpy.data.objects.remove(o)
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=int(os.environ.get('SA','6'));s.cycles.use_denoising=True;s.render.threads_mode='FIXED';s.render.threads=int(os.environ.get('TH','2'));s.render.use_persistent_data=False
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.62,.66,.7,1);w.node_tree.nodes['Background'].inputs[1].default_value=.9
l=bpy.data.lights.new('l','SUN');l.energy=2.6;lo=bpy.data.objects.new('l',l);lo.rotation_euler=(math.radians(45),0,math.radians(-30));s.collection.objects.link(lo)
bpy.ops.mesh.primitive_plane_add(size=40);c=bpy.data.cameras.new('c');c.type='ORTHO';co=bpy.data.objects.new('c',c);s.collection.objects.link(co);s.camera=co;s.render.resolution_x,s.render.resolution_y=SZ
from PIL import Image,ImageDraw
from props2 import make
PR={k:make(k) for k in('pistol','shotgun')} if any('Pistol' in i or 'Shotgun' in i for i in items) else {}
def props(c_,G,H,f):
    from mathutils import Matrix
    for k,os_ in PR.items():
        on=('Pistol' in c_)==(k=='pistol') and ('Pistol' in c_ or 'Shotgun' in c_);M=np.eye(4);i=T.I['WeaponSocket_R'];M[:3,:3]=G[f,i];M[:3,3]=H[f,i]
        for o in os_: o.hide_render=not on;o.matrix_world=Matrix(M.tolist())
cols=int(os.environ.get('COLS',str(min(len(items),8))));sheet=Image.new('RGB',(cols*SZ[0],-(-len(items)//cols)*SZ[1]));cache={}
for q,it in enumerate(items):
    c_,f,v=it.rsplit(':',2)
    if c_ not in cache:
        d=np.load(c_ if '/' in c_ else next(p for p in(f'/home/claude/work/M/cmp/{c_}.npz',f'/home/claude/work/N/arm/{c_}.npz',f'/home/claude/work/PK/{c_}.npz') if os.path.exists(p)));d={k:d[k] for k in d.files}
        if '/H/' in c_: G,H=d['G'].astype(float),d['H'].astype(float)
        elif os.environ.get('RAW'): G,H=d['G'].astype(float),d['H'].astype(float)
        elif c_.startswith(('Pistol','Shotgun')): G,H,inf=h_arm.armed(d,T,h_estilos.E.get(n,{}),c_,h_arm.eye(T,n));print(n,c_,{k:v for k,v in inf.items() if k in('al','w1','w2','saca','ojo')})
        else: G,H,_=retarget(d,T,h_estilos.E.get(n,{}) if not os.environ.get('NOST') else {})
        cache[c_]=(G,H)
    G,H=cache[c_];f=int(float(f)*(len(G)-1)) if '.' in f else min(int(f),len(G)-1);M=G[f]@np.swapaxes(T.RR,1,2);P=sum(W[:,i:i+1]*((V-T.RH[i])@M[i].T+H[f,i]) for i in range(len(T.N)) if W[:,i].any());me.matrix_world=np.eye(4).tolist() if 0 else me.matrix_world
    props(c_,G,H,f);me.data.vertices.foreach_set('co',P.ravel().astype(np.float32));me.data.update();ctr=H[f,1];az={'s':90,'f':0,'q':35,'b':180,'z':-90,'t':0}[v];a=math.radians(az);zc=float(os.environ.get('ZC','.86'));co.location=(ctr[0]+math.sin(a)*8,ctr[1]-math.cos(a)*8,zc+1.1);co.rotation_euler=(math.pi/2-math.atan(1.1/8),0,a);c.ortho_scale=float(os.environ.get('SC','2.15'))
    if v=='t': co.location=(ctr[0],ctr[1],9);co.rotation_euler=(0,0,0)
    s.render.filepath=f'/tmp/hs_{os.getpid()}.png';bpy.ops.render.render(write_still=True);im=Image.open(s.render.filepath).convert('RGB');ImageDraw.Draw(im).text((4,3),f'{n} {os.path.basename(c_)[:-4] if "/" in c_ else c_} {f}{v}',fill=(20,20,20));sheet.paste(im,(q%cols*SZ[0],q//cols*SZ[1]))
sheet.save(out);print('OK',out)
