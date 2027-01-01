"""Character really travelling through a simple set (corridor of an underwater station built from boxes),
chaining clips with their root motion accumulated, tracking camera. args: blend outdir spec_json
spec: {res_w,res_h,samples,seq:[[act,loops]],cam:{ang,elev,dist,z,smooth}}"""
import sys,json,os,math;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
blend,outdir,spec=sys.argv[-3:];S=json.loads(spec);os.makedirs(outdir,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=blend);ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];sc=bpy.context.scene
for tr in ob.animation_data.nla_tracks: tr.mute=True
setup_render(S.get('res_h',360),S.get('samples',12));sc.cycles.max_bounces=3;sc.render.use_persistent_data=True
sc.cycles.use_denoising=True
try: sc.cycles.denoiser='OPENIMAGEDENOISE'
except Exception as ex: print('no oidn',ex)
sc.render.resolution_x=S.get('res_w',640);sc.render.resolution_y=S.get('res_h',360)
def mat(name,col,rough=0.6,metal=0.0,emit=None):
    m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=col
    b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    if emit: b.inputs['Emission Color'].default_value=emit;b.inputs['Emission Strength'].default_value=4.0
    return m
def box(name,loc,size,m):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.scale=size;o.data.materials.append(m);return o
M_floor=mat('floor',(0.18,0.19,0.2,1),0.45,0.3);M_wall=mat('wall',(0.22,0.26,0.28,1),0.5,0.6);M_pipe=mat('pipe',(0.35,0.3,0.22,1),0.35,0.9)
M_crate=mat('crate',(0.3,0.22,0.12,1),0.7);M_light=mat('lamp',(1,1,1,1),0.5,0,(0.55,0.8,1.0,1));M_grate=mat('grate',(0.12,0.12,0.13,1),0.4,0.8)
L=46.0;W=4.2;Hc=3.2
box('floor',(0,-L/2+4,-0.05),(W,L,0.1),M_floor)
for i in range(int(L/2)):   # floor grating lines
    box(f'gr{i}',(0,4-i*2.0,0.002),(W*0.98,0.04,0.004),M_grate)
box('wallL',(W/2+0.1,-L/2+4,Hc/2),(0.2,L,Hc),M_wall);box('wallR',(-W/2-0.1,-L/2+4,Hc/2),(0.2,L,Hc),M_wall)
box('endA',(0,4.1,Hc/2),(W+0.4,0.2,Hc),M_wall);box('endB',(0,-L+3.9,Hc/2),(W+0.4,0.2,Hc),M_wall)
box('ceil',(0,-L/2+4,Hc+0.05),(W+0.4,L,0.1),M_wall)
for i in range(int(L/4)):
    y=4-i*4.0
    box(f'ribL{i}',(W/2-0.05,y,Hc/2),(0.18,0.25,Hc),M_wall);box(f'ribR{i}',(-W/2+0.05,y,Hc/2),(0.18,0.25,Hc),M_wall)
    box(f'lamp{i}',(0,y-2,Hc-0.03),(0.8,0.15,0.04),M_light)
    bpy.ops.object.light_add(type='POINT',location=(0,y-2,Hc-0.35));lt=bpy.context.object;lt.data.energy=180;lt.data.color=(0.7,0.85,1.0)
for k,(x,z,r) in enumerate(((W/2-0.35,2.6,0.08),(W/2-0.35,2.35,0.05),(-W/2+0.35,2.7,0.1))):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=L,location=(x,-L/2+4,z),rotation=(math.pi/2,0,0));bpy.context.object.data.materials.append(M_pipe)
for k,(x,y,s) in enumerate(((1.55,-7,0.6),(1.6,-7.7,0.5),(-1.55,-15,0.7),(-1.5,-24,0.55),(1.5,-29,0.65),(1.55,-29.7,0.45))):
    box(f'crate{k}',(x,y,s/2),(s,s,s),M_crate)
sc.world.use_nodes=True;sc.world.node_tree.nodes['Background'].inputs[0].default_value=(0.01,0.015,0.02,1)
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.lens=S['cam'].get('lens',32)
C=S['cam'];a_=math.radians(C['ang']);e=math.radians(C.get('elev',8));dv=Vector((math.sin(a_)*math.cos(e),-math.cos(a_)*math.cos(e),math.sin(e)))
off=Vector((0,0,0));k=0;labels=[];camc=None
LOOPS=('Walk','Run','Idle')
for item in S['seq']:
    an,loops=item[0],item[1];maxf=item[2] if len(item)>2 else None
    act=bpy.data.actions[an];ob.animation_data.action=act;n=int(act.frame_range[1])
    for rep in range(max(1,loops)):
        frames=list(range(0,n) if an in LOOPS else range(0,n+1))
        if maxf: frames=frames[:maxf]
        for f in frames:
            sc.frame_set(f);ob.location=off;bpy.context.view_layer.update()
            rp=ob.matrix_world@ob.pose.bones['Root'].head;tgt=Vector((0.0,rp.y,C.get('z',1.0)))
            camc=tgt if camc is None else camc.lerp(tgt,C.get('smooth',0.15))
            cam.location=camc+dv*C.get('dist',4.5);cam.rotation_euler=(-dv).to_track_quat('-Z','Y').to_euler()
            sc.render.filepath=f"{outdir}/{k:05d}.png";bpy.ops.render.render(write_still=True);labels.append(an);k+=1
        sc.frame_set(n);endp=ob.matrix_world@ob.pose.bones['Root'].head;sc.frame_set(0);startp=ob.matrix_world@ob.pose.bones['Root'].head
        off=off+(endp-startp);off.z=0
json.dump(labels,open(outdir+'/labels.json','w'));print('FRAMES',k,'travel_m',round(-off.y,2))
