import sys;import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
reset();m=import_glb(sys.argv[-3]);H=float(sys.argv[-2]);normalize_height(m,H);out=sys.argv[-1]
v=verts_np(m);mn=v.min(0);mx=v.max(0)
mat=bpy.data.materials.new('g');mat.use_nodes=True;nt=mat.node_tree;nt.nodes.clear();e=nt.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(0,1,1,1);e.inputs[1].default_value=3;o=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(e.outputs[0],o.inputs[0])
mat2=bpy.data.materials.new('g2');mat2.use_nodes=True;nt=mat2.node_tree;nt.nodes.clear();e=nt.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(1,0.2,0.2,1);e.inputs[1].default_value=4;o=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(e.outputs[0],o.inputs[0])
L=3.2
def line(loc,sc,major):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);c=bpy.context.object;c.scale=sc;c.data.materials.append(mat2 if major else mat);return c
def grid(plane,off):
    objs=[]
    for i in range(-16,30):
        g=i*0.1;maj=(i%5==0);w=0.004 if maj else 0.0015
        if plane=='xz':
            objs.append(line((0,off,g),(L,0.001,w),maj));objs.append(line((g,off,1.5),(w,0.001,L),maj))
        elif plane=='yz':
            objs.append(line((off,0,g),(0.001,L,w),maj));objs.append(line((off,g,1.5),(0.001,w,L),maj))
        else:
            objs.append(line((0,g,off),(L,w,0.001),maj));objs.append(line((g,0,off),(w,L,0.001),maj))
    return objs
S=max(mx[0]-mn[0],mx[1]-mn[1],H)*1.08
for name,plane,off,ang,el,c in (('front','xz',mx[1]+0.3,0,0,(0,0,H/2)),('side','yz',mn[0]-0.3,90,0,(0,0,H/2)),('top','xy',-0.01,0,89.9,(0,0,0))):
    objs=grid(plane,off);shoot(c,S,ang,f"{out}_{name}.png",elev_deg=el,res=900)
    for o in objs: bpy.data.objects.remove(o)
print("SCALE px_per_m",900/S,"center front x0 z",H/2,"S",S)
