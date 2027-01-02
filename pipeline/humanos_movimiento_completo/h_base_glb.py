"""body of one human without animations, JPEG textures, no zero tangents.  h_base_glb.py NN -> H/NN/cuerpo.glb"""
import bpy,sys,json,struct,numpy as np
n=sys.argv[1];D=f'/home/claude/work/H/{n}/';bpy.ops.wm.open_mainfile(filepath=D+'base_2k_cara.blend')
ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
if ob.animation_data: ob.animation_data_clear()
for a in list(bpy.data.actions): bpy.data.actions.remove(a)
for b in ob.pose.bones: b.rotation_mode='QUATERNION';b.matrix_basis.identity()
bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.objects:
    if o.type in('ARMATURE','MESH'): o.select_set(True)
bpy.ops.export_scene.gltf(filepath=D+'cuerpo.glb',export_format='GLB',use_selection=True,export_skins=True,export_animations=False,export_image_format='JPEG',export_image_quality=90,export_yup=True,export_apply=False,export_tangents=True)
b=bytearray(open(D+'cuerpo.glb','rb').read());k=struct.unpack('<I',b[12:16])[0];J=json.loads(bytes(b[20:20+k]));o0=28+k;fx=0
def arr(i,c): a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];return np.frombuffer(b,'<f4',a['count']*c,o0+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c)
for m in J['meshes']:
    for p in m['primitives']:
        A=p['attributes']
        if 'TANGENT' in A:
            t=arr(A['TANGENT'],4);N=arr(A['NORMAL'],3);l=np.linalg.norm(t[:,:3],axis=1);bad=~(np.abs(l-1)<4e-4)|~np.isin(t[:,3],(1.,-1.));fx+=int(bad.sum());u=np.cross(N[bad],np.where(np.abs(N[bad][:,:1])<.8,[[1.,0,0]],[[0,1.,0]]));u/=np.linalg.norm(u,axis=1,keepdims=True);t[bad,:3]=u;t[bad,3]=1
open(D+'cuerpo.glb','wb').write(b);print('CUERPO',n,len(b)/1e6,'MB',J['images'][0]['mimeType'],len(J['images']),'tangentes',fx)
