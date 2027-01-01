import bpy,sys,json,os;sys.path.insert(0,'/home/claude/scripts')
from rcommon import *;import numpy as np
blend,out=sys.argv[1:3];bpy.ops.wm.open_mainfile(filepath=blend);sc=studio(1000,1000,8,exposure=.1);sc.render.threads_mode='FIXED';sc.render.threads=2
ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];me=[o for o in bpy.data.objects if o.type=='MESH'][0];ob.animation_data_clear();ob.data.pose_position='REST'
area((.5,-1.5,2.0),(0,0,1.5),25,1.0,(1,1,1));area((-1,-1.4,1.5),(0,0,1.5),20,1.0)
def shot(n,ang,dist,z,x=0,y=0,lens=90):
    c=cam(ang,dist,z,lens,0,(x,y));sc.camera=c;sc.render.filepath=f'{out}_{n}.png';bpy.ops.render.render(write_still=True)
shot('tex',0,.5,1.575);shot('eyes',0,.28,1.600);shot('mouth',0,.28,1.545);shot('eyeL',25,.16,1.600,.03,-.06)
# wire overlay
w=me.copy();w.data=me.data.copy();bpy.context.collection.objects.link(w);w.data.materials.clear()
def em(c):
    m=bpy.data.materials.new('e');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();e=nt.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(*c,1);o=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(e.outputs[0],o.inputs[0]);return m
w.data.materials.append(em((0,1,.2)));md=w.modifiers.new('w','WIREFRAME');md.thickness=.00025;md.use_replace=True;md.offset=1
shot('wtex',0,.5,1.575);shot('weyes',0,.28,1.600);shot('wmouth',0,.28,1.545);shot('weyeL',25,.16,1.600,.03,-.06)
