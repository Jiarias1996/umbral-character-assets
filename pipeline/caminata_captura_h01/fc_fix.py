"""Face rigid with the skull; the bending stays in the neck. Only vertex weights change (no vertex, normal, UV, bone or texture is touched).
fc_fix.py in.blend out.blend     (works on base_2k.blend and on the delivery blends: same mesh, same vertex order)"""
import bpy,numpy as np,sys,json,os
I,O=sys.argv[-2:];C=dict(top=.7,bot=.2,drop=.06,collar=.5,near=.03);C.update(json.loads(os.environ.get('FCC','{}')))
bpy.ops.wm.open_mainfile(filepath=I);ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];me=[o for o in bpy.data.objects if o.type=='MESH' and o.parent==ob][0];n=len(me.data.vertices);assert n==14621
v=np.empty(n*3,np.float32);me.data.vertices.foreach_get('co',v);v=v.reshape(-1,3).astype(float);e=np.empty(len(me.data.edges)*2,np.int32);me.data.edges.foreach_get('vertices',e);e=e.reshape(-1,2)
p=np.arange(n)                      # connected pieces: body+jacket, skin, sweater neck, hair strands
def fd(a):
    while p[a]!=a: p[a]=p[p[a]];a=p[a]
    return a
for a,b in e:
    a,b=fd(a),fd(b)
    if a!=b: p[max(a,b)]=min(a,b)
l=np.array([fd(i) for i in range(n)]);top=np.array([v[l==i,2].max() if c else 0 for i,c in enumerate(np.bincount(l,minlength=n))])[l];cnt=np.bincount(l,minlength=n)[l]
gn=[g.name for g in me.vertex_groups];W=np.zeros((n,len(gn)))
for q in me.data.vertices:
    for g in q.groups: W[q.index,g.group]=g.weight
hd,nk,uc=(gn.index(x) for x in('Head','Neck','UpperChest'));x,y,z=v.T;near=np.abs(x)<.2
body=cnt==6149;skin=cnt==2985;swe=cnt==175;hair=~body&~skin&~swe&near&(top>1.5)|(~body&~skin&~swe&near&(z>1.42)&(y>.1))
ss=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1))
L=1.432+.34*(y+.012)                # where the sweater meets the neck
U=np.interp(y,[-.03,.009,.055,.087],[1.469,1.497,1.511,1.512])   # jaw line: everything above belongs to the skull
h=ss((z-L)/(U-L));h[(y<-.03)|(y>.10)]=1
N=W.copy();m=skin|swe;h=np.where(swe&(z<L),0,h);q=C['bot']+(C['top']-C['bot'])*ss((z-L+C['drop'])/C['drop']);q=q+(1-q)*h   # neck share of what the skull leaves
N[m]=0;N[m,hd]=h[m];N[m,nk]=((1-h)*q)[m];N[m,uc]=((1-h)*(1-q))[m]
N[hair]=0;N[hair,hd]=1
j=body&near&(z>1.25);k=W[j,hd]+(1-C['collar'])*W[j,nk];N[j,uc]+=k;N[j,nk]=C['collar']*W[j,nk];N[j,hd]=0     # the jacket collar follows the chest, not the chin
if C['near']:                      # where the collar touches the neck it moves with it, so the two do not cross
    from scipy.spatial import cKDTree
    b=np.where(body&near&(z>1.385))[0];s=np.where(m&(y<.11))[0];d,i=cKDTree(v[s]).query(v[b],k=4);w=1/(d+.002);w/=w.sum(1,keepdims=True);a=ss(1-(d[:,0]-.006)/C['near'])[:,None];N[b]=a*(N[s[i]]*w[:,:,None]).sum(1)+(1-a)*N[b]
    k=np.sort(N,1)[:,-4][:,None];N=np.where(N<k,0,N)
N[N<1e-4]=0;N/=N.sum(1,keepdims=True);assert (N>0).sum(1).max()<=4
ch=np.where(np.abs(N-W).max(1)>1e-6)[0];print('pieces skin',skin.sum(),'sweater',swe.sum(),'hair',hair.sum(),'jacket',(np.abs(N-W).max(1)[body]>1e-6).sum(),'changed',len(ch),'rigid',(N[:,hd]>.9999).sum())
for i in ch:
    i=int(i)
    for g in np.where(W[i]>0)[0]: me.vertex_groups[int(g)].remove([i])
    for g in np.where(N[i]>0)[0]: me.vertex_groups[int(g)].add([i],float(N[i,g]),'REPLACE')
w=np.empty(n*3,np.float32);me.data.vertices.foreach_get('co',w);assert (w.reshape(-1,3)==v.astype(np.float32)).all()
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(O),copy=True)
