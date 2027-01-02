"""cc_abc: kn_abc.py (knife, no weapon) plus the glass capsule (views cap, capf, caps; spec glass=[x,y,radius,height]). A/B/C comparison renderer. args: who(A|B|C) blend npz outdir spec-json
spec: {view:front|back|side|feet, frames:[120Hz frame numbers, may exceed the loop], w,h,samples}"""
import sys,json,os;sys.path.insert(0,'/home/claude/scripts')
from rcommon import *;import numpy as np
from mathutils import Matrix
who,blend,nz,out,spec=sys.argv[1:6];S=json.loads(spec);d=np.load(nz);os.makedirs(out,exist_ok=True);L=len(d['G'])-1
TV=np.array(d['TV']) if 'TV' in d else np.array([0,-float(d['travel']) if 'travel' in d else 0.,0]);RTV=(np.array(d['ref_TV']) if 'ref_TV' in d else np.array([0,-float(d['ref_travel']) if 'ref_travel' in d else 0.,0]))*.97;SIDE=abs(TV[0])>abs(TV[1])
bpy.ops.wm.open_mainfile(filepath=blend);W,H=S.get('w',600),S.get('h',960);sc=studio(W,H,S.get('samples',14),exposure=.1)
ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];me=bpy.data.objects.get('UMBRAL_Body') or [o for o in bpy.data.objects if o.type=='MESH'][0];fa=bpy.data.objects.get('UMBRAL_Face')
def mat(n,c,r=.55,m=0):
    x=bpy.data.materials.new(n);x.use_nodes=True;b=x.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m;return x
# --- station floor: steel plates every 0.6 m, yellow metre marks ---
def box(l,s,m):
    if SIDE: l=(l[1],-l[0],l[2]);s=(s[1],s[0],s[2])
    bpy.ops.mesh.primitive_cube_add(size=1,location=l);o=bpy.context.object;o.scale=s;o.data.materials.append(m);return o
mf=mat('floor',(.16,.18,.2),.5,.25);md=mat('joint',(.035,.04,.045),.7);my=mat('mark',(.75,.5,.06),.6);mw=mat('wall',(.20,.25,.28),.6,.2);mr=mat('rib',(.11,.14,.16),.6,.2)
box((0,-4,-.05),(30,40,.1),mf)
for i in range(60): box((0,10-i*.6,.0008),(30,.012,.0016),md)
for x in(-1.8,-.6,.6,1.8): box((x,-4,.0008),(.012,40,.0016),md)
for i in range(34): box((.95,8-i,.0012),(.26,.05,.0024),my);box((-.95,8-i,.0012),(.26,.05,.0024),my)
if S['view'] in(('front','feet','q','upper') if SIDE else ('side','feet')):
    box((-3.2,-4,1.5),(.1,40,3.4),mw)
    for i in range(20): box((-3.1,10-i*1.6,1.5),(.16,.22,3.4),mr)
CL=mat('L',(.85,.33,.08),.5);CR=mat('R',(.07,.33,.72),.5);CT=mat('T',(.62,.6,.56),.55)
def obj(nm,mesh,m):
    o=bpy.data.objects.new(nm,mesh);bpy.context.collection.objects.link(o);mesh.materials.append(m)
    for p in mesh.polygons: p.use_smooth=True
    return o
def taper(r0,r1,seg=20):   # unit capsule along +Y, radius r0->r1, real caps scaled at pose time by length
    import bmesh;v=[];f=[];rings=[]
    prof=[(-r0*math.sin(a),r0*math.cos(a),0) for a in np.linspace(math.pi/2*.98,0,6)]+[(r1*math.sin(a),r1*math.cos(a),1) for a in np.linspace(0,math.pi/2*.98,6)]
    for y,r,t in prof:
        rings.append(len(v));v+=[(r*math.cos(2*math.pi*k/seg),y,r*math.sin(2*math.pi*k/seg)) for k in range(seg)]
    for a,b in zip(rings,rings[1:]): f+=[(a+k,b+k,b+(k+1)%seg,a+(k+1)%seg) for k in range(seg)]
    f+=[tuple(range(seg)),tuple(reversed(range(rings[-1],rings[-1]+seg)))];m=bpy.data.meshes.new('t');m.from_pydata(v,[],f);m.update();m['split']=6*seg;return m
def setlen(o,l):
    m=o.data;n=m['split']
    if 'base' not in o: o['base']=0.0
    dl=l-o['base']
    if abs(dl)>1e-5:
        for v in m.vertices[n:]: v.co.y+=dl
        o['base']=l
