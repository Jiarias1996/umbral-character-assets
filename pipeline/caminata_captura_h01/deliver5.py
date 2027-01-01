"""one .blend/.glb with many clips, baked in a single process (same keys as bake.py + deliver3.py). deliver5.py src.blend out dir:filter ...   layers (npz with `huesos`) keep only their own bones"""
import bpy,sys,re,json,struct,os,glob,numpy as np
from mathutils import Matrix
src,out,*cl=sys.argv[1:];code=open('/home/claude/scripts/bake.py').read().replace('t=np.linspace(0,L_,round(L_/step)+1)','t=np.interp(np.arange(131),[0,30,63,96,130],[0,60,126,192,261]) if L_==261 and "Walk" in act else np.interp(np.arange(167),[0,138,166],[0,275,332]) if act=="Scared_Idle" else np.linspace(0,L_,round(L_/step)+1)')   # Walk: the four exits fall on whole frames at 60 fps
code=code.replace('if L_%step:','if L_%step or act=="Scared_Idle":');a0=code.index('L_=len(G)-1');a1=code.index("print('BAKE'")
bpy.ops.wm.open_mainfile(filepath=src);names=[];add={};quiet=set()
for c in cl:
    dr,flt=c.split(':')
    for f in sorted(glob.glob(dr+'/*.npz')):
        act=os.path.basename(f)[:-4]
        if not re.match(flt,act): continue
        d=np.load(f);N=[str(x) for x in d['names']];G=d['G'];H=d['H'];step=2;g_=dict(bpy=bpy,np=np,Matrix=Matrix,d=d,N=N,G=G,H=H,step=step,act=act,nz=f);exec(code[a0:a1],g_)
        if g_['e']*1000>.25: print('ERROR',act,g_['e']*1000)
        names.append(act)
        if act!='Idle' and not act.startswith(('Pistol','Shotgun')) and np.abs(d['H'][:,0]-d['H'][0,0]).max()<1e-4: quiet.add(act)
        if 'huesos' in d.files:
            add[act]=set(map(str,d['huesos']));cb=bpy.data.actions[act].layers[0].strips[0].channelbags[0]
            for fc in [x for x in cb.fcurves if re.search(r'bones\["(.+?)"\]',x.data_path).group(1) not in add[act]]: cb.fcurves.remove(fc)
for a in list(bpy.data.actions):
    if a.name not in names: bpy.data.actions.remove(a)
ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];STILL=('Idle','Fire','Reload','Pump','Load')
for n in names:
    if n in add or n in quiet or n.endswith(('Raise','Lower')) or ('_' in n and n.split('_',2)[-1] in STILL and n.startswith(('Pistol','Shotgun'))): continue
    ip=bpy.data.actions[n].copy();ip.name=n+'_InPlace';ip.use_fake_user=True
    for f in ip.layers[0].strips[0].channelbags[0].fcurves:
        if f.data_path.startswith('pose.bones["Root"]'):   # neither path nor heading: the game moves and turns the character
            k=len(f.keyframe_points);v=[0.0]*(2*k);f.keyframe_points.foreach_get('co',v);v[1::2]=[v[1]]*k;f.keyframe_points.foreach_set('co',v);f.update()
ob.animation_data.action=bpy.data.actions[names[0]];bpy.context.scene.frame_start=0;bpy.context.scene.frame_set(0)
for _ in range(10): bpy.data.orphans_purge()
bpy.ops.wm.save_as_mainfile(filepath=out+'.blend',compress=True);bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.objects:
    if o.type in('ARMATURE','MESH'): o.select_set(True)
bpy.ops.export_scene.gltf(filepath=out+'.glb',export_format='GLB',use_selection=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_image_format='AUTO',export_yup=True,export_apply=False,export_tangents=True)
if add:   # the exporter samples every bone: leave in each layer only the bones it may move
    b=open(out+'.glb','rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);R=b[20+n:]
    for a in J['animations']:
        if a['name'] in add:
            ch=[c for c in a['channels'] if J['nodes'][c['target']['node']]['name'] in add[a['name']] and c['target']['path']=='rotation'];a['samplers']=[a['samplers'][c['sampler']] for c in ch]
            for i,c in enumerate(ch): c['sampler']=i
            a['channels']=ch;print(a['name'],len(ch),'canales')
    j=json.dumps(J,separators=(',',':')).encode();j+=b' '*(-len(j)%4);open(out+'.glb','wb').write(b[:8]+struct.pack('<I',20+len(j)+len(R))+struct.pack('<I',len(j))+b[16:20]+j+R)
print('EXPORTED',len(names),'clips',len(bpy.data.actions),'acciones',os.path.getsize(out+'.glb')/1e6,'MB')
