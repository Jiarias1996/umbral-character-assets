import bpy,sys,math,mathutils,os
src,out=sys.argv[-2],sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
obs=[o for o in bpy.context.scene.objects if o.type=='MESH']
pts=[o.matrix_world@mathutils.Vector(c) for o in obs for c in o.bound_box]
mn=mathutils.Vector([min(p[i] for p in pts) for i in range(3)]);mx=mathutils.Vector([max(p[i] for p in pts) for i in range(3)])
c=(mn+mx)/2;sz=max(mx-mn)
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=12;sc.cycles.device='CPU';sc.cycles.use_denoising=False
sc.render.resolution_x=sc.render.resolution_y=360;sc.render.film_transparent=False
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(0.35,0.35,0.38,1)
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));sc.collection.objects.link(cam);sc.camera=cam
cam.data.type='ORTHO';cam.data.ortho_scale=sz*1.1
L=bpy.data.objects.new('sun',bpy.data.lights.new('sun','SUN'));L.data.energy=3;sc.collection.objects.link(L);L.rotation_euler=(math.radians(50),0,math.radians(30))
# blender: Z up after import
for name,ang in [('front',0),('side',90),('back',180)]:
    a=math.radians(ang);d=mathutils.Vector((math.sin(a),-math.cos(a),0))
    cam.location=c+d*sz*3;cam.rotation_euler=(d*-1).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=f"{out}_{name}.png";bpy.ops.render.render(write_still=True)
print("DIMS",tuple(round(v,3) for v in (mx-mn)))
