"""blows: the steps are captured (kinematic legs and pelvis), the trunk, head and arms are simulated on top with the strength and mass of each person.
golpe(clip, sp): sp: tono, imp [(s,ms,bone,(x,y,z) N s for 75 kg)], gesto [(t0,t1,t2,t3,{bone: local},weight)], planta: True = the whole body is simulated on planted feet"""
from mu_final import *
LOW=('Hips',)+tuple(F+b for F in full.values() for b in('UpperLeg','LowerLeg','Foot','Toes'))
BALL.update({'Spine':60,'Chest':60,'UpperChest':50,'Neck':60,'Head':50,'Shoulder':50,'UpperArm':125})
def golpe(G,H,sp,end=.28):
    m,M,_,mass=get();m.body_gravcomp[:]=1 if not sp.get('planta') else 0;ks=mass/75.;n=len(G);Qr=M.q(G,H[:,1]);d=mujoco.MjData(m);d.qpos[:]=Qr[0];planta=sp.get('planta');arm0=m.dof_armature.copy()
    for a in range(3,4): pass
    for j in range(1,m.njnt):      # quaternions without sign jumps
        if m.jnt_type[j]==1: a=m.jnt_qposadr[j];Qr[:,a:a+4]=quatfix(Qr[:,a:a+4])
    Qr[:,3:7]=quatfix(Qr[:,3:7]);V_=np.zeros((n,m.nv))
    for f in range(n): mujoco.mj_differentiatePos(m,V_[f],(min(f+1,n-1)-max(f-1,0))/FPS,Qr[max(f-1,0)],Qr[min(f+1,n-1)])
    V_[0]=0;lowq=[];lowv=[]
    if not planta:
        lowq=list(range(7));lowv=list(range(6))
        for b in LOW[1:]:
            for c in((None,) if KIND[base(b)]!='h3' else 'xzy'): j=m.joint(b if c is None else f'{b}_{c}').id;k=4 if m.jnt_type[j]==1 else 1;lowq+=list(range(m.jnt_qposadr[j],m.jnt_qposadr[j]+k));lowv+=list(range(m.jnt_dofadr[j],m.jnt_dofadr[j]+(3 if k==4 else 1)))
        m.dof_armature[lowv]=1e5
    jn=[(b,m.joint(b if c is None else f'{b}_{c}').id) for b in DRV[1:] for c in((None,) if KIND[base(b)]!='h3' else 'xzy')];tn=sp.get('tono',1.);bid={b:m.body(b).id for b in DRV};z=sp.get('zeta',1.)
    L0=LOC(G);Q=np.zeros((n,m.nq));Q[0]=Qr[0];ges=[]
    for t0,t1,t2,t3,go,w in sp.get('gesto',[]):
        ges.append((t0,t1,t2,t3,go,w))
    Lt=L0.copy();tt=np.arange(n)/FPS
    for t0,t1,t2,t3,go,w in ges:
        e=smooth5((tt-t0)/max(t1-t0,1e-3))*(1-smooth5((tt-t2)/max(t3-t2,1e-3)))*w
        for b,x in go.items(): i=I[b];Lt[:,i]=sl(Lt[:,i],np.broadcast_to(x,Lt[:,i].shape).copy(),e)
    Qt=M.q(GLO(Lt),H[:,1]) if ges else Qr
    for j in range(1,m.njnt):
        if m.jnt_type[j]==1: a=m.jnt_qposadr[j];Qt[:,a:a+4]=quatfix(Qt[:,a:a+4])
    sg=.035  # extra damping of an awake joint
    for f in range(n-1):
        t=f/FPS
        for b,j in jn:
            bb=base(b);a=cur(tn.get(GR[bb],tn.get('*',1.)) if isinstance(tn,dict) else tn,t);K=TONE[bb]*ks*a+SOFT[bb]*.3;m.jnt_stiffness[j]=K;nd=3 if m.jnt_type[j]==1 else 1;k_=m.jnt_qposadr[j];nq=4 if nd==3 else 1;m.qpos_spring[k_:k_+nq]=Qt[f+1,k_:k_+nq];m.dof_damping[m.jnt_dofadr[j]:m.jnt_dofadr[j]+nd]=(PASS[bb]+(.055+sg)*K*z)
        for s in range(SUB):
            u=s/SUB
            if not planta:
                d.qpos[lowq]=Qr[f][lowq]*(1-u)+Qr[f+1][lowq]*u;d.qvel[lowv]=V_[f][lowv]*(1-u)+V_[f+1][lowv]*u;mujoco.mj_normalizeQuat(m,d.qpos)
            d.xfrc_applied[:]=0
            for ti,ms_,b,J in sp.get('imp',[]):
                if ti<=t+s/FPS/SUB<ti+ms_/1000: d.xfrc_applied[bid[b],:3]+=np.array(J,float)*ks/(ms_/1000)
            # the springs pull towards the clip; what the clip itself moves is given as damping reference
            d.qfrc_applied[:]=m.dof_damping*V_[f+1];d.qfrc_applied[:6]=0
            if planta:
                i=bid['Hips'];e=Qr[f+1,:3]-d.qpos[:3];kp=sp.get('kp',900)*ks;d.xfrc_applied[i,:3]+=kp*e-.16*kp*d.qvel[:3];Rb=d.xmat[i].reshape(3,3)
                if s or f:
                    e=Ro.from_matrix(G[f+1,I['Hips']]@Rb.T).as_rotvec();d.xfrc_applied[i,3:]+=ks*(500*e-60*d.cvel[i,:3])
            mujoco.mj_step(m,d)
        if not np.isfinite(d.qpos).all(): m.dof_armature[:]=arm0;return None
        Q[f+1]=d.qpos
    m.dof_armature[:]=arm0;m.body_gravcomp[:]=0
    Gs,P=M.G(Q);Gr,_=M.G(Qr);Ls,Lr=LOC(Gs),LOC(Gr)
    L=Ls@(tr(Lr)@L0)      # what the hinges do not hold of the clip stays as it was
    w=1-smooth5((np.arange(n)-(n-1)+end*FPS)/(end*FPS-2));w[0]=0;L=sl(L0,L,np.broadcast_to(w[:,None],(n,len(N))).copy())
    for i in FING+[I['WeaponSocket_L'],I['WeaponSocket_R']]: L[:,i]=L0[:,i]
    P=H[:,1]+(P-H[:,1])*w[:,None] if planta else H[:,1]
    return GLO(L),P
