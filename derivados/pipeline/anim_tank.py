import sys,json,math,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from posing import rot_world,clear
from mathutils import Matrix
blend,out,lmfile=sys.argv[-3],sys.argv[-2],sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=blend);LM=json.load(open(lmfile))
ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];P=ob.pose.bones
def upd(): bpy.context.view_layer.update()
def key(f):
    for pb in P:
        pb.keyframe_insert('rotation_quaternion',frame=f)
        if pb.name in ('Root','Hull'): pb.keyframe_insert('location',frame=f)
def new_action(n):
    a=bpy.data.actions.new(n);ob.animation_data_create();ob.animation_data.action=a;return a
def build_drive(name,inplace=False,n=60,speed=1.0):
    act=new_action(name);fps=30;dist=speed*n/fps
    for f in range(n+1):
        t=f/n;clear(ob);d=dist*t
        if not inplace: P['Root'].location=(0,-d,0)   # Root local Y = world +Y
        P['Hull'].location=(0,0.006*math.sin(2*math.pi*t*6),0)  # Hull local Y is world Z (bone points up): engine rumble
        rot_world(ob,'Hull','X',-1.2+0.6*math.sin(2*math.pi*t*2));rot_world(ob,'Hull','Y',0.5*math.sin(2*math.pi*t*3))
        rot_world(ob,'Eye','Z',10*math.sin(2*math.pi*t))
        for w in LM['wheels']:
            ang=math.degrees(dist*t/w['rad'])  # rolling forward (-Y) spins about X
            rot_world(ob,w['name'],'X',ang% 360 if False else ang)
        upd();key(f)
    return act
def build_idle(name,n=120):
    act=new_action(name)
    for f in range(n+1):
        t=f/n;clear(ob)
        P['Hull'].location=(0,0.003*math.sin(2*math.pi*t*8),0)
        rot_world(ob,'Hull','Y',0.3*math.sin(2*math.pi*t*4))
        rot_world(ob,'Eye','Z',35*math.sin(2*math.pi*t));rot_world(ob,'Eye','X',5*math.sin(4*math.pi*t))
        upd();key(f)
    return act
acts=[build_idle('Idle'),build_drive('Drive'),build_drive('Drive_InPlace',True)]
for a in acts:
    ob.animation_data.action=None;tr=ob.animation_data.nla_tracks.new();tr.name=a.name;tr.strips.new(a.name,0,a);tr.mute=True
clear(ob);bpy.ops.wm.save_as_mainfile(filepath=out+'.blend');print("ANIM_OK",[a.name for a in acts])
