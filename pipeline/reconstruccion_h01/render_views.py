"""Multi-camera review renders (Cycles, CPU) for before/after comparisons.
args: blend outdir spec_json
spec: {res_w,res_h,samples,views:[{name,ang,elev,dist,lens,z,seq:[[act,loops]],slow,overlay}]}
 - the camera follows the Root bone (travel) at a fixed height z, never the bobbing hips
 - loops are rendered without their duplicated last frame
 - slow: n sub-frame samples per frame (slow motion)
 - overlay: skeleton drawn over a semi-transparent body"""
import sys,json,os,math;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
import bmesh
blend,outdir,spec=sys.argv[-3:];S=json.loads(spec);os.makedirs(outdir,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=blend);ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];sc=bpy.context.scene
me_body=[o for o in bpy.data.objects if o.type=='MESH' and o.parent==ob][0]
for tr in ob.animation_data.nla_tracks: tr.mute=True
setup_render(S.get('res_h',540),S.get('samples',10));sc.cycles.max_bounces=2;sc.render.use_persistent_data=True
sc.render.resolution_x=S.get('res_w',480);sc.render.resolution_y=S.get('res_h',540)
me=bpy.data.meshes.new('floor');bm=bmesh.new();bmesh.ops.create_grid(bm,x_segments=1,y_segments=1,size=80);uv=bm.loops.layers.uv.new()
for f in bm.faces:
    for l in f.loops: l[uv].uv=((l.vert.co.x+80)/2.0,(l.vert.co.y+80)/2.0)
bm.to_mesh(me);bm.free();fl=bpy.data.objects.new('floor',me);sc.collection.objects.link(fl)
mat=bpy.data.materials.new('floor');mat.use_nodes=True;tn=mat.node_tree.nodes.new('ShaderNodeTexChecker');tn.inputs['Scale'].default_value=80.0
tn.inputs['Color1'].default_value=(0.42,0.42,0.44,1);tn.inputs['Color2'].default_value=(0.30,0.30,0.32,1);mat.node_tree.links.new(tn.outputs[0],mat.node_tree.nodes['Principled BSDF'].inputs[0]);me.materials.append(mat)
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.type='PERSP'
# skeleton overlay objects
def emit_mat(name,col):
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();o=nt.nodes.new('ShaderNodeOutputMaterial');e=nt.nodes.new('ShaderNodeEmission')
    e.inputs[0].default_value=col;e.inputs[1].default_value=2.0;nt.links.new(e.outputs[0],o.inputs[0]);return m
BONES=[pb for pb in ob.pose.bones if pb.bone.use_deform]
ov=[]
mb=emit_mat('bone',(1.0,0.45,0.05,1));mj=emit_mat('joint',(0.1,0.8,1.0,1))
for pb in BONES:
    bpy.ops.mesh.primitive_cylinder_add(vertices=8,radius=1,depth=1);c=bpy.context.object;c.data.materials.append(mb)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=10,ring_count=6,radius=1);j=bpy.context.object;j.data.materials.append(mj)
    ov.append((pb,c,j))
for pb,c,j in ov: c.hide_render=True;j.hide_render=True
ghost=bpy.data.materials.new('ghost');ghost.use_nodes=True;nt=ghost.node_tree;nt.nodes.clear();o=nt.nodes.new('ShaderNodeOutputMaterial')
mx=nt.nodes.new('ShaderNodeMixShader');tr_=nt.nodes.new('ShaderNodeBsdfTransparent');df=nt.nodes.new('ShaderNodeBsdfDiffuse');df.inputs[0].default_value=(0.55,0.58,0.65,1)
mx.inputs[0].default_value=0.55;nt.links.new(df.outputs[0],mx.inputs[1]);nt.links.new(tr_.outputs[0],mx.inputs[2]);nt.links.new(mx.outputs[0],o.inputs[0])
orig_mats=[s.material for s in me_body.material_slots]
def set_overlay(on):
    for i,s in enumerate(me_body.material_slots): s.material=ghost if on else orig_mats[i]
    for pb,c,j in ov: c.hide_render=not on;j.hide_render=not on
def place_overlay():
    for pb,c,j in ov:
        h=ob.matrix_world@pb.head;t=ob.matrix_world@pb.tail;d=t-h;L=d.length
        r=0.006 if any(k in pb.name for k in ('Thumb','Index','Middle','Ring','Little')) else 0.012
        c.location=(h+t)/2;c.rotation_mode='QUATERNION';c.rotation_quaternion=Vector((0,0,1)).rotation_difference(d.normalized());c.scale=(r,r,L)
        j.location=h;rj=r*1.7;j.scale=(rj,rj,rj)
k=0;labels=[]
for V in S['views']:
    set_overlay(V.get('overlay',False));cam.data.lens=V.get('lens',50);slow=V.get('slow',1)
    a_=math.radians(V['ang']);e=math.radians(V.get('elev',6));dv=Vector((math.sin(a_)*math.cos(e),-math.cos(a_)*math.cos(e),math.sin(e)))
    for an,loops in V['seq']:
        act=bpy.data.actions[an];ob.animation_data.action=act;n=int(act.frame_range[1]);cyc=act.get('loop',None)
        is_loop=an in ('Walk','Run','Idle','Walk_InPlace','Run_InPlace')
        frames=[]
        for L_ in range(max(1,loops)):
            frames+= [f for f in range(0,n if is_loop else n+1)]
        off=Vector((0,0,0));prev=None
        for idx,f in enumerate(frames):
            if is_loop and idx>0 and f==0:
                sc.frame_set(n);endp=ob.matrix_world@ob.pose.bones['Root'].head;sc.frame_set(0);startp=ob.matrix_world@ob.pose.bones['Root'].head;off+=endp-startp
            for sub in range(slow):
                sc.frame_set(f,subframe=sub/slow) if slow>1 else sc.frame_set(f)
                ob.location=off
                bpy.context.view_layer.update()
                if V.get('overlay'): place_overlay()
                rp=ob.matrix_world@ob.pose.bones['Root'].head;c=Vector((rp.x,rp.y,V.get('z',0.9)))
                cam.location=c+dv*V.get('dist',3.2);cam.rotation_euler=(-dv).to_track_quat('-Z','Y').to_euler()
                sc.render.filepath=f"{outdir}/{k:05d}.png";bpy.ops.render.render(write_still=True)
                labels.append(V['name']+' · '+an+(f' · cámara lenta x{slow}' if slow>1 else ''));k+=1
                if slow>1 and f==frames[-1]: break
        ob.location=(0,0,0)
json.dump(labels,open(outdir+'/labels.json','w'));print('FRAMES',k)
