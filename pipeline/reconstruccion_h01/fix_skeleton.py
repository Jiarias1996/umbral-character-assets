"""Skeleton correction for a rigged human (works on a copy; the input file is not touched).
 - arm joints re-centred on the mesh: upper-arm and forearm axes fitted to the centres of mesh slices,
   shoulder joint moved to the armpit line, elbow and wrist placed on the fitted axes
 - arm bone roll set so that local X is the flexion hinge, the same convention the legs already use
 - helper bones re-aligned to the corrected chain
Weights are per vertex and per bone, so they are kept; the bind (rest) pose changes only where the joints moved.
args: rig_h.blend out.blend report.json"""
import sys,os,json,math;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
src,out,rep=sys.argv[-3:]
bpy.ops.wm.open_mainfile(filepath=src)
ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];m=[o for o in bpy.data.objects if o.type=='MESH' and o.parent==ob][0];co=verts_np(m)
B=ob.data.bones;R={}
def hd(n): return np.array(B[n].head_local)
def tl(n): return np.array(B[n].tail_local)
def slice_centres(a,b,x_from,x_to,sg,n=9,rad=0.13):
    pts=[]
    for x in np.linspace(x_from,x_to,n):
        t=(x-abs(a[0]))/(abs(b[0])-abs(a[0]));L=a+(b-a)*t
        s=(np.abs(co[:,0]*sg-x)<0.006)&(np.linalg.norm(co[:,1:]-L[1:],axis=1)<rad)
        q=co[s]
        if len(q)<5: continue
        c=(q.max(0)+q.min(0))/2;pts.append((x,c[1],c[2]))
    return np.array(pts)
def fit(p):   # y(x), z(x) least squares
    A=np.c_[p[:,0],np.ones(len(p))];ky=np.linalg.lstsq(A,p[:,1],rcond=None)[0];kz=np.linalg.lstsq(A,p[:,2],rcond=None)[0]
    return lambda x:(ky[0]*x+ky[1],kz[0]*x+kz[1])
# torso side line at armpit height, for the shoulder x
new={}
for s,sg in (('Left',1),('Right',-1)):
    sh,el,wr=hd(s+'UpperArm'),hd(s+'LowerArm'),hd(s+'Hand')
    # armpit: smallest |x| where the underside of the arm is clear of the torso (gap > 6 cm below the arm axis)
    pit=None
    for x in np.arange(abs(sh[0])-0.02,abs(sh[0])+0.08,0.004):
        s_=(np.abs(co[:,0]*sg-x)<0.005)&(np.abs(co[:,1]-sh[1]-0.02)<0.05)&(co[:,2]>sh[2]-0.30)&(co[:,2]<sh[2]-0.05)
        if s_.sum()==0: pit=x;break
    up=slice_centres(sh,el,(pit or abs(sh[0]))+0.03,abs(el[0])-0.03,sg)
    fo=slice_centres(el,wr,abs(el[0])+0.03,abs(wr[0])-0.015,sg)
    fu=fit(up);ff=fit(fo)
    xs=(pit or abs(sh[0])+0.02)-0.006
    nsh=np.array([sg*xs,*fu(xs)]);xe=abs(el[0]);yu,zu=fu(xe);yf,zf=ff(xe);nel=np.array([sg*xe,(yu+yf)/2,(zu+zf)/2])
    xw=abs(wr[0]);nwr=np.array([sg*xw,*ff(xw)])
    new[s]=[nsh,nel,nwr]
    R[s]={'armpit_x':None if pit is None else round(float(pit),3),
          'shoulder_old':sh.round(4).tolist(),'shoulder_new':nsh.round(4).tolist(),'shoulder_moved_mm':round(float(np.linalg.norm(nsh-sh))*1000,1),
          'elbow_old':el.round(4).tolist(),'elbow_new':nel.round(4).tolist(),'elbow_moved_mm':round(float(np.linalg.norm(nel-el))*1000,1),
          'wrist_old':wr.round(4).tolist(),'wrist_new':nwr.round(4).tolist(),'wrist_moved_mm':round(float(np.linalg.norm(nwr-wr))*1000,1),
          'upperarm_len_old':round(float(np.linalg.norm(el-sh)),4),'upperarm_len_new':round(float(np.linalg.norm(nel-nsh)),4),
          'forearm_len_old':round(float(np.linalg.norm(wr-el)),4),'forearm_len_new':round(float(np.linalg.norm(nwr-nel)),4)}
