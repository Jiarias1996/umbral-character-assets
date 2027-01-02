"""neck test: head turned, bent down, bent back. hf_pose.py NN blend out.png"""
import sys,os;sys.path.insert(0,'/home/claude/scripts')
from rcommon import *;import numpy as np
from mathutils import Matrix,Euler
n,bl,out=sys.argv[1:4];bpy.ops.wm.open_mainfile(filepath=bl);sc=studio(300,300,6,exposure=.1);sc.render.threads_mode='FIXED';sc.render.threads=1
ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];c=cam(0,1.35,1.58,90,0);c.data.sensor_fit='VERTICAL';sc.camera=c
area((1.6,-2.2,2.6),(0,0,1.5),120,1.4);area((-2,1.4,2.3),(0,0,1.5),110,1.2);area((-.6,-2.4,1.5),(0,0,1.5),45,2)
from PIL import Image;im=Image.new('RGB',(5*300,300))
for i,(y,p,vw) in enumerate(((0,0,90),(45,0,0),(0,38,60),(0,-28,80),(-40,15,150))):
    for b,f in(('Neck',.4),('Head',.6)):
        P=ob.pose.bones[b];P.rotation_mode='QUATERNION';R=np.array(ob.data.bones[b].matrix_local.to_3x3());Q=np.array(Euler((math.radians(p*f),0,math.radians(y*f)),'XYZ').to_matrix());P.rotation_quaternion=Matrix((R.T@Q@R).tolist()).to_quaternion()
    a=math.radians(vw);ct=Vector((0,.01,1.53));q=Vector((math.sin(a),-math.cos(a),.05));c.data.lens=100;c.location=ct+q*1.35;c.rotation_euler=(-q).to_track_quat('-Z','Y').to_euler();sc.render.filepath=out+f'_{i}.png';bpy.ops.render.render(write_still=True);im.paste(Image.open(out+f'_{i}.png').convert('RGB'),(i*300,0));os.remove(out+f'_{i}.png')
im.save(out);print('DONE')
