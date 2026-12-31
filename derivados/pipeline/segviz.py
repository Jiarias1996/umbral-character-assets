import sys,colorsys;import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
bpy.ops.wm.open_mainfile(filepath=sys.argv[-3]);out=sys.argv[-2];H=float(sys.argv[-1])
ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];m=[o for o in bpy.data.objects if o.type=='MESH' and o.parent==ob][0]
names=[g.name for g in m.vertex_groups];N=len(m.data.vertices);W=np.zeros((N,len(names)))
for v in m.data.vertices:
    for g in v.groups: W[v.index,g.group]=g.weight
cols=np.array([colorsys.hsv_to_rgb((i*0.618)%1,0.75,0.95) for i in range(len(names))])
C=W@cols
attr=m.data.color_attributes.new('seg','FLOAT_COLOR','POINT')
for i in range(N): attr.data[i].color=(*C[i],1)
mat=bpy.data.materials.new('segm');mat.use_nodes=True;nt=mat.node_tree;bs=nt.nodes['Principled BSDF'];at=nt.nodes.new('ShaderNodeAttribute');at.attribute_name='seg';nt.links.new(at.outputs['Color'],bs.inputs['Base Color'])
m.data.materials.clear();m.data.materials.append(mat)
for a in (0,90,180,270): shoot((0.1,0.1,H/2),H*1.1,a,f"{out}_{a}.png",elev_deg=10,res=360)
