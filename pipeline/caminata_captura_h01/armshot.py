"""stills of armed clips without baking. armshot.py out.png W angles z dist clip:frame ...   (FX=1 follows the character)"""
import sys;sys.path.insert(0,'/home/claude/scripts')
from rcommon import *;import numpy as np,os
from mathutils import Matrix
from PIL import Image
import props2
out,Wd,an,z,dist,*cl=sys.argv[1:];Wd=int(Wd);z=float(z);dist=float(dist);an=[float(a) for a in an.split(',')];bpy.ops.wm.open_mainfile(filepath='/home/claude/work/base_2k.blend');asp=float(os.environ.get('ASP','1.5'));sc=studio(Wd,int(Wd*asp),int(os.environ.get('SP','20')));ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];ob.animation_data_clear()
bpy.ops.mesh.primitive_plane_add(size=12);m=bpy.data.materials.new('f');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.25,.27,.29,1);bpy.context.object.data.materials.append(m)
area((2,-3,3.2),(0,0,1),240,1.5,(1,.95,.88));area((-2.5,2,2.6),(0,0,1),190,1.5,(.7,.85,1));area((-2.2,-2.4,1.4),(0,0,1),60,2)
P={'P':props2.make('pistol'),'S':props2.make('shotgun')};EX={k:props2.make(k)[0] for k in('cargador','cartucho')};B=ob.data.bones;rest={b.name:np.array(b.matrix_local) for b in B};par={b.name:b.parent.name if b.parent else None for b in B};D={}
im=Image.new('RGB',(Wd*len(cl),int(Wd*asp)*len(an)));T=f'/tmp/_a{os.getpid()}.png';foc=os.environ.get('FOCUS')
def setpose(d,f):
    N=[str(x) for x in d['names']];M={n:np.eye(4) for n in N}
    for i,n in enumerate(N): M[n][:3,:3]=d['G'][f,i];M[n][:3,3]=d['H'][f,i]
    for n in N:
        p=par[n];l=np.linalg.inv(rest[n])@M[n] if p is None else np.linalg.inv(np.linalg.inv(rest[p])@rest[n])@np.linalg.inv(M[p])@M[n];pb=ob.pose.bones[n];pb.rotation_mode='QUATERNION';pb.matrix_basis=Matrix(l)
    bpy.context.view_layer.update();return M
for i,c in enumerate(cl):
    k,f=c.rsplit(':',1)
    if k not in D: D[k]=np.load(k if k.endswith('.npz') else f'/home/claude/work/arm/{k}.npz')
    M=setpose(D[k],int(f));kind='S' if 'Shotgun' in k.split('/')[-1] else 'P'
    for q in P:
        for o in P[q]: o.hide_render=q!=kind or bool(os.environ.get('NOPROP'));o.matrix_world=ob.matrix_world@Matrix(M['WeaponSocket_R'])
    for q,o in EX.items():
        o.hide_render=not('obj' in D[k].files and str(D[k]['obj'])==q and bool(D[k]['objV'][int(f)]))
        if not o.hide_render: m=np.eye(4);m[:3,:3]=D[k]['objR'][int(f)];m[:3,3]=D[k]['objP'][int(f)];o.matrix_world=ob.matrix_world@Matrix(m.tolist())
    if 'slide' in D[k].files: P[kind][1].matrix_world=ob.matrix_world@Matrix(M['WeaponSocket_R'])@Matrix.Translation((0,float(D[k]['slide'][int(f)]),0))
    h=M['Hips'][:3,3] if not foc else M[foc][:3,3]
    for j,a in enumerate(an):
        cm=cam(a,dist,z if not foc else h[2],60,4 if not foc else 8,(h[0],h[1]));sc.camera=cm;sc.render.filepath=T;bpy.ops.render.render(write_still=True);im.paste(Image.open(T).convert('RGB'),(Wd*i,int(Wd*asp)*j))
im.save(out)
