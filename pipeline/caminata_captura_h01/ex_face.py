"""adds the face to a humano 01 blend that already has the face fixed to the head (base_2k_cara.blend or any delivery blend made from it).
ex_face.py in.blend out.blend [clips.json]
Takes the skin piece out of the body mesh and puts UMBRAL_Face in its place (same armature, 28 shape keys), two bones Eye_L / Eye_R under Head, and the atlas. With clips.json it also writes the facial actions."""
import bpy,sys,os,json,numpy as np
from mathutils import Vector
W_=os.path.dirname(os.path.abspath(sys.argv[0]));EXD=os.environ.get('EXD','/home/claude/work/EX/')
def build(rest=True):
    d=np.load(EXD+'face.npz');ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];me=[o for o in bpy.data.objects if o.type=='MESH' and len(o.data.vertices)==14621][0]
    m=me.data;n=len(m.vertices);e=np.empty(len(m.edges)*2,np.int32);m.edges.foreach_get('vertices',e);e=e.reshape(-1,2);l=np.arange(n)
    while True:   # connected pieces
        a=np.minimum(l[e[:,0]],l[e[:,1]]);q=l.copy();np.minimum.at(q,e[:,0],a);np.minimum.at(q,e[:,1],a);q=q[q]
        if (q==l).all(): break
        l=q
    k=np.where(np.bincount(l,minlength=n)==2985)[0];assert len(k)==1;skin=l==k[0]
    import bmesh;bm=bmesh.new();bm.from_mesh(m);bm.verts.ensure_lookup_table();cn=None
    nr=np.empty(len(m.loops)*3,np.float32);m.corner_normals.foreach_get('vector',nr);nr=nr.reshape(-1,3);lv=np.empty(len(m.loops),np.int32);m.loops.foreach_get('vertex_index',lv);keep=nr[~skin[lv]]
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if skin[v.index]],context='VERTS');bm.to_mesh(m);bm.free();m.normals_split_custom_set(keep.tolist())
    # eye bones
    act=ob.animation_data.action if ob.animation_data else None;bpy.context.view_layer.objects.active=ob;[o.select_set(o==ob) for o in bpy.context.scene.objects];bpy.ops.object.mode_set(mode='EDIT');eb=ob.data.edit_bones;M=ob.matrix_world.inverted()
    for s in'LR':
        b=eb.new('Eye_'+s);c=Vector(d['eye'+s].tolist());b.head=M@c;b.tail=M@(c+Vector((0,-.02,0)));b.roll=0;b.parent=eb['Head'];b.use_connect=False;b.use_deform=True
    bpy.ops.object.mode_set(mode='OBJECT')
    # mesh
    V,F=d['V'],d['F'];f=bpy.data.meshes.new('UMBRAL_Face');f.from_pydata(V.tolist(),[],F.tolist());o=bpy.data.objects.new('UMBRAL_Face',f);me.users_collection[0].objects.link(o);o.parent=ob;o.matrix_parent_inverse=me.matrix_parent_inverse.copy();o.matrix_basis=me.matrix_basis.copy()
    uv=f.uv_layers.new(name='UVMap');uv.data.foreach_set('uv',d['UV'].astype(np.float32).ravel());f.materials.append(m.materials[0]);mt=bpy.data.materials.new('UMBRAL_FaceExtra');mt.use_nodes=True;nt=mt.node_tree;bs=nt.nodes['Principled BSDF'];L=nt.links.new
    def tex(n,cs):
        i=bpy.data.images.load(EXD+f'atlas_{n}.png');i.colorspace_settings.name=cs;i.pack();t=nt.nodes.new('ShaderNodeTexImage');t.image=i;return t
    L(tex('color','sRGB').outputs[0],bs.inputs['Base Color']);sp=nt.nodes.new('ShaderNodeSeparateColor');L(tex('orm','Non-Color').outputs[0],sp.inputs[0]);L(sp.outputs[1],bs.inputs['Roughness']);L(sp.outputs[2],bs.inputs['Metallic']);nm=nt.nodes.new('ShaderNodeNormalMap');L(tex('normal','Non-Color').outputs[0],nm.inputs['Color']);L(nm.outputs[0],bs.inputs['Normal']);f.materials.append(mt)
    f.polygons.foreach_set('material_index',d['MT'].astype(np.int32));f.polygons.foreach_set('use_smooth',np.ones(len(F),bool));f.normals_split_custom_set(d['CN'].reshape(-1,3).tolist())
    names=[str(x) for x in d['wn']];SW=d['SW'];part=d['part']
    for g in names: o.vertex_groups.new(name=g)
    for g in('Eye_L','Eye_R'): o.vertex_groups.new(name=g)
    for i,g in enumerate(names):
        for w in np.unique(np.round(SW[:,i],5)):
            if w>0: o.vertex_groups[g].add(np.where(np.abs(SW[:,i]-w)<6e-6)[0].tolist(),float(w),'REPLACE')
    for s,p in(('L',10),('R',11)): o.vertex_groups['Eye_'+s].add(np.where(part==p)[0].tolist(),1.,'REPLACE')
    md=o.modifiers.new('Armature','ARMATURE');md.object=ob;o.shape_key_add(name='Basis',from_mix=False)
    for i,k in enumerate(d['names']): s=o.shape_key_add(name=str(k),from_mix=False);s.data.foreach_set('co',(V+d['DP'][i]).astype(np.float32).ravel());s.slider_min=-1;s.slider_max=1.5
    return ob,me,o
