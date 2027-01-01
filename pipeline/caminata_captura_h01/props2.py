"""own test weapons, only to check grips and for the video: a compact pistol and a pump shotgun of ordinary size.
Origin in the grip (WeaponSocket_R), +Y barrel, +Z up."""
import bpy,bmesh,math
from mathutils import Vector,Matrix
DZ={'pistol':.032,'shotgun':.03};DY={'pistol':.0,'shotgun':.02}
def mat(n,c,r,m): k=bpy.data.materials.get(n) or bpy.data.materials.new(n);k.use_nodes=True;b=k.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m;return k
def box(bm,lo,hi,mi,bev=.0025,rot=0,piv=(0,0,0)):
    r=bmesh.ops.create_cube(bm,size=1.);vs=r['verts'];R=Matrix.Rotation(math.radians(rot),3,'X');p=Vector(piv)
    for v in vs: v.co=Vector([(lo[i]+hi[i])/2+v.co[i]*(hi[i]-lo[i]) for i in range(3)])
    es=list({e for v in vs for e in v.link_edges})
    if bev: r=bmesh.ops.bevel(bm,geom=es,offset=bev,segments=2,affect='EDGES',profile=.6);vs=list({v for f in r['faces'] for v in f.verts}|{v for v in vs if v.is_valid})
    fs={f for v in vs for f in v.link_faces}
    for v in vs: v.co=R@(v.co-p)+p
    for f in fs: f.material_index=mi
def cyl(bm,a,b,r,mi,z=0,x=0,seg=20):
    q=bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r,radius2=r,depth=b-a)
    for v in q['verts']: c=v.co.copy();v.co=Vector((x+c.x,(a+b)/2+c.z,z+c.y))
    for f in {f for v in q['verts'] for f in v.link_faces}: f.material_index=mi;f.smooth=len(f.verts)==4
def make(kind,parts=False):
    out=[];steel,poly=mat('acero',(.035,.037,.04),.38,.9),mat('polimero',(.022,.022,.022),.62,0);mag=mat('detalle',(.12,.1,.08),.5,.3)
    def obj(n,fn):
        me=bpy.data.meshes.new(n);bm=bmesh.new();fn(bm);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bmesh.ops.translate(bm,verts=bm.verts,vec=(0,DY[kind],DZ[kind]));bm.to_mesh(me);bm.free()
        for m in(steel,poly,mag): me.materials.append(m)
        o=bpy.data.objects.new('PROP_'+n,me);bpy.context.scene.collection.objects.link(o);out.append(o);return o
    if kind=='cargador':   # the magazine as it sits in the pistol
        def m(bm): box(bm,(-.0095,-.023,-.094),(.0095,.016,.012),0,.002,-14,(0,0,.018));box(bm,(-.0135,-.027,-.100),(.0135,.021,-.090),1,.002,-14,(0,0,.018))
        DZ[kind],DY[kind]=DZ['pistol'],0.;obj('cargador',m);return out
    if kind=='cartucho':
        def m(bm): cyl(bm,-.032,-.016,.0104,2);cyl(bm,-.016,.033,.0100,1)
        DZ[kind],DY[kind]=0.,0.;obj('cartucho',m);return out
    if kind=='pistol':
        def b(bm):
            box(bm,(-.0145,-.026,-.088),(.0145,.022,.018),1,.005,-14,(0,0,.018));box(bm,(-.0125,-.03,.016),(.0125,.118,.032),1,.002);box(bm,(-.0035,.022,-.016),(.0035,.064,-.011),1,.001);box(bm,(-.0035,.06,-.014),(.0035,.066,.018),1,.001);box(bm,(-.003,.033,-.008),(.003,.038,.016),0,.0008,12,(0,.035,.016))
        def s(bm): box(bm,(-.013,-.04,.032),(.013,.145,.058),0,.003);cyl(bm,.14,.149,.0075,0,.047);box(bm,(-.002,.132,.058),(.002,.138,.063),0,.0005);box(bm,(-.009,-.036,.058),(.009,-.029,.064),0,.0008)
        obj('pistola',b);obj('corredera',s)
    else:
        def b(bm):
            box(bm,(-.018,-.055,.0),(.018,.165,.062),0,.005);box(bm,(-.0155,-.05,-.1),(.0155,-.006,.02),1,.007,-16,(0,-.03,.01))
            box(bm,(-.016,-.365,-.075),(.016,-.06,.03),1,.008,-3,(0,-.06,.01));box(bm,(-.018,-.38,-.085),(.018,-.363,.045),1,.005,-3,(0,-.06,.01))
            cyl(bm,.16,.64,.0118,0,.044);cyl(bm,.16,.56,.0125,0,.014);box(bm,(-.004,.0,-.03),(.004,.06,-.025),1,.001);box(bm,(-.004,.056,-.028),(.004,.062,.004),1,.001);box(bm,(-.003,.02,-.02),(.003,.026,.004),0,.0008);box(bm,(-.002,.625,.054),(.002,.633,.062),0,.0005)
        def f(bm): cyl(bm,.185,.335,.0225,1,.016)
        obj('escopeta',b);obj('guardamano',f)
    return out
