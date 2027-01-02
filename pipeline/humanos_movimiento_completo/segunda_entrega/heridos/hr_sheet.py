"""dense strips with the real mesh. hr_sheet.py out.png K 'NN|clip.npz|view(s)|a:b(frames or fractions)' ...   one row per view.   env SW SH SA SC ZC"""
import bpy,sys,os,math;sys.path.insert(0,'/home/claude/scripts');import numpy as np
from PIL import Image,ImageDraw
out=sys.argv[1];K=int(sys.argv[2]);rows=[];HW='/home/claude/work/H/';HB='/home/claude/work/V2/heridos/H/'
for r in sys.argv[3:]:
    if '|@' in r: n,q=r.split('|@');q=q.split(',');rows.append((n,'@',q,None));K=max(K,len(q));continue   # NN|@Clip:frac:view,...
    n,p,v,*ab=r.split('|');ab=ab[0].split(':') if ab else ['0','-1']
    for x in v: rows.append((n,p,x,ab))
SZ=(int(os.environ.get('SW','120')),int(os.environ.get('SH','190')));sheet=Image.new('RGB',(K*SZ[0],len(rows)*SZ[1]));done=None;AZ={'s':90,'f':0,'q':35,'b':180,'z':-90,'w':-35,'t':0}
for ri,(n,p,v,ab) in enumerate(rows):
    if done!=n:
        rg=np.load('/home/claude/work/FC/rig.npz' if n=='01' else f'{HW}{n}/rig.npz');RH,RR,V,W=rg['head'],rg['R'],rg['v'],rg['W'];NB=len(rg['names'])
        bpy.ops.wm.open_mainfile(filepath='/home/claude/work/FC/base_2k_cara.blend' if n=='01' else f'{HW}{n}/base_2k_cara.blend');ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];me=[o for o in bpy.data.objects if o.type=='MESH' and o.parent==ob][0];me.modifiers.clear()
        for o in list(bpy.data.objects):
            if o.type in('LIGHT','CAMERA') or (o.type=='MESH' and o!=me): bpy.data.objects.remove(o)
        s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=int(os.environ.get('SA','3'));s.cycles.use_denoising=True;s.render.threads_mode='FIXED';s.render.threads=1
        w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.62,.66,.7,1);w.node_tree.nodes['Background'].inputs[1].default_value=.9
        l=bpy.data.lights.new('l','SUN');l.energy=2.6;lo=bpy.data.objects.new('l',l);lo.rotation_euler=(math.radians(45),0,math.radians(-30));s.collection.objects.link(lo);bpy.ops.mesh.primitive_plane_add(size=60);c=bpy.data.cameras.new('c');c.type='ORTHO';co=bpy.data.objects.new('c',c);s.collection.objects.link(co);s.camera=co;s.render.resolution_x,s.render.resolution_y=SZ;done=n
    def load(p): d=np.load(p if '/' in p else f'{HB}{n}/cmp/{p}.npz');return d['G'].astype(float),d['H'].astype(float)
    if p=='@': fr=[(x.split(':')[0],float(x.split(':')[1]),x.split(':')[2]) for x in v]
    else: G,H=load(p);m=len(G)-1;a,b=(float(x)*m if '.' in x else (int(x) if int(x)>=0 else m+1+int(x)) for x in ab);fr=[(p,a+(b-a)*k/max(K-1,1),v) for k in range(K)]
    for k,(pp,f,vw) in enumerate(fr):
        if p=='@': G,H=load(pp);f=f*(len(G)-1)
        f=int(round(f));v=vw;M=G[f]@np.swapaxes(RR,1,2);P=sum(W[:,i:i+1]*((V-RH[i])@M[i].T+H[f,i]) for i in range(NB) if W[:,i].any());me.data.vertices.foreach_set('co',P.ravel().astype(np.float32));me.data.update();az=math.radians(AZ[v]);ctr=H[f,1]
        zc=float(os.environ.get('ZC','.86'));up=.5;co.location=(ctr[0]+math.sin(az)*8,ctr[1]-math.cos(az)*8,zc+up);co.rotation_euler=(math.pi/2-math.atan(up/8),0,az);c.ortho_scale=float(os.environ.get('SC','2.0'))
        if v=='t': co.location=(ctr[0],ctr[1],9);co.rotation_euler=(0,0,0)
        q=f'/tmp/hr_{os.getpid()}.png';s.render.filepath=q;bpy.ops.render.render(write_still=True);im=Image.open(q).convert('RGB');ImageDraw.Draw(im).text((3,2),(f'{n} {os.path.basename(pp).replace(".npz","")} ' if k==0 or p=='@' else '')+f'{f}',fill=(20,20,20));sheet.paste(im,(k*SZ[0],ri*SZ[1]))
sheet.save(out,quality=88);print('OK',out)
