"""face close-ups from the npz pose. fc_face.py blend out.png spec ; spec=[[clip,frame,view],...] view = degrees around the HEAD (0 front of the face, 90 her left), clip '' = rest pose. mode env FCW=weight shows head weight"""
import sys,json,os;sys.path.insert(0,'/home/claude/scripts')
from rcommon import *;import numpy as np
from mathutils import Matrix
blend,out=sys.argv[1:3];S=json.loads(sys.argv[3]);os.makedirs(out,exist_ok=True);SZ=int(os.environ.get('SZ','420'));bpy.ops.wm.open_mainfile(filepath=blend);sc=studio(SZ,SZ,int(os.environ.get('SA','8')),exposure=.1);sc.render.threads_mode='FIXED';sc.render.threads=1
ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];me=[o for o in bpy.data.objects if o.type=='MESH'][0];ob.animation_data_clear();BN=ob.data.bones;rest={b.name:np.array(b.matrix_local) for b in BN};par={b.name:b.parent.name if b.parent else None for b in BN}
if os.environ.get('FCW'):
    g=me.vertex_groups['Head'].index;a=me.data.color_attributes.new('hw','FLOAT_COLOR','POINT');gz=[round(1.44+.02*i,2) for i in range(14)]
    for v in me.data.vertices:
        w=sum(e.weight for e in v.groups if e.group==g);z=v.co.z;l=any(abs(z-q)<.0015 for q in gz);a.data[v.index].color=(0,0,0,1) if l else (w,.15,1-w,1)
    m=me.data.materials[0];m.use_nodes=True;nt=m.node_tree;n=nt.nodes.new('ShaderNodeAttribute');n.attribute_name='hw';b=nt.nodes['Principled BSDF'] if 'Principled BSDF' in nt.nodes else [x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'][0];nt.links.new(n.outputs['Color'],b.inputs['Base Color'])
c=cam(0,1.35,1.58,90,0);c.data.sensor_fit='VERTICAL';sc.camera=c;rig=bpy.data.objects.new('rig',None);bpy.context.collection.objects.link(rig)
area((1.6,-2.2,2.6),(0,0,1.5),120,1.4,(1,.94,.86),rig);area((-2,1.4,2.3),(0,0,1.5),110,1.2,(.6,.82,1),rig);area((-.6,-2.4,1.5),(0,0,1.5),45,2,(.8,.9,1),rig)
import props2;PR={k:props2.make(k) for k in('pistol','shotgun')}
c_=Vector((0,.035,1.585))
for i,(cl,f,vw) in enumerate(S):
    fn=f'{out}/{i:02d}.png'
    if os.path.exists(fn): continue
    for k,o in PR.items():
        for x in o: x.hide_render=not('Pistol' in cl and k=='pistol' or 'Shotgun' in cl and k=='shotgun')
    if cl:
        d=np.load(next(p for p in(f'/home/claude/work/P/arm/{cl}.npz',f'/home/claude/work/P/cmp/{cl}.npz',cl) if os.path.exists(p)));NN=[str(x) for x in d['names']];M={}
        for j,n in enumerate(NN): m=np.eye(4);m[:3,:3]=d['G'][f,j];m[:3,3]=d['H'][f,j];M[n]=m
        for n in NN: p=par[n];pb=ob.pose.bones[n];pb.rotation_mode='QUATERNION';pb.matrix_basis=Matrix((np.linalg.inv(rest[n])@M[n] if p is None else np.linalg.inv(np.linalg.inv(rest[p])@rest[n])@np.linalg.inv(M[p])@M[n]).tolist())
        for j,o in enumerate(PR['pistol' if 'Pistol' in cl else 'shotgun']): o.matrix_world=Matrix(M['WeaponSocket_R'].tolist())@Matrix.Translation((0,float(d['slide'][f]) if j==1 and 'slide' in d.files else 0,0))
        A=Matrix(M['Head'].tolist())@Matrix(rest['Head'].tolist()).inverted()
    else: A=Matrix.Identity(4)
    ct=A@c_;fw=A.to_3x3()@Vector((0,-1,0));yaw=math.atan2(fw.x,-fw.y)+math.radians(vw);e=math.radians(2);q=Vector((math.sin(yaw)*math.cos(e),-math.cos(yaw)*math.cos(e),math.sin(e)))
    c.location=ct+q*1.35;c.rotation_euler=(-q).to_track_quat('-Z','Y').to_euler();rig.location=(ct.x,ct.y,0);rig.rotation_euler=(0,0,yaw)
    sc.render.filepath=fn;bpy.ops.render.render(write_still=True)
print('DONE')
