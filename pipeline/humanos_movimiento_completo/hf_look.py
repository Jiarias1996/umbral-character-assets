"""sheet of close-ups. hf_look.py NN out.jpg [clip:frame[:view] ...]   'orig' = the head before, default = the usual ten"""
import sys,json,os;sys.path.insert(0,'/home/claude/scripts')
from rcommon import *;import numpy as np
from mathutils import Matrix,Euler
from PIL import Image,ImageDraw,ImageFont
n,out=sys.argv[1:3];H=f'/home/claude/work/H/{n}/';SZ=int(os.environ.get('SZ','380'));SA=int(os.environ.get('SA','10'));NC=int(os.environ.get('NC','5'));ZO=float(os.environ.get('ZO','1.45'));DZ=float(os.environ.get('DZ','0'));EL=float(os.environ.get('EL','2'))
L=sys.argv[3:] or ['orig','Neutral','Blink:8','Eyes_Look_Left:0','Face_Fear:0','Face_Pain_Hit:10','Face_Pain:0','Face_Scream:30','Face_Dead:0','Face_Alert:30'];C=json.load(open(H+'ex/clips.json'))['clips'];c_=json.load(open(H+'cara.json'));T0=np.load(H+'ex/build.npz')['T0']/1000
V=[0,35] if not sys.argv[3:] else [0];J=[(l.split(':')+[None]*3)[:3] for l in L];J=[(a,int(b or 0),float(v) if v is not None else w) for w in V for a,b,v in J];I=[None]*len(J)
NM={'orig':'original','Neutral':'neutra nueva','Blink':'parpadeo','Eyes_Look_Left':'mira a su izquierda','Face_Fear':'miedo','Face_Pain_Hit':'golpe','Face_Pain':'dolor','Face_Scream':'grito','Face_Dead':'muerte','Face_Alert':'alerta'}
ft=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',15)
for pas in('orig','new'):
    idx=[i for i,j in enumerate(J) if (j[0]=='orig')==(pas=='orig')]
    if not idx: continue
    bpy.ops.wm.open_mainfile(filepath=H+('base_2k_cara.blend' if pas=='orig' else 'base_2k_expr.blend'));sc=studio(SZ,SZ,SA,exposure=.1);sc.render.threads_mode='FIXED';sc.render.threads=1
    ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];fa=bpy.data.objects.get('UMBRAL_Face');ob.animation_data_clear();c=cam(0,1.35,1.58,90,0);c.data.sensor_fit='VERTICAL';sc.camera=c
    if fa: fa.data.shape_keys.animation_data_clear()
    area((1.6,-2.2,2.6),(0,0,1.5),120,1.4,(1,.94,.86));area((-2,1.4,2.3),(0,0,1.5),110,1.2,(.6,.82,1));area((-.6,-2.4,1.5),(0,0,1.5),22,1.,(.8,.9,1))
    for i in idx:
        a,f,vw=J[i];q=C.get(a)
        if fa:
            for k in fa.data.shape_keys.key_blocks:
                if k.name!='Basis': k.value=q['formas'].get(k.name,[0]*(f+1))[f] if q else 0
            for s in'LR':
                pb=ob.pose.bones['Eye_'+s];pb.rotation_mode='QUATERNION';y,p=(q['ojos'][s][f] if q and q['ojos'] else (0,0));R=np.array(ob.data.bones['Eye_'+s].matrix_local.to_3x3());Q=np.array(Euler((math.radians(p),0,math.radians(y)),'XYZ').to_matrix());pb.rotation_quaternion=Matrix((R.T@Q@R).tolist()).to_quaternion()
        ct=Vector((T0[0]-.0016,-.045+T0[1],1.557+T0[2]+DZ));yaw=math.radians(vw);e=math.radians(EL);q_=Vector((math.sin(yaw)*math.cos(e),-math.cos(yaw)*math.cos(e),math.sin(e)));c.data.lens=90*ZO;c.location=ct+q_*1.35;c.rotation_euler=(-q_).to_track_quat('-Z','Y').to_euler();fn=f'{out}_{i}.png';sc.render.filepath=fn;bpy.ops.render.render(write_still=True);im=Image.open(fn).convert('RGB');os.remove(fn);ImageDraw.Draw(im).text((6,6),f"{n} {NM.get(a,a)}",fill='white',font=ft);I[i]=im
nr=-(-len(I)//NC);S=Image.new('RGB',(NC*SZ,nr*SZ));[S.paste(x,(i%NC*SZ,i//NC*SZ)) for i,x in enumerate(I)];S.save(out,quality=92);print('DONE',out)
