import sys;sys.path.insert(0,'/home/claude/scripts')
from rcommon import *
import os;FX=float(os.environ.get('FX','0'));TMP=f'/tmp/_s{os.getpid()}.png'
blend,act,frames,angs,out=sys.argv[1:6];z=float(sys.argv[6]) if len(sys.argv)>6 else .88;dist=float(sys.argv[7]) if len(sys.argv)>7 else 4.4;W=int(sys.argv[8]) if len(sys.argv)>8 else 300
bpy.ops.wm.open_mainfile(filepath=blend);sc=studio(W,int(W*1.7),24)
ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
if act!='REST': ob.animation_data.action=bpy.data.actions[act]
else: ob.data.pose_position='REST'
bpy.ops.mesh.primitive_plane_add(size=12);m=bpy.data.materials.new('f');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.25,.27,.29,1);bpy.context.object.data.materials.append(m)
from PIL import Image
fr=[int(x) for x in frames.split(',')];an=[float(a) for a in angs.split(',')];im=Image.new('RGB',(W*len(fr),int(W*1.7)*len(an)))
k=area((2,-3,3.2),(0,0,1),220,1.5,(1,.95,.88));r=area((-2.5,2,2.6),(0,0,1),160,1.5,(.7,.85,1))
cams=[cam(a,dist,z,60) for a in an]
for i,f in enumerate(fr):
    sc.frame_set(f);h=ob.matrix_world@ob.pose.bones['Hips'].head
    for j,c in enumerate(cams):
        base=c.location.copy();c.location=base+Vector((h.x*FX,h.y-.039,0));sc.camera=c;sc.render.filepath=TMP;bpy.ops.render.render(write_still=True);c.location=base
        im.paste(Image.open(TMP).convert('RGB'),(W*i,int(W*1.7)*j))
im.save(out)