def ritmo(G,H,k):
    """the clip played k times faster, same ends"""
    n=len(G);m_=int(round((n-1)/k))+1;x=np.linspace(0,n-1,m_);i=np.clip(x.astype(int),0,n-2);u=(x-i);L=LOC(G);return GLO(sl(L[i],L[i+1],np.broadcast_to(u[:,None],(m_,len(N))).copy())),H[i]*(1-u[:,None,None])+H[i+1]*u[:,None,None]
def tn(f=1.,soft=1.):
    """strength f; soft<1: takes longer to tense"""
    return dict(tr=[(0,1.8*f*soft),(.09,2.4*f*soft),(.22,4.8*f)],ne=[(0,.5*f*soft),(.12,.9*f*soft),(.3,2.2*f)],ar=[(0,.55*f),(.25,1.4*f)],el=[(0,.5*f),(.25,1.3*f)],mu=[(0,.5),(.3,1.)],ca=3.*f,ro=3.5*f,to=3.*f)
if __name__=='__main__':
    import mu_viz
    sk=mu_viz.Skin(MUN);rows=[]
    T=[('Idle',(0,55,0)),('Hit_Front__B',(0,45,0)),('Hit_Left',(-45,0,0)),('Hit_Back',(0,-50,0))]
    for nm,J in T:
        G,H=pre('Idle') if 'Idle' in nm else pre(nm)
        if 'Idle' in nm: G,H=G[:120],H[:120]
        for f in(.6,1.2):
            r=golpe(G,H,dict(tono=tn(f),imp=[(0,20,'UpperChest',J),(0,15,'Head',np.array(J)*.05)],planta='Idle' in nm));g,p=r;h=FK(g,p,p*0);an=np.degrees(Ro.from_matrix(tr(G[:,I['UpperChest']])@g[:,I['UpperChest']]).magnitude());print(nm,f,an.max().round(1),an.argmax())
            for v in ('s' if nm!='Hit_Left' else 'f'): rows.append((f'{nm}{f}',sk,g,h,list(range(0,len(g),6)),v))
    mu_viz.strip(f'/tmp/gp_{MUN}.jpg',rows,sz=(95,125),zc=.82,scale=1.5)
