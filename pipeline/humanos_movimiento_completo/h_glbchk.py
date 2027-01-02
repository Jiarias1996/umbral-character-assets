"""h_glbchk.py NN file.glb npzdir prefixes out.json  (each human has his own timing)   checks straight from the delivered GLB, no Blender: every clip against its npz, every exact join of the exit table, layers and face weights. glball.py file.glb npzdir prefixes(comma, - for none) out.json"""
import sys,json,struct,os,numpy as np
from scipy.spatial.transform import Rotation as Ro
sys.path.insert(0,'/home/claude/scripts');from h_tempo import frames,seg
n_,g,D,pre,o=sys.argv[1:6];b=open(g,'rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);B=b[20+n+8:];N=J['nodes'];par={c:i for i,x in enumerate(N) for c in x.get('children',[])}
T={5126:('<f4',4),5123:('<u2',2),5121:('u1',1),5122:('<i2',2),5125:('<u4',4)}
def acc(i):
    a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];c={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];t=T[a['componentType']][0];x=np.frombuffer(B,t,a['count']*c,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c);return x/32767. if t=='<i2' else x
jn=[i for i in J['skins'][0]['joints'] if not N[i]['name'].startswith('Eye_')];nm=[N[i]['name'] for i in jn];order=[];
def add(i):
    if i in order: return
    if i in par: add(par[i])
    order.append(i)
for i in jn: add(i)
AN={a['name']:a for a in J['animations']};C={};root=[i for i in jn if N[i]['name']=='Root'][0]
def play(k):
    if k in C: return C[k]
    a=AN[k];ch={};L=0
    for q in a['channels']: s=a['samplers'][q['sampler']];t=acc(s['input'])[:,0];L=max(L,round(t[-1]*60));ch[q['target']['node'],q['target']['path']]=(t,acc(s['output']))
    f=np.arange(L+1)/60.;R={};P={}
    for i in order:
        q=ch.get((i,'rotation'));p=ch.get((i,'translation'))
        def smp(c,d): 
            if c is None: return np.tile(np.array(d,float),(L+1,1))
            x=np.clip(np.round(f*60-c[0][0]*60).astype(int),0,len(c[1])-1) if len(c[0])==L+1 else np.searchsorted(c[0],f-1e-4).clip(0,len(c[1])-1);return c[1][x].astype(float)
        r=Ro.from_quat(smp(q,N[i].get('rotation',[0,0,0,1])));t=smp(p,N[i].get('translation',[0,0,0]))
        if i in par: R[i]=R[par[i]]*r;P[i]=P[par[i]]+R[par[i]].apply(t)
        else: R[i]=r;P[i]=t
    C[k]=(np.stack([P[i] for i in jn],1),[R[i] for i in jn],P[root],R[root]);return C[k]
def rel(k,f):   # relative to the root bone, as the engine plays it
    P,R,p,r=play(k);f=f%len(p) if f>=0 else len(p)+f;ri=r[f].inv();h=ri.apply(P[f]-p[f]);return h,[ri*x[f] for x in R]
out=dict(clips=len(AN),contra_npz={},empalmes={});w=0
A=np.array([[1,0,0],[0,0,1],[0,-1,0]],float)
for k in AN:
    if k.endswith('_InPlace') or k.startswith(('Add_','Look_','Breath_')) or not os.path.exists(f'{D}/{k}.npz'): continue
    d=np.load(f'{D}/{k}.npz');H=d['H'];L=len(H)-1;n2=len(play(k)[2])-1;t=frames(n_,k,L) if len(frames(n_,k,L))==n2+1 else 1/0;i0=np.minimum(t.astype(int),L-1);u=(t-i0)[:,None,None];h=(H[i0]*(1-u)+H[i0+1]*u)@A.T;ix=[[str(x) for x in d['names']].index(x) for x in nm];e=np.linalg.norm(play(k)[0]-h[:,ix],axis=2).max()*1000;out['contra_npz'][k]=round(float(e),2)