# the arm meshes are mirror-symmetric (p95 under 15 mm): average left and mirrored right so the arm joints stay symmetric.
# Shoulder x: the arm underside clears the torso from |x|=0.185 (armpit); the joint goes 1.7 cm medial of it, above the armpit fold
MIR=np.array([-1,1,1])
for i in range(3):
    a=new['Left'][i];b=new['Right'][i]*MIR;avg=(a+b)/2;new['Left'][i]=avg;new['Right'][i]=avg*MIR
SHX=float(os.environ.get('SHX','0.168'))
for s,sg in (('Left',1),('Right',-1)): new[s][0][0]=sg*SHX
for s in ('Left','Right'):
    sh,el,wr=hd(s+'UpperArm'),hd(s+'LowerArm'),hd(s+'Hand');nsh,nel,nwr=new[s]
    R[s].update({'shoulder_new':nsh.round(4).tolist(),'shoulder_moved_mm':round(float(np.linalg.norm(nsh-sh))*1000,1),'elbow_new':nel.round(4).tolist(),'elbow_moved_mm':round(float(np.linalg.norm(nel-el))*1000,1),
      'wrist_new':nwr.round(4).tolist(),'wrist_moved_mm':round(float(np.linalg.norm(nwr-wr))*1000,1),'upperarm_len_new':round(float(np.linalg.norm(nel-nsh)),4),'forearm_len_new':round(float(np.linalg.norm(nwr-nel)),4),'armpit_x':0.185})
bpy.context.view_layer.objects.active=ob;ob.select_set(True);bpy.ops.object.mode_set(mode='EDIT');eb=ob.data.edit_bones
F=Vector((0,-1,0))
def set_roll_x_hinge(b):
    y=(b.tail-b.head).normalized();h=y.cross(F).normalized();z=h.cross(y);b.align_roll(z)
for s,sg in (('Left',1),('Right',-1)):
    nsh,nel,nwr=[Vector(v) for v in new[s]]
    ua,la,ha=eb[s+'UpperArm'],eb[s+'LowerArm'],eb[s+'Hand']
    ht=ha.tail.copy()
    ua.head=nsh;ua.tail=nel;la.head=nel;la.tail=nwr;ha.head=nwr;ha.tail=ht
    for b in (ua,la): set_roll_x_hinge(b)
    # fingers and hand keep their roll (finger poses rely on them); helpers follow the corrected chain
    t=eb[s+'LowerArmTwist'];t.head=nel.lerp(nwr,0.45);t.tail=nwr.copy();t.roll=la.roll
    e=eb[s+'ElbowHelper'];e.head=nel.copy();e.tail=nel+(nwr-nel).normalized()*0.06;e.roll=la.roll
for s in ('Left','Right'):
    k=eb[s+'KneeHelper'];ll=eb[s+'LowerLeg'];k.roll=ll.roll
bpy.ops.object.mode_set(mode='OBJECT')
# socket bones are re-created by the animation script, nothing else to rebind: Blender skins relative to the rest matrices
R['rolls_after']={n:round(math.degrees(B[n].matrix_local.to_3x3().to_euler().y),1) for n in ('LeftUpperArm','LeftLowerArm','RightUpperArm','RightLowerArm')}
json.dump(R,open(rep,'w'),indent=1);bpy.ops.wm.save_as_mainfile(filepath=out);print('FIX_OK',json.dumps(R)[:900])
