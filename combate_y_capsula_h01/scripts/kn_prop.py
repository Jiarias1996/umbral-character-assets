"""test knife of ordinary size (kitchen / utility): blade 15 cm, handle 11.2 cm, 145 g more or less. Own mesh.
Frame of the knife = frame of the handle: origin in the middle of the handle, +Z towards the tip, +Y the edge, +X the left side of the blade.
It hangs from WeaponSocket_R with the fixed transform KNIFE (4x4, knife -> socket) written by kn_grip2.py in KN/src/grip.npz.
make() returns the bpy object in its own frame (origin = handle); make(socket=True) bakes KNIFE so that the object can be parented straight to WeaponSocket_R, like the pistol."""
import math
import numpy as np
RX,RY,HL=.0078,.0112,.112;ZT=.056+.004+.150          # half thickness / half height / length of the handle; z of the tip
BW,BT=.030,.0021                                    # height and thickness of the blade
def outline():
    """blade: (z, y of the edge, y of the spine)"""
    z0=.060;L=.150;u=np.r_[np.linspace(0,.6,7),np.linspace(.67,1,9)];e=np.where(u<.55,.0165,.0165-(.0165+.0045)*(np.maximum(u-.55,0)/.45)**2.1);s=-.0125+.0080*u**1.6;s[-1]=e[-1]
    return z0+u*L,e,s
def points():
    """points of the blade (edge, spine, middle) in knife axes, to measure what it crosses"""
    z,e,s=outline();zz=np.linspace(z[0],z[-1],25);E=np.interp(zz,z,e);S=np.interp(zz,z,s);return np.concatenate([np.stack([0*zz,y,zz],1) for y in(E,S,(E+S)/2)])
def make(socket=False,name='PROP_cuchillo'):
    import bpy,bmesh
    from mathutils import Matrix
    def mat(n,c,r,m): k=bpy.data.materials.get(n) or bpy.data.materials.new(n);k.use_nodes=True;b=k.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m;return k
    me=bpy.data.meshes.new(name);bm=bmesh.new();seg=20;prof=[(-.056,.80),(-.0545,.95),(-.050,1.03),(-.030,1.0),(0,.97),(.030,.97),(.046,1.0),(.052,1.04),(.056,.98)];R=[]
    for z,k in prof: R.append([bm.verts.new((RX*k*math.cos(a),RY*k*math.sin(a),z)) for a in np.linspace(0,2*math.pi,seg,endpoint=False)])
    for a,b in zip(R,R[1:]):
        for i in range(seg): f=bm.faces.new((a[i],a[(i+1)%seg],b[(i+1)%seg],b[i]));f.smooth=True;f.material_index=1
    for r in(R[0],R[-1]): f=bm.faces.new(r);f.material_index=1
    r=bmesh.ops.create_cube(bm,size=1.)['verts']                       # bolster
    for v in r: v.co=(v.co.x*.013,v.co.y*.029,.0585+v.co.z*.006)
    for f in {f for v in r for f in v.link_faces}: f.material_index=0
    z,e,s=outline();S=[]
    for zz,ee,ss in zip(z,e,s):
        m=ss+(ee-ss)*.45;S.append([bm.verts.new((x,y,zz)) for x,y in((-BT/2,ss),(-BT/2,m),(0,ee),(BT/2,m),(BT/2,ss))])
    for a,b in zip(S,S[1:]):
        for i in range(5): f=bm.faces.new((a[i],a[(i+1)%5],b[(i+1)%5],b[i]));f.material_index=0
    bm.faces.new(S[0]).material_index=0
    bmesh.ops.remove_doubles(bm,verts=[v for q in S[-1:] for v in q],dist=.0025);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
    for m in(mat('cuchillo_acero',(.42,.43,.45),.28,1.),mat('cuchillo_mango',(.035,.025,.02),.6,0.)): me.materials.append(m)
    if socket: me.transform(Matrix(np.load('/home/claude/work/KN/src/grip.npz')['KNIFE'].tolist()))
    o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);return o
