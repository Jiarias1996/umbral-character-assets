import sys;import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
import bmesh
reset();m=import_glb(sys.argv[-3]);H=2.2;normalize_height(m,H);out=sys.argv[-1];cut=float(sys.argv[-2])
mat=bpy.data.materials.new('g');mat.use_nodes=True;nt=mat.node_tree;nt.nodes.clear();e=nt.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(0,1,1,1);e.inputs[1].default_value=3;o=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(e.outputs[0],o.inputs[0])
def grid(plane):
    for i in range(-10,24):
        if plane=='yz':
            bpy.ops.mesh.primitive_cube_add(size=1,location=(-1.2,0,i*0.1));c=bpy.context.object;c.scale=(0.001,3,0.002 if i%5 else 0.005)
            bpy.ops.mesh.primitive_cube_add(size=1,location=(-1.2,i*0.1,1.1));c2=bpy.context.object;c2.scale=(0.001,0.002 if i%5 else 0.005,3)
        else:
            bpy.ops.mesh.primitive_cube_add(size=1,location=(0,1.2,i*0.1));c=bpy.context.object;c.scale=(3,0.001,0.002 if i%5 else 0.005)
            bpy.ops.mesh.primitive_cube_add(size=1,location=(i*0.1,1.2,1.1));c2=bpy.context.object;c2.scale=(0.002 if i%5 else 0.005,0.001,3)
        c.data.materials.append(mat);c2.data.materials.append(mat)
base=m.copy();base.data=m.data.copy()
def keep(ob,fn):
    bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if not fn(v.co)],context='VERTS');bm.to_mesh(ob.data);bm.free()
grid('xz');shoot((0.05,0,1.1),2.4,0,out+'_front.png',res=800)
for o in list(bpy.data.objects):
    if o.name.startswith('Cube'): bpy.data.objects.remove(o)
grid('yz')
keep(m,lambda c:c.x>cut);shoot((0,0,1.1),2.4,90,out+'_sideL.png',res=800)
m.data=base.data.copy();keep(m,lambda c:c.x<=cut);shoot((0,0,1.1),2.4,90,out+'_sideR.png',res=800)
