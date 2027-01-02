import sys;import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
reset();m=import_glb(sys.argv[-3]);H=float(sys.argv[-2]);normalize_height(m,H);out=sys.argv[-1]
# grid lines every 0.1m as thin emissive bars
mat=bpy.data.materials.new('g');mat.use_nodes=True;nt=mat.node_tree;nt.nodes.clear();e=nt.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(0,1,1,1);e.inputs[1].default_value=2;o=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(e.outputs[0],o.inputs[0])
for i in range(0,int(H*10)+2):
    for axis,loc,sc in (('x',(0,0.5,i*0.1),(1.6,0.001,0.0015)),('y',(0.5,0,i*0.1),(0.001,1.6,0.0015))):
        bpy.ops.mesh.primitive_cube_add(size=1,location=loc);c=bpy.context.object;c.scale=sc;c.data.materials.append(mat)
for i in range(-8,9):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(i*0.1,0.6,H/2));c=bpy.context.object;c.scale=(0.0015,0.001,H*1.1);c.data.materials.append(mat)
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0.6,i*0.1,H/2));c=bpy.context.object;c.scale=(0.001,0.0015,H*1.1);c.data.materials.append(mat)
v=verts_np(m);print("BBOX",v.min(0).round(3),v.max(0).round(3))
shoot((0,0,H/2),H*1.15,0,out+'_front.png',res=600)
shoot((0,0,H/2),H*1.15,90,out+'_side.png',res=600)
shoot((0,0,H/2),H*1.15,0,out+'_top.png',elev_deg=89.5,res=600)