def ell(m):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,radius=1);o=bpy.context.object;o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth=True
    return o
def aim(o,a,b):
    a,b=Vector(a),Vector(b);y=b-a;setlen(o,y.length);o.matrix_world=Matrix.Translation(a)@y.to_track_quat('Y','Z').to_matrix().to_4x4()
def place(o,c,R,s): o.matrix_world=Matrix.Translation(Vector(c))@Matrix(R.tolist()).to_4x4()@Matrix.Diagonal((*s,1))
if S.get('threads'): sc.render.threads_mode='FIXED';sc.render.threads=S['threads']
upd=None
if S.get('prop'):   # weapon in the hand, moved by the WeaponSocket_R bone; the pose comes straight from the npz
    import props2
    import kn_prop;PR=[kn_prop.make(socket=True)];EX={q:props2.make(q)[0] for q in('cargador','cartucho')};[setattr(o,'hide_render',True) for o in EX.values()];NN=[str(x) for x in d['names']];wi=NN.index('WeaponSocket_R');AR=np.array(ob.matrix_world)
    for o in PR: o.hide_render=who=='A'
    def prop(f):
        M=np.eye(4);M[:3,:3]=d['G'][f,wi];M[:3,3]=d['H'][f,wi]
        for o in PR: o.hide_render=who=='A' or ('knife' in d.files and not bool(d['knife'][f]))
        for i,o in enumerate(PR): o.matrix_world=Matrix(M.tolist())@Matrix.Translation((0,float(d['slide'][f]) if i==1 and 'slide' in d.files else 0,0))
        for q,o in EX.items():
            o.hide_render=who=='A' or not('obj' in d.files and str(d['obj'][f])==q)
            if not o.hide_render: m=np.eye(4);m[:3,:3]=d['objR'][f];m[:3,3]=d['objP'][f];o.matrix_world=Matrix(m.tolist())
if who!='C':
    for o_ in(me,fa):
        if o_: o_.hide_render=True;o_.hide_viewport=True
if who=='C' and S.get('prop'):
    ob.animation_data_clear();BN=ob.data.bones;rest={b.name:np.array(b.matrix_local) for b in BN};par={b.name:b.parent.name if b.parent else None for b in BN}
    def upd(f):
        M={}
        for i,n in enumerate(NN): m=np.eye(4);m[:3,:3]=d['G'][f,i];m[:3,3]=d['H'][f,i];M[n]=m
        for n in NN: p=par[n];pb=ob.pose.bones[n];pb.rotation_mode='QUATERNION';pb.matrix_basis=Matrix((np.linalg.inv(rest[n])@M[n] if p is None else np.linalg.inv(np.linalg.inv(rest[p])@rest[n])@np.linalg.inv(M[p])@M[n]).tolist())
        prop(f)
