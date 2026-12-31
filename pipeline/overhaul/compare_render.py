"""Fast motion-review renders (Workbench, textured, checker floor with shadows). Renders a list of actions of one blend.
args: blend outdir spec_json ; spec: {H, size, cz, res, cam:[ang,elev], seq:[[act, max_frames or 0]], center_bone}"""
import sys,json,os,math;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
blend,outdir,spec=sys.argv[-3:];S=json.loads(spec);os.makedirs(outdir,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=blend);ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];sc=bpy.context.scene
for tr in ob.animation_data.nla_tracks: tr.mute=True
setup_render(S.get('res',360),S.get('samples',8));sc.cycles.max_bounces=2;sc.render.use_persistent_data=True
for o in [x for x in bpy.data.objects if x.name=='cam']: bpy.data.objects.remove(o)
res=S.get('res',360);sc.render.resolution_x=int(res*S.get('aspect',1.0));sc.render.resolution_y=res
# floor
me=bpy.data.meshes.new('floor');import bmesh;bm=bmesh.new();bmesh.ops.create_grid(bm,x_segments=1,y_segments=1,size=60);uv=bm.loops.layers.uv.new()
for f in bm.faces:
    for l in f.loops: l[uv].uv=((l.vert.co.x+60)/2.0,(l.vert.co.y+60)/2.0)
bm.to_mesh(me);bm.free();fl=bpy.data.objects.new('floor',me);sc.collection.objects.link(fl)
mat=bpy.data.materials.new('floor');mat.use_nodes=True;tn=mat.node_tree.nodes.new('ShaderNodeTexChecker');tn.inputs['Scale'].default_value=60.0;tn.inputs['Color1'].default_value=(0.42,0.42,0.44,1);tn.inputs['Color2'].default_value=(0.30,0.30,0.32,1);mat.node_tree.links.new(tn.outputs[0],mat.node_tree.nodes['Principled BSDF'].inputs[0]);me.materials.append(mat)
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));sc.collection.objects.link(cam);sc.camera=cam
cam.data.type='PERSP';cam.data.lens=S.get('lens',50)
H=S.get('H',1.7);cb=S.get('center_bone','Hips');ang,elev=S.get('cam',[60,12]);dist=S.get('dist',H*3.2)
PR={}
if 'WeaponSocket_R' in ob.pose.bones:
    import props;PR={'Pistol':props.make('pistol'),'Shotgun':props.make('shotgun')}
k=0;labels=[];cx=None
for an,maxf in S['seq']:
    a=bpy.data.actions[an];ob.animation_data.action=a;n=int(a.frame_range[1]);fr=range(0,n+1) if not maxf else range(0,min(n,maxf)+1)
    for f in fr:
        sc.frame_set(f)
        for kk,o in PR.items():
            o.hide_render=not an.startswith(kk);o.matrix_world=ob.matrix_world@ob.pose.bones['WeaponSocket_R'].matrix
        rp=ob.matrix_world@ob.pose.bones[cb].head;c=Vector((rp.x,rp.y,S.get('cz',H*0.5)))
        a_=math.radians(ang);e=math.radians(elev);d=Vector((math.sin(a_)*math.cos(e),-math.cos(a_)*math.cos(e),math.sin(e)))
        cam.location=c+d*dist;cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=f"{outdir}/{k:05d}.png";bpy.ops.render.render(write_still=True);labels.append(an);k+=1
json.dump(labels,open(outdir+'/labels.json','w'));print('FRAMES',k)
