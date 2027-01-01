import bpy,math
from mathutils import Vector
def studio(w,h,samples=16,floor=True,exposure=0):
    sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=samples;sc.cycles.use_denoising=True;sc.cycles.denoiser='OPENIMAGEDENOISE'
    sc.cycles.max_bounces=2;sc.cycles.diffuse_bounces=1;sc.cycles.glossy_bounces=1;sc.render.use_persistent_data=True;sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.resolution_percentage=100
    sc.view_settings.view_transform='AgX';sc.view_settings.exposure=exposure
    sc.world=sc.world or bpy.data.worlds.new('w');sc.world.use_nodes=True;bg=sc.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.42,.5,.58,1);bg.inputs[1].default_value=.4
    return sc
def area(loc,tgt,e,size,col=(1,1,1),parent=None):
    l=bpy.data.lights.new('a','AREA');l.energy=e;l.size=size;l.color=col;o=bpy.data.objects.new('a',l);bpy.context.collection.objects.link(o);o.location=loc
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();o.parent=parent;return o
def cam(ang,dist,z,lens=50,elev=4,c=(0,0),name='cam'):
    """ang 0 = front (character faces -Y), 90 = its left side, 180 = back"""
    d=bpy.data.cameras.new(name);d.lens=lens;o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o)
    a=math.radians(ang);e=math.radians(elev);v=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
    o.location=Vector((c[0],c[1],z))+v*dist;o.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler();return o
