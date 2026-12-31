import sys;import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1])
ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];m=[o for o in bpy.data.objects if o.type=='MESH' and o.parent==ob][0]
names=[g.name for g in m.vertex_groups];N=len(m.data.vertices);W=np.zeros((N,len(names)))
for v in m.data.vertices:
    for g in v.groups: W[v.index,g.group]=g.weight
co=verts_np(m);d=W.argmax(1)
for j,n in enumerate(names):
    s=d==j
    if s.sum(): print("C",n,s.sum(),np.round(np.percentile(co[s],[5,50,95],axis=0),2).tolist())
