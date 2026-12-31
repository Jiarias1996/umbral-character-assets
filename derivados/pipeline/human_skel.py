import sys;import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from landmarks import human_landmarks
V=lambda t:Vector(t)
def build_armature(lm,H,name='UMBRAL_Rig'):
    arm=bpy.data.armatures.new(name);ob=bpy.data.objects.new(name,arm);bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active=ob;ob.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT');eb=arm.edit_bones
    def B(n,h,t,parent=None,conn=False,deform=True,roll_up=None):
        b=eb.new(n);b.head=V(h);b.tail=V(t)
        if parent: b.parent=eb[parent];b.use_connect=conn
        b.use_deform=deform
        if roll_up is not None: b.align_roll(V(roll_up))
        return b
    s=lm['spine']
    B('Root',(0,0,0),(0,0.25*H*0.4,0),deform=False,roll_up=(0,0,1))
    B('Hips',s['hips'],s['spine'],'Root',roll_up=(0,-1,0))
    B('Spine',s['spine'],s['chest'],'Hips',True,roll_up=(0,-1,0))
    B('Chest',s['chest'],s['upperchest'],'Spine',True,roll_up=(0,-1,0))
    B('UpperChest',s['upperchest'],s['neck'],'Chest',True,roll_up=(0,-1,0))
    B('Neck',s['neck'],s['head'],'UpperChest',True,roll_up=(0,-1,0))
    B('Head',s['head'],s['headtop'],'Neck',True,roll_up=(0,-1,0))
    for side in ('Left','Right'):
        d=lm[side]
        B(side+'Shoulder',d['clav'],d['shoulder'],'UpperChest',roll_up=(0,0,1))
        # slight bend bias: elbow pushed back a few mm so IK knows direction
        B(side+'UpperArm',d['shoulder'],d['elbow'],side+'Shoulder',True,roll_up=(0,0,1))
        B(side+'LowerArm',d['elbow'],d['wrist'],side+'UpperArm',True,roll_up=(0,0,1))
        B(side+'Hand',d['wrist'],d['tip'],side+'LowerArm',True,roll_up=(0,0,1))
        B(side+'UpperLeg',d['hip'],d['knee'],'Hips',roll_up=(0,-1,0))
        B(side+'LowerLeg',d['knee'],d['ankle'],side+'UpperLeg',True,roll_up=(0,-1,0))
        B(side+'Foot',d['ankle'],d['ball'],side+'LowerLeg',True,roll_up=(0,0,1))
        B(side+'Toes',d['ball'],d['toe'],side+'Foot',True,roll_up=(0,0,1))
    bpy.ops.object.mode_set(mode='OBJECT')
    return ob
def bone_viz(ob):
    mat=bpy.data.materials.new('bonev');mat.use_nodes=True
    nt=mat.node_tree;nt.nodes.clear();e=nt.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(1,0.2,0.05,1);e.inputs[1].default_value=4
    o=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(e.outputs[0],o.inputs[0])
    objs=[]
    for b in ob.data.bones:
        h=ob.matrix_world@b.head_local;t=ob.matrix_world@b.tail_local
        for p,r in ((h,0.012),(t,0.008)):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=p,segments=8,ring_count=6);bpy.context.object.data.materials.append(mat);objs.append(bpy.context.object)
        d=t-h;bpy.ops.mesh.primitive_cylinder_add(radius=0.005,depth=d.length,location=(h+t)/2,vertices=6)
        c=bpy.context.object;c.rotation_euler=d.to_track_quat('Z','Y').to_euler();c.data.materials.append(mat);objs.append(c)
    return objs
if __name__=='__main__':
    reset();m=import_glb(sys.argv[-2]);H=1.70;normalize_height(m,H)
    lm=human_landmarks(m,H);ob=build_armature(lm,H)
    for mm in m.data.materials:
        try:
            bs=mm.node_tree.nodes['Principled BSDF'];bs.inputs['Alpha'].default_value=1
        except: pass
    # make mesh semi-transparent to see bones: use holdout? just render bones in front by shrinking mesh visibility
    viz=bone_viz(ob)
    m.visible_camera=True
    out=sys.argv[-1]
    # xray: render mesh with transparency
    for mm in m.data.materials:
        bs=mm.node_tree.nodes.get('Principled BSDF')
        if bs: bs.inputs['Alpha'].default_value=0.35
        mm.surface_render_method='BLENDED' if hasattr(mm,'surface_render_method') else None
    shoot((0,0,H/2),H*1.08,0,out+'_front.png')
    shoot((0,0,H/2),H*1.08,90,out+'_side.png')
