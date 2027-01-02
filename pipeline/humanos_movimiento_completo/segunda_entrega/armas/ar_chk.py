"""every exact join at 120 Hz, root-relative, this batch over what was already delivered.  ar_chk.py NN..."""
import sys,json,os,glob,numpy as np
from scipy.spatial.transform import Rotation as Ro
j=json.load(open('/home/claude/work/RS/puntos_de_salida.json'))['transiciones'];TR=[(x['desde'],x['salida_s'],x['a'],x['entrada_s']) for x in j if x['tipo']=='exacto']
TR+=[('Idle',0,'Walk_Back_Start',0),('Walk_Back_Start',-1,'Walk_Back',0),('Walk_Back',0,'Walk_Back',-1),('Walk_Back',0,'Walk_Back_Stop',0),('Walk_Back_Stop',-1,'Idle',0)]
I0='Idle';ch=lambda *a:[(x,-1 if x not in LOOPS else 0,y,0) for x,y in zip(a,a[1:])];LOOPS={'Idle','Idle_Alert','Scared_Idle','Injured_Idle','Cower_Idle','Scared_Walk','Injured_Walk','Limp_Run','Scared_Run','Down_Back_Idle','Down_Front_Idle'}
for k in('Hit_Front','Hit_Back','Hit_Left','Hit_Right','Stagger_Back','Idle_Look_Around'): TR+=ch(I0,k,I0)
TR+=ch(I0,'Knockdown_Back','Down_Back_Idle','GetUp_Back',I0)+ch(I0,'Death_Front','Down_Front_Idle','GetUp_Front',I0)+ch(I0,'Death_Back')+ch(I0,'Idle_Alert_Enter','Idle_Alert','Idle_Alert_Exit',I0)+ch(I0,'Injured_Enter','Injured_Idle','Injured_Exit',I0)+ch('Injured_Idle','Injured_Walk_Start','Injured_Walk','Injured_Walk_Stop','Injured_Idle')
for k in('Scared_Walk','Limp_Run','Scared_Run'): TR+=ch(I0,k+'_Start',k,k+'_Stop',I0)
TR+=ch(I0,'Scared_Enter','Scared_Idle')+[('Scared_Idle',138/60,'Scared_Exit',0)]+ch('Scared_Exit',I0)+ch(I0,'Cower_Enter','Cower_Idle')+[('Cower_Idle',92/60,'Cower_Exit',0)]+ch('Cower_Exit',I0)+[(k,0,k,-1) for k in LOOPS]
TR+=ch(I0,'Fight_Enter')+[('Fight_Enter',-1,'Fight_Idle',0),('Fight_Idle',0,'Fight_Exit',0),('Fight_Exit',-1,I0,0),('Fight_Idle',0,'Fight_Idle',-1)]+[z for k in('Punch_Jab','Punch_Cross','Punch_Hook','Punch_Uppercut','Punch_Combo','Kick_Front','Kick_Round','Kick_Low','Knee_Strike') for z in(('Fight_Idle',0,k,0),(k,-1,'Fight_Idle',0))]+ch(I0,'Punch_Desperate',I0)+ch(I0,'Kick_Shove',I0)

V='/home/claude/work/V2/armas/H/';W='/home/claude/work/H/'
ALL=json.load(open('/home/claude/work/V2/armas/tmp/extra.json')) if os.path.exists('/home/claude/work/V2/armas/tmp/extra.json') else []
OUT=[]
for n in sys.argv[1:]:
    C={};mine=set()
    def get(k):
        if k not in C:
            p=next((x for x in(f'{V}{n}/cmp/{k}.npz',f'{V}{n}/arm/{k}.npz',f'{W}{n}/cmp/{k}.npz',f'{W}{n}/arm/{k}.npz') if os.path.exists(x)),None)
            if p is None: C[k]=None
            else:
                d=np.load(p);C[k]=(d['G'].astype(float),d['H'].astype(float),p.startswith(V))
        return C[k]
    def rel(k,f):
        G,H,_=get(k);f=f%len(G);R=G[f,0];return (H[f]-H[f,0])@R,np.einsum('ji,njk->nik',R,G[f])
    L=[];seen=set()
    def jo(a,sa,b_,sb):
        if (a,sa,b_,sb) in seen or get(a) is None or get(b_) is None or not(get(a)[2] or get(b_)[2]): return
        seen.add((a,sa,b_,sb));fr=lambda s:-1 if s==-1 else int(round(s*120));p,r=rel(a,fr(sa));q,s=rel(b_,fr(sb));e=np.linalg.norm(p-q,axis=1).max()*1000;g=np.degrees(np.linalg.norm((r[1:]-s[1:]).reshape(len(r)-1,-1),axis=1)/2**.5).max();L.append((e,g,a,sa,b_,sb))
    for q in('','Pistol_Low_','Pistol_Aim_','Shotgun_Low_','Shotgun_Aim_'):
        for a,sa,b_,sb in TR: jo(q+a,sa,q+b_,sb)
    for k in [os.path.basename(x)[:-4] for x in glob.glob(f'{W}{n}/arm/*.npz')]:
        for suf in('_Fire_Pump','_Fire','_Reload','_Load','_Pump'):
            if k.endswith(suf):
                b_=k[:-len(suf)];b_=b_ if get(b_) is not None else b_+'_Idle';jo(b_,0,k,0);jo(k,-1,b_,0);break
        if k.endswith('Raise') or k.endswith('Lower'): w_=k.split('_')[0];l,a=w_+'_Low_Idle',w_+'_Aim_Idle';x,y=(l,a) if 'Raise' in k else (a,l);jo(x,0,k,0);jo(k,-1,y,0)
    L.sort(reverse=True,key=lambda x:x[0]);print(n,len(L),'empalmes | peor %.3f mm %.3f grados'%(max(x[0] for x in L),max(x[1] for x in L)),'| mal:',[(round(x[0],2),round(x[1],2),*x[2:]) for x in L if x[0]>.5 or x[1]>.05][:6]);OUT+=[(x[2],x[3],x[4],x[5]) for x in L]
json.dump(sorted(set(OUT)),open('/home/claude/work/V2/armas/tmp/lista_empalmes.json','w'))
