"""MUN=NN mu_hits.py [clip ...]   Hit_*, Stagger_Back of each person -> H/NN/cmp"""
from mu_golpe import *
from mu_entrega import pin0,guarda,IDb,levanta
import json
# base step (a, b, c captured; P: feet planted, whole body simulated), strength, push N s, speed, gesture, direction in degrees, where
P_='planta'
B={
'01':dict(f=1.,v=1.,F=('a',62,0),B=('a',60,10),L=('a',55,0),R=('b',55,0),S=('a',70,0)),
'02':dict(f=1.35,v=1.08,F=('c',58,-15),B=(P_,48,0),L=('b',52,10),R=('a',52,0),S=('b',66,0)),
'03':dict(f=.75,v=1.1,F=('b',58,10,'a'),B=('b',60,0),L=('a',60,-10),R=('a',58,10),S=('b',70,-10)),
'04':dict(f=1.35,v=.95,F=(P_,58,0,'v'),B=('a',52,0),L=('b',50,0),R=('b',50,0),S=('a',62,10)),
'05':dict(f=.9,v=.93,F=('a',55,8,'p'),B=('a',58,-12),L=('a',50,0),R=('b',52,0),S=('a',66,-8)),
'06':dict(f=1.9,v=.95,F=(P_,46,0),B=(P_,46,0),L=(P_,40,0),R=(P_,40,0),S=('a',60,0)),
'07':dict(f=1.,v=1.04,F=('c',60,10),B=('b',52,0),L=('b',52,0),R=('a',56,-12),S=('a',66,12)),
'08':dict(f=.62,v=1.,F=('b',78,-8),B=('b',74,8),L=('a',72,0),R=('b',70,0),S=('b',88,8)),
'09':dict(f=1.15,v=.93,F=('a',54,-12,'v'),B=(P_,44,0),L=('a',48,0),R=('b',48,10),S=('b',60,0)),
'10':dict(f=1.6,v=1.25,F=('c',60,0),B=('a',58,0),L=(P_,46,0),R=('a',56,0),S=('a',66,0)),
'11':dict(f=.8,v=.98,F=('a',66,16),B=('b',60,-8),L=('b',60,0),R=('b',60,-10),S=('b',74,12)),
'12':dict(f=.55,v=.95,F=('a',74,-10),B=('b',62,0),L=('a',60,10),R=('a',60,-10),S=('a',80,0)),
'13':dict(f=.9,v=1.06,F=('b',60,18),B=('a',62,16),L=('b',56,-10),R=('a',56,0),S=('b',70,16)),
'14':dict(f=1.25,v=1.12,F=('c',64,12),B=('b',60,12),L=('a',56,0),R=('b',56,0),S=('a',70,-12)),
}
NM=dict(F='Hit_Front',B='Hit_Back',L='Hit_Left',R='Hit_Right',S='Stagger_Back');YAW=dict(F=180,B=0,S=180)
def uno(k,verb=True):
    c=B[MUN];b,J,ya,*ge=c[k];nm=NM[k];f=c['f'];g=np.random.default_rng(int(MUN)*7+ord(k))
    if b==P_: G,H=(x[:1] for x in pre('Idle'));n=int(104/c['v']**.5);G,H=np.repeat(G,n,0),np.repeat(H,n,0)
    else: G,H=pre(f'{nm}__{b}');G,H=ritmo(G,H,c['v'])
    # which way: the steps of the clip say it for the sides
    if k in'LR': dx=H[-1,0,0]-H[0,0,0];yaw=(90 if dx>0 else -90) if b!=P_ else (-90 if k=='L' else 90);
    else: yaw=YAW[k]
    a=np.radians(yaw+ya);J3=np.array([np.sin(a)*J,-np.cos(a)*J,0]);side_='LeftUpperArm' if ya*(1 if k in'FS' else -1)>6 else 'RightUpperArm' if ya*(1 if k in'FS' else -1)<-6 else None
    imp=[(0,34,'UpperChest',J3*(1 if side_ is None else .65)),(0,30,'Head',J3*(.05 if k!='S' else .07))]
    if side_: imp.append((0,34,side_,J3*.32))
    if b==P_: imp.append((0,36,'Hips',J3*.35))
    T=(len(G)-1)/FPS;gs=[]
    fl=flexa(20 if k in'FS' else 0,0) if f<1.7 else flexa(9)
    if k in'FS': gs.append((.05,.24,.34,.7,{x:fl[x] for x in('Spine','Chest','UpperChest')},.45))      # the trunk closes after the blow (by hand)
    if ge: m_=dict(p=pecho,v=vientre,a=pecho)[ge[0]];s='Right' if int(MUN)%2 else 'Left';gs.append((.06,.34,T-.5,T-.12,m_(s),.95))
    r=golpe(G,H,dict(tono=tn(f,.8),imp=imp,gesto=gs,planta=b==P_,kp=1300*f))
    if r is None: print(MUN,nm,'explota');return
    g_,p=r;L=LOC(g_);L,p=pin0(L,p,IDb[0][0],IDb[1][0,1],3)
    # exact end
    o=(H[-1,0])*[1,1,0];w=smooth5((np.arange(len(L))-(len(L)-1-20))/20);L=sl(L,np.broadcast_to(LOC(IDb[0][:1]),L.shape).copy(),np.broadcast_to(w[:,None],(len(L),len(N))).copy());p=p+w[:,None]*(IDb[1][0,1]-IDb[1][0,0]+o-p[-1]);g_=GLO(L);o0=H[:,0];g_,p,ap=apoya(g_,p);h=FK(g_,p,o0);g_[:,0]=RR[0]
    np.savez(f'/home/claude/work/V2/muertes/H/{MUN}/cmp/{nm}.npz',names=N,G=g_.astype(np.float32),H=h,fps=120.,travel=float(-(h[-1,0]-h[0,0])[1]),TV=h[-1,0]-h[0,0])
    an=np.degrees(Ro.from_matrix(tr(G[:,I['UpperChest']])@g_[:,I['UpperChest']]).magnitude());fr,zz,ix=piso_(g_,h,4);hv=np.linalg.norm(np.diff(h[:,I['Head']],axis=0),axis=1).max()*120
    print(MUN,nm,b,'n',len(g_),'tronco grados',an.max().round(1),'@',int(an.argmax()),'cabeza m/s',hv.round(1),'piso mm',round(float(zz.min()*1000),1),ap,flush=True)
if __name__=='__main__':
    os.makedirs(f'/home/claude/work/V2/muertes/H/{MUN}/cmp',exist_ok=True)
    for k in(sys.argv[1:] or 'FBLRS'): uno(k)