j=json.load(open('/home/claude/work/RS/puntos_de_salida.json'))['transiciones'];TR=[(x['desde'],x['salida_s'],x['a'],x['entrada_s']) for x in j if x['tipo']=='exacto']
TR+=[('Idle',0,'Walk_Back_Start',0),('Walk_Back_Start',-1,'Walk_Back',0),('Walk_Back',0,'Walk_Back',-1),('Walk_Back',0,'Walk_Back_Stop',0),('Walk_Back_Stop',-1,'Idle',0)]
I0='Idle';ch=lambda *a:[(x,-1 if x not in LOOPS else 0,y,0) for x,y in zip(a,a[1:])];LOOPS={'Idle','Idle_Alert','Scared_Idle','Injured_Idle','Cower_Idle','Scared_Walk','Injured_Walk','Limp_Run','Scared_Run','Down_Back_Idle','Down_Front_Idle'}
for k in('Hit_Front','Hit_Back','Hit_Left','Hit_Right','Stagger_Back','Idle_Look_Around'): TR+=ch(I0,k,I0)
TR+=ch(I0,'Knockdown_Back','Down_Back_Idle','GetUp_Back',I0)+ch(I0,'Death_Front','Down_Front_Idle','GetUp_Front',I0)+ch(I0,'Death_Back')+ch(I0,'Idle_Alert_Enter','Idle_Alert','Idle_Alert_Exit',I0)+ch(I0,'Injured_Enter','Injured_Idle','Injured_Exit',I0)+ch('Injured_Idle','Injured_Walk_Start','Injured_Walk','Injured_Walk_Stop','Injured_Idle')
for k in('Scared_Walk','Limp_Run','Scared_Run'): TR+=ch(I0,k+'_Start',k,k+'_Stop',I0)
TR+=ch(I0,'Scared_Enter','Scared_Idle')+[('Scared_Idle',138/60,'Scared_Exit',0)]+ch('Scared_Exit',I0)+ch(I0,'Cower_Enter','Cower_Idle')+[('Cower_Idle',92/60,'Cower_Exit',0)]+ch('Cower_Exit',I0)+[(k,0,k,-1) for k in LOOPS]
TR+=ch(I0,'Fight_Enter')+[('Fight_Enter',-1,'Fight_Idle',0),('Fight_Idle',0,'Fight_Exit',0),('Fight_Exit',-1,I0,0),('Fight_Idle',0,'Fight_Idle',-1)]+[z for k in('Punch_Jab','Punch_Cross','Punch_Hook','Punch_Uppercut','Punch_Combo','Kick_Front','Kick_Round','Kick_Low','Knee_Strike') for z in(('Fight_Idle',0,k,0),(k,-1,'Fight_Idle',0))]+ch(I0,'Punch_Desperate',I0)+ch(I0,'Kick_Shove',I0)
CY=tuple(LOOPS)+('Walk','Run','Walk_Back','Strafe_Left','Strafe_Right','Stealth');dur=lambda k:len(play(k)[2])-1
LN={}
def ln(k):
    if k not in LN: LN[k]=len(np.load(f'{D}/{k}.npz')['H'])-1
    return LN[k]
def jo(a,sa,b_,sb):
    if sa not in(-1,0): sa=seg(n_,a,ln(a),sa) if round(sa*120)<ln(a)-1 else -1
    if sb not in(-1,0): sb=seg(n_,b_,ln(b_),sb) if round(sb*120)<ln(b_)-1 else -1
    fr=lambda k,s:-1 if s==-1 else int(round(s*60))
    p,r=rel(a,fr(a,sa));q,s=rel(b_,fr(b_,sb));e=np.linalg.norm(p-q,axis=1).max()*1000;g_=max(np.degrees((x.inv()*y).magnitude()) for x,y,m in zip(r,s,nm) if m!='Root');out['empalmes'][f'{a}@{sa} -> {b_}@{sb}']=(round(float(e),3),round(float(g_),3))
miss=set()
for q in pre.split(','):
    q='' if q=='-' else q
    for a,sa,b_,sb in TR:
        if q+a in AN and q+b_ in AN: jo(q+a,sa,q+b_,sb)
        else: miss.add((q+a,q+b_))
for k in list(AN):
    if k.endswith('_InPlace') or not k.startswith(('Pistol','Shotgun')): continue
    for suf in('_Fire_Pump','_Fire','_Reload','_Load','_Pump'):
        if k.endswith(suf): b_=k[:-len(suf)];b_=b_ if b_ in AN else b_+'_Idle';jo(b_,0,k,0);jo(k,-1,b_,0);break
    if k.endswith('Raise') or k.endswith('Lower'): w_=k.split('_')[0];l,a=w_+'_Low_Idle',w_+'_Aim_Idle';x,y=(l,a) if 'Raise' in k else (a,l);jo(x,0,k,0);jo(k,-1,y,0)
v=sorted(out['empalmes'].items(),key=lambda x:-x[1][0]);print(os.path.basename(g),len(AN),'animaciones |',len(v),'empalmes, peores',v[:4],'| contra npz',sorted(out['contra_npz'].items(),key=lambda x:-x[1])[:3],'| sin par:',len(miss),sorted(miss)[:4])
json.dump(out,open(o,'w'),indent=1)
