import bpy,bmesh
from mathutils import Vector,Matrix
def _box(bm,lo,hi):
    r=bmesh.ops.create_cube(bm,size=1.0);vs=r['verts']
    c=[(lo[i]+hi[i])/2 for i in range(3)];sz=[hi[i]-lo[i] for i in range(3)]
    for v in vs: v.co=Vector((c[0]+v.co.x*sz[0],c[1]+v.co.y*sz[1],c[2]+v.co.z*sz[2]))
def make(kind):
    me=bpy.data.meshes.new(kind);bm=bmesh.new()
    if kind=='pistol':
        _box(bm,(-0.014,-0.022,-0.075),(0.014,0.012,0.022));_box(bm,(-0.013,-0.035,0.022),(0.013,0.16,0.056));_box(bm,(-0.006,0.005,-0.02),(0.006,0.045,0.0))
    else:
        _box(bm,(-0.02,-0.05,0.0),(0.02,0.17,0.07));_box(bm,(-0.012,0.17,0.035),(0.012,0.74,0.06));_box(bm,(-0.011,0.17,0.012),(0.011,0.62,0.032))
        _box(bm,(-0.022,0.22,0.0),(0.022,0.38,0.045));_box(bm,(-0.016,-0.33,-0.07),(0.016,-0.05,0.05));_box(bm,(-0.014,-0.06,-0.09),(0.014,0.0,0.0))
    bm.to_mesh(me);bm.free();o=bpy.data.objects.new('PROP_'+kind,me);bpy.context.scene.collection.objects.link(o)
    mat=bpy.data.materials.new('propmat');mat.use_nodes=True;mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(0.6,0.35,0.05,1);me.materials.append(mat);return o