elif who=='C':
    ob.animation_data.action=bpy.data.actions[S.get('action','MC_Walk')];trav=float(d['travel'])
    def upd(f): sc.frame_set(f%L);ob.location=tuple((f//L)*TV)
elif who=='B':
    N=[str(x) for x in d['names']];I={n:i for i,n in enumerate(N)};RB=ob.data.bones;trav=float(d['travel']);parts=[]
    ch=[('Hips','Spine'),('Spine','Chest'),('Chest','UpperChest'),('UpperChest','Neck'),('Neck','Head')]
    for s in('Left','Right'): ch+=[('UpperChest',s+'Shoulder'),(s+'Shoulder',s+'UpperArm'),(s+'UpperArm',s+'LowerArm'),(s+'LowerArm',s+'Hand'),('Hips',s+'UpperLeg'),(s+'UpperLeg',s+'LowerLeg'),(s+'LowerLeg',s+'Foot'),(s+'Foot',s+'Toes')]+[(s+'Hand',s+x+'Proximal') for x in('Index','Middle','Ring','Little')]+[(s+x+a,s+x+b) for x in('Index','Middle','Ring','Little') for a,b in(('Proximal','Intermediate'),('Intermediate','Distal'))]+[(s+'Hand',s+'ThumbMetacarpal'),(s+'ThumbMetacarpal',s+'ThumbProximal'),(s+'ThumbProximal',s+'ThumbDistal')]
    tails=['Head']+[s+x for s in('Left','Right') for x in('Toes','IndexDistal','MiddleDistal','RingDistal','LittleDistal','ThumbDistal')]
    def mm(n): return CL if n.startswith('Left') else CR if n.startswith('Right') else CT
    def rad(n): return .006 if any(k in n for k in('Index','Middle','Ring','Little','Thumb')) else .016
    for a,b in ch: parts.append((obj(a,taper(rad(b)*1.25,rad(b)*.6),mm(b)),a,b))
    for a in tails: parts.append((obj(a,taper(rad(a)*1.25,rad(a)*.6),mm(a)),a,None))
    balls=[]
    for n in N:
        if any(k in n for k in('Root','Weapon','Helper','Twist')): continue
        o=ell(mm(n));balls.append((o,n,.009 if rad(n)<.01 else .027))
    heel={s:obj(s+'heel',taper(.014,.011),mm(s)) for s in('Left','Right')};tl={n:np.array(RB[n].tail_local)-np.array(RB[n].head_local) for n in tails};RR={n:np.array(RB[n].matrix_local.to_3x3()) for n in N}
    def upd(f):
        g=d['G'][f%L];h=d['H'][f%L]+(f//L)*TV
        for o,a,b in parts: aim(o,h[I[a]],h[I[b]] if b else h[I[a]]+g[I[a]]@RR[a].T@tl[a])
        for o,n,r in balls: place(o,h[I[n]],np.eye(3),(r,r,r))
        if S.get('prop'): prop(f%L)
        for s in heel: F=s+'Foot';aim(heel[s],h[I[F]],h[I[F]]+g[I[F]]@RR[F].T@np.array([0,.075,-.075]))
else:
    k=1.0 if 'cam' in d else .97;trav=float(d['ref_travel'])*k;J=lambda n,f:d['ref_'+n][f%L]*k+(f//L)*RTV;R=lambda n,f:d['refR_'+n][f%L]
    seg=[]
    for s,m in(('L',CL),('R',CR)):
        for a,b,r0,r1 in(('ua','fa',.047,.037),('fa','hand',.037,.026),('th','sh',.078,.05),('sh','ft',.052,.034),('ft','toe',.036,.033),('toe','toeend',.033,.022)): seg.append((obj(s+a,taper(r0,r1),m),s+a,s+b))
    seg.append((obj('neck',taper(.05,.045),CT),'neck','neck1'));E={n:ell(CT) for n in('pel','abd','tho','head','sh')};HH={s:ell(CL if s=='L' else CR) for s in'LR'}
    def upd(f):
        for o,a,b in seg: aim(o,J(a,f),J(b,f))
        hp=(J('Lth',f)+J('Rth',f))/2;Rh=R('hips',f);Rt=R('sp3',f);Rd=R('head',f)
        place(E['pel'],hp+Rh@[0,.01,.05],Rh,(.158,.108,.105));st=(J('Lua',f)+J('Rua',f))/2;tc=st*.62+J('sp2',f)*.38
        place(E['abd'],(hp+Rh@np.array([0,0,.09])+J('sp2',f))/2,Rh,(.128,.092,.14));place(E['tho'],tc,Rt,(.152,.108,.19));place(E['sh'],st+Rt@[0,.005,.005],Rt,(.185,.07,.062))
        place(E['head'],J('head',f)+Rd@[0,-.012,.085],Rd,(.074,.095,.118))
        for s in'LR': v=J(s+'hand',f)-J(s+'fa',f);v/=np.linalg.norm(v);q=np.array((Vector(v)).to_track_quat('Y','Z').to_matrix());place(HH[s],J(s+'hand',f)+v*.06,q,(.026,.075,.038))
v=S['view'];tv=RTV if who=='A' else TV
CF=dict(front=(8,5.6,.90,92),back=(188,5.6,.90,92),side=(90,5.6,.90,90),feet=((8 if SIDE else 90),3.2,.27,95),q=(38,5.6,.9,82),upper=(25,3.6,1.18,80),face=(22,1.25,0.0,85),facef=(2,1.2,0.0,118),faceq=(-38,1.2,0.0,118),faceside=(75,1.5,0.0,85),cap=(30,6.3,.95,78),capf=(8,6.3,.95,78),caps=(78,6.3,.95,78),gunl=(50,3.9,1.12,80),gunr=(-32,3.9,1.12,80))[v]
if S.get('glass'):
    gx,gy,gr,gh=S['glass'];gm=bpy.data.materials.new('vidrio');gm.use_nodes=True;nt=gm.node_tree;nt.nodes.clear();ou=nt.nodes.new('ShaderNodeOutputMaterial');mx=nt.nodes.new('ShaderNodeMixShader');tr=nt.nodes.new('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(.93,.975,.985,1);gl=nt.nodes.new('ShaderNodeBsdfGlossy');gl.inputs['Roughness'].default_value=.06;gl.inputs[0].default_value=(.75,.9,1,1);fr=nt.nodes.new('ShaderNodeLayerWeight');fr.inputs[0].default_value=.22;nt.links.new(fr.outputs['Facing'],mx.inputs[0]);nt.links.new(tr.outputs[0],mx.inputs[1]);nt.links.new(gl.outputs[0],mx.inputs[2]);nt.links.new(mx.outputs[0],ou.inputs[0])
    bpy.ops.mesh.primitive_cylinder_add(vertices=72,radius=gr+.006,depth=gh,location=(gx,gy,gh/2),end_fill_type='NOTHING');g_=bpy.context.object;g_.data.materials.append(gm);[setattr(p,'use_smooth',True) for p in g_.data.polygons];g_.visible_shadow=False
    for z_,t_,r_ in((.012,.030,.05),(gh,.05,.05)):
        bpy.ops.mesh.primitive_torus_add(major_radius=gr+.03,minor_radius=t_,major_segments=72,minor_segments=10,location=(gx,gy,z_));q_=bpy.context.object;q_.scale=(1,1,.8);q_.data.materials.append(mr);[setattr(p,'use_smooth',True) for p in q_.data.polygons]
c=cam(CF[0],CF[1],CF[2],CF[3],3.5 if v!='feet' else 5);c.data.sensor_fit='VERTICAL';c.data.sensor_height=36;sc.camera=c
rig=bpy.data.objects.new('rig',None);bpy.context.collection.objects.link(rig);c.parent=rig
sgn=-1 if v=='back' else 1
fz=-1.55 if v.startswith('face') else 0
area((2.2,-3*sgn,3.2+fz),(0,0,1+fz),260,1.6,(1,.94,.86),rig);area((-2.6,2.2*sgn,2.6+fz),(0,0,1+fz),240,1.4,(.6,.82,1),rig);area((-.9,-2.0,2.1+fz),(0,0,1.5+fz),45,.45,(.8,.9,1),rig) if v.startswith('face') else area((1.5,-2.5*sgn,1.0+fz),(0,0,.9+fz),60,2,(.8,.9,1),rig)
P0=d['ref_hips']*.97 if who=='A' else d['H'][:,list(d['names']).index('Hips')]
c0=(P0[:L]-np.arange(L)[:,None]/L*tv).mean(0)
if v.startswith('face'):   # the camera goes with the head (position and smoothed heading), so only the face's own changes show
    from scipy.ndimage import gaussian_filter1d as gf1
    hi=list(d['names']).index('Head');RH_=np.array(ob.data.bones['Head'].matrix_local.to_3x3());fw=(d['G'][:,hi].astype(float)@RH_.T)@np.array([0,-1.,0]);fw[:,2]=0;cyc=S.get('loop');FY=np.unwrap(np.arctan2(fw[:,0],-fw[:,1]));FY=gf1(FY,18,mode='nearest');FP=d['H'][:,hi]+np.array([0,0,.035]);FP[:,2]=gf1(FP[:,2],30,mode='nearest')
def facial(f):   # face weights and gaze of the sequence
    if fa is None or 'fw' not in d: return
    from mathutils import Euler
    K=fa.data.shape_keys.key_blocks
    for k,x in zip(d['fn'],d['fw'][f]): K[str(k)].value=float(x)
    for s_ in'LR':
        pb=ob.pose.bones['Eye_'+s_];pb.rotation_mode='QUATERNION';y,p=d['ey'+s_][f];R_=np.array(ob.data.bones['Eye_'+s_].matrix_local)[:3,:3];Q_=np.array(Euler((np.radians(p),0,np.radians(y)),'XYZ').to_matrix());pb.rotation_quaternion=Matrix((R_.T@Q_@R_).tolist()).to_quaternion()
if fa is not None and fa.data.shape_keys.animation_data: fa.data.shape_keys.animation_data_clear()
sc.cycles.transparent_max_bounces=6
for i,f in enumerate(S['frames']):
    fn=f"{out}/{f:05d}.png"
    if os.path.exists(fn): continue
    upd(f);facial(f);rig.location=tuple(d['camA' if who=='A' else 'cam'][f]) if 'cam' in d else (c0[0]+tv[0]*f/L,c0[1]+tv[1]*f/L,0);(setattr(rig,'location',tuple(FP[f%L]+(f//L)*TV)),setattr(rig,'rotation_euler',(0,0,FY[f%L]))) if v.startswith('face') else None;sc.render.filepath=fn;bpy.ops.render.render(write_still=True)
print('DONE',who,v,len(S['frames']))