def actions(ob,o,clips):
    """one action per facial clip with two slots: the shape keys of UMBRAL_Face and the two eye bones of the rig. Body actions are not touched"""
    from mathutils import Euler;import math
    C=json.load(open(clips))['clips'];ks=o.data.shape_keys;RE={s:ob.data.bones['Eye_'+s].matrix_local.to_3x3() for s in'LR'}
    for s in'LR': ob.pose.bones['Eye_'+s].rotation_mode='QUATERNION'
    def curve(bag,path,i,fr,v,grp=None):
        if len(v)>2 and max(v)-min(v)<1e-9: fr,v=[fr[0],fr[-1]],[v[0],v[-1]]
        fc=bag.fcurves.new(path,index=i);fc.keyframe_points.add(len(v));fc.keyframe_points.foreach_set('co',np.c_[fr,v].astype(np.float32).ravel());fc.keyframe_points.foreach_set('interpolation',[1]*len(v));fc.update()
    for c,q in C.items():
        assert c not in bpy.data.actions,c;fr=[t*bpy.context.scene.render.fps for t in q['tiempos_s']];n=len(fr);a=bpy.data.actions.new(c);a.use_fake_user=True;st=a.layers.new('Layer').strips.new(type='KEYFRAME')
        bag=st.channelbag(a.slots.new(id_type='KEY',name='UMBRAL_Face'),ensure=True)
        for k in ks.key_blocks[1:]:
            v=q['formas'].get(k.name)
            curve(bag,f'key_blocks["{k.name}"].value',0,fr,v or [0.]*n)
        if q['ojos'] or c.startswith('Face_'):
            bag=st.channelbag(a.slots.new(id_type='OBJECT',name=ob.name),ensure=True)
            for s in'LR':
                Q=[];g=q['ojos'][s] if q['ojos'] else [[0,0]]*n
                for y,p in g: w=(RE[s].transposed()@Euler((math.radians(p),0,math.radians(y)),'XYZ').to_matrix()@RE[s]).to_quaternion();Q.append(list(-w if Q and w.dot(type(w)(Q[-1]))<0 else w))
                for i in range(4): curve(bag,f'pose.bones["Eye_{s}"].rotation_quaternion',i,fr,[x[i] for x in Q])
    for k in ks.key_blocks: k.value=0
if __name__=='__main__':
    a=sys.argv[1:];bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a[0]));ob,me,o=build()
    if len(a)>2: actions(ob,o,a[2])
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a[1]),compress=True,copy=True);print('OK',len(me.data.vertices),len(o.data.vertices),[b.name for b in ob.data.bones][-3:])
