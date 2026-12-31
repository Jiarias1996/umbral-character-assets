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
ACTS=[]
def new_action(n):
    a=bpy.data.actions.new(n);ob.animation_data_create();ob.animation_data.action=a;ACTS.append(a);return a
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

WX={w['name']:ob.data.bones[w['name']].head_local.x for w in LM['wheels']}
def ss(u): u=max(0.0,min(1.0,u));return u*u*u*(u*(6*u-15)+10)
def spin(dist_of):
    for w in LM['wheels']: rot_world(ob,w['name'],'X',math.degrees(dist_of(w)/w['rad']))
def build_reverse(name,n=60,speed=0.7):
    act=new_action(name);dist=speed*n/30
    for f in range(n+1):
        t=f/n;clear(ob);d=-dist*t;P['Root'].location=(0,-d,0)
        P['Hull'].location=(0,0.005*math.sin(2*math.pi*t*6),0);rot_world(ob,'Hull','X',0.8+0.4*math.sin(2*math.pi*t*2))
        rot_world(ob,'Eye','Z',150+10*math.sin(2*math.pi*t))  # looks back while reversing
        spin(lambda w:d);upd();key(f)
def build_turn(name,deg,n=60):
    act=new_action(name)
    for f in range(n+1):
        t=f/n;clear(ob);th=math.radians(deg)*t
        rot_world(ob,'Root','Z',math.degrees(th))
        P['Hull'].location=(0,0.004*math.sin(2*math.pi*t*6),0);rot_world(ob,'Hull','Y',(1.0 if deg>0 else -1.0)*0.8)
        rot_world(ob,'Eye','Z',(1 if deg>0 else -1)*25*ss(min(1,t*3)))
        spin(lambda w:-WX[w['name']]*th);upd();key(f)
def build_ram(name,n=54):
    act=new_action(name)
    def dist(t):
        if t<0.25: return -0.15*ss(t/0.25)
        if t<0.62: u=(t-0.25)/0.37;return -0.15+2.6*u*u
        return 2.45+0.05*ss((t-0.62)/0.38)
    for f in range(n+1):
        t=f/n;clear(ob);d=dist(t);P['Root'].location=(0,-d,0)
        pitch=0.0
        if 0.25<=t<0.62: pitch=-3.5*ss((t-0.25)/0.15)
        if t>=0.62: pitch=7*math.exp(-((t-0.64)/0.06)**2)-2*math.exp(-((t-0.75)/0.07)**2)
        rot_world(ob,'Hull','X',pitch);P['Hull'].location=(0,(0.02*math.exp(-((t-0.63)/0.04)**2)),0)
        rot_world(ob,'Eye','X',-6*ss(min(1,t*4)) if t<0.62 else 4*math.exp(-((t-0.64)/0.08)**2))
        spin(lambda w:d);upd();key(f)
def build_lock(name,n=72):
    act=new_action(name)
    for f in range(n+1):
        t=f/n;clear(ob)
        if t<0.5: yaw=55*math.sin(2*math.pi*t*1.0)*(1-t)
        elif t<0.6: yaw=lerp_(55*math.sin(math.pi)*0.5,0,ss((t-0.5)/0.1))
        else: yaw=0.6*math.sin(2*math.pi*t*15)*(1 if t<0.85 else 0)
        rot_world(ob,'Eye','Z',yaw);rot_world(ob,'Eye','X',(-5*ss((t-0.5)/0.1)) if t>=0.5 else 2*math.sin(4*math.pi*t))
        P['Hull'].location=(0,0.003*math.sin(2*math.pi*t*8),0);rot_world(ob,'Hull','X',-1.0*ss((t-0.5)/0.1) if t>=0.5 else 0)
        upd();key(f)
def lerp_(a,b,u): return a+(b-a)*u
build_idle('Idle');build_drive('Drive');build_drive('Drive_InPlace',True);build_reverse('Reverse')
build_turn('Turn_Left',90);build_turn('Turn_Right',-90);build_ram('Ram');build_lock('Sensor_Lock')
for a in ACTS:
    ob.animation_data.action=None;tr=ob.animation_data.nla_tracks.new();tr.name=a.name;tr.strips.new(a.name,0,a);tr.mute=True
clear(ob);bpy.ops.wm.save_as_mainfile(filepath=out+'.blend');print("ANIM_OK",[a.name for a in ACTS])
