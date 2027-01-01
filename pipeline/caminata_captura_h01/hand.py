import sys;sys.path.insert(0,'/home/claude/scripts')
from rcommon import *
from PIL import Image
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]);sc=studio(380,420,24);ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];ob.animation_data.action=bpy.data.actions['MC_Walk']
area((2,-3,3.2),(0,0,1),220,1.5);area((-2.5,2,2.6),(0,0,1),200,1.5);area((-2,-2.5,1.5),(0,0,1),100,2)
im=Image.new('RGB',(380*6,840));k=0
for r,(s,fs) in enumerate((('Left',(2,36)),('Right',(2,36)))):
    for f in fs:
        sc.frame_set(f);h=ob.matrix_world@ob.pose.bones[s+'MiddleProximal'].head
        for a in((90,0,180) if s=='Left' else (270,0,180)):
            c=cam(a,1.1,h.z,90,4,(h.x,h.y));sc.camera=c;sc.render.filepath='/tmp/_h.png';bpy.ops.render.render(write_still=True);im.paste(Image.open('/tmp/_h.png').convert('RGB'),(380*(k%6),420*(k//6)));k+=1
im.save(sys.argv[2])
