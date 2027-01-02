"""MUN=NN mu_suelo.py [Back Front]: Down_*_Idle and GetUp_* of his variant, resting for real on his own body: the lying pose is let go in the simulator (neck limp, the rest half awake)
and the difference goes to the whole Down loop and fades during the first part of the GetUp"""
from mu_caida import *
from mu_entrega import guarda,pin0,levanta
def base_(nm,v):
    f=f'{O}pase/{MUN}/{nm}__{v}.npz' if v!='a' else (W+f'H/{MUN}/cmp/{nm}.npz' if MUN!='01' else W+f'M/cmp/{nm}.npz');d=np.load(f);return d['G'].astype(float),d['H'].astype(float)
def reposo(G0,H0):
    """G0,H0: one frame lying. lets it settle; returns locals and pelvis"""
    G=np.repeat(G0[None],3,0);H=np.repeat(H0[None],3,0);z=piso_(G[:1],H[:1],1)[1].min();H=H+[0,0,max(-z-.002,0)]
    sp=dict(T0=0,dur=1.6,tone=dict(ne=.015,tr=.35,ca=.5,ro=.5,to=.3,ar=.5,el=.5,mu=.5),soft=dict(),seed=0,ruido=0.);g,p=run(G,H,sp,hipball=True);A_=g[-1,1]@G0[1].T;ps=np.arctan2(A_[1,0]-A_[0,1],A_[0,0]+A_[1,1]);Rz=Ro.from_euler('z',-ps).as_matrix();g1=Rz@g[-1:];L=LOC(g1);q=FING+[I['WeaponSocket_L'],I['WeaponSocket_R']];L[:,q]=LOC(G0[None])[:,q];g1=helpers(GLO(L),L);p1=p[-1:].copy();p1[:,:2]=H0[1,:2]
    g1,p1,ap=apoya(g1,p1,ends=(0,0),rounds=4);z=piso_(g1,FK(g1,p1,p1*0),1)[1].min();p1[:,2]+=max(-z-.005,0);return LOC(g1)[0],p1[0],np.degrees(np.linalg.norm(Ro.from_matrix(tr(LOC(G0[None])[0][DI])@LOC(g1)[0][DI]).as_rotvec(),axis=1)),float(np.degrees(ps))
def hacer(fr,v):
    G,H=base_(f'Down_{fr}_Idle',v);Ls,ps,dg,yw=reposo(G[0],H[0]);L0=LOC(G[:1])[0];D=tr(L0)@Ls;dp=ps-H[0,1]
    L=LOC(G)@D[None];g=helpers(GLO(L),L);p=H[:,1]+dp;g,p,_=apoya(g,p,tol=.005)
    fr_,zz,ix=piso_(g,FK(g,p,p*0),4);z=np.maximum(-zz.min(1)-.006,0);l=gf(maximum_filter1d(np.interp(np.arange(len(g)),fr_,z),15),8.);e=np.minimum(1,np.minimum(np.arange(len(g))/20,np.arange(len(g))[::-1]/20));p=p.copy();p[:,2]+=l*e;h=FK(g,p,H[:,0]);np.savez(f'{O}H/{MUN}/cmp/Down_{fr}_Idle.npz',names=N,G=g.astype(np.float32),H=h,fps=120.,travel=0.,TV=np.zeros(3));m1=medir(g,h)
    G,H=base_(f'GetUp_{fr}',v);n=len(G);w=1-smooth5((np.arange(n)-4)/90);dv=Ro.from_matrix(D).as_rotvec();L=LOC(G)@Ro.from_rotvec((w[:,None,None]*dv[None]).reshape(-1,3)).as_matrix().reshape(n,len(N),3,3);g=helpers(GLO(L),L);p=H[:,1]+w[:,None]*dp
    g,p,ap=apoya(g,p,rounds=3)
    # the trunk, if it still goes in, is lifted
    fr_,zz,ix=piso_(g,FK(g,p,p*0),2);z=np.maximum(-zz.min(1)-.007,0);l=np.interp(np.arange(n),fr_,z);l=gf(maximum_filter1d(l,9),4.);e=np.minimum(1,np.minimum(np.arange(n)/10,np.arange(n)[::-1]/10));p[:,2]+=l*e
    L=LOC(g);gi=GLO(L);h=FK(gi,p,H[:,0]);gi[:,0]=RR[0];np.savez(f'{O}H/{MUN}/cmp/GetUp_{fr}.npz',names=N,G=gi.astype(np.float32),H=h,fps=120.,travel=float(-(H[-1,0]-H[0,0])[1]),TV=H[-1,0]-H[0,0]);m2=medir(gi,h)
    dd=np.load(f'{O}H/{MUN}/cmp/Down_{fr}_Idle.npz');e0=np.abs((h[0]-h[0,0])-(dd['H'][0]-dd['H'][0,0])).max()*1000;e1=np.abs((h[-1]-h[-1,0])-(IDb_[1][0]-IDb_[1][0,0])).max()*1000
    print(MUN,fr,v,'ajuste grados max',dg.max().round(1),DRV[int(dg.argmax())],'baja cm',round(float(dp[2]*100),1),'| Down',{k:m1[k] for k in('hunde','z_cabeza','z_pecho','z_cadera')},'| GetUp hunde',m2['hunde'],m2['donde'],'lift mm',round(float(l.max()*1000),1),'| empalme mm',round(float(e0),3),round(float(e1),3),flush=True)
IDb_=clip('Idle')
if __name__=='__main__':
    for fr in sys.argv[1:] or('Back','Front'): hacer(fr,os.environ.get('VAR') or(VB if fr=='Back' else VF)[MUN])
