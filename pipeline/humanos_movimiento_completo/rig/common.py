import bpy,math,mathutils,numpy as np
from mathutils import Vector
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def import_glb(src):
    bpy.ops.import_scene.gltf(filepath=src)
    m=[o for o in bpy.context.scene.objects if o.type=='MESH'][0]
    # unparent/apply
    bpy.context.view_layer.objects.active=m
    for o in bpy.context.scene.objects: o.select_set(o==m)
    if m.parent:
        mw=m.matrix_world.copy();m.parent=None;m.matrix_world=mw
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    for o in list(bpy.context.scene.objects):
        if o!=m: bpy.data.objects.remove(o)
    return m
def verts_np(m):
    a=np.empty(len(m.data.vertices)*3);m.data.vertices.foreach_get('co',a);return a.reshape(-1,3)
def normalize_height(m,H):
    v=verts_np(m);mn=v.min(0);mx=v.max(0)
    s=H/(mx[2]-mn[2])
    c=(mn+mx)/2
    m.location=(-c[0]*s,-c[1]*s,-mn[2]*s);m.scale=(s,s,s)
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
def setup_render(res=480,samples=16):
    sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=samples;sc.cycles.device='CPU';sc.cycles.use_denoising=False
    sc.render.resolution_x=sc.render.resolution_y=res
    w=bpy.data.worlds.get('w') or bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(0.35,0.35,0.38,1);w.node_tree.nodes['Background'].inputs[1].default_value=0.8
    if 'cam' not in bpy.data.objects:
        cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));sc.collection.objects.link(cam);sc.camera=cam
        L=bpy.data.objects.new('key',bpy.data.lights.new('key','SUN'));L.data.energy=3.5;sc.collection.objects.link(L);L.rotation_euler=(math.radians(55),0,math.radians(35))
        L2=bpy.data.objects.new('rim',bpy.data.lights.new('rim','SUN'));L2.data.energy=1.5;sc.collection.objects.link(L2);L2.rotation_euler=(math.radians(60),0,math.radians(200))
    return bpy.data.objects['cam']
def shoot(center,size,ang_deg,path,elev_deg=0,ortho=True,res=None):
    cam=setup_render() if res is None else setup_render(res)
    sc=bpy.context.scene
    a=math.radians(ang_deg);e=math.radians(elev_deg)
    d=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
    cam.data.type='ORTHO' if ortho else 'PERSP';cam.data.ortho_scale=size;cam.data.lens=50
    cam.location=Vector(center)+d*(size*3 if ortho else size*2.2);cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    cam.data.clip_end=100
    sc.render.filepath=path;bpy.ops.render.render(write_still=True)
