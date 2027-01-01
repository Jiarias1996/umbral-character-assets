"""Walk_Back_Start / Walk_Back_Stop, from the same take as the loop (CMU 113_01: she stands, walks backwards, stands). The loop is frames 289 to 623 of
that take, so the whole take (bss) and the loop (bw) run side by side with no time change. A planted foot is a rigid shift of the captured one;
the shift only changes while the foot is in the air, so that the first stance and the last one are the ones of Idle.    bk_compose.py outdir"""
import sys;from compose import *
B='/home/claude/work/BK/';S=Clip(B+'bss.npz');W=Clip(B+'bw.npz');Id=Clip(W_+'cmp/Idle.npz');OFF=289-6;S0=int(__import__('os').environ.get('S0','25'));END=int(__import__('os').environ.get('END','790'))
FT={s:I[F+'Foot'] for s,F in full.items()};TO={s:I[F+'Toes'] for s,F in full.items()};BO={s:RR[FT[s]].T@(RH[TO[s]]-RH[FT[s]]) for s in full}
ss=lambda x,a,b:smoothstep((np.asarray(x,float)-a)/(b-a))
def ball(c,s): return c[s]+np.einsum('nij,j->ni',c['G'][:,FT[s]],BO[s])
def yw(R,s): f=np.einsum('nij,kj,k->ni',R,RR[FT[s]],np.array([0,-1.,0]));return np.degrees(np.arctan2(f[:,0],-f[:,1]))
def shift(c,s,piv,dyaw,d,k):
    """rigid move of a foot: turn dyaw about the vertical through piv, then d; k = how much of it, per frame"""
    Q=Ro.from_euler('z',(dyaw*k)[:,None],degrees=True).as_matrix();G={i:Q@c['G'][:,i] for i in LEGS[s]};p=np.einsum('nij,nj->ni',Q,c[s]-piv)+piv+d*k[:,None];return G,p
def crossf(A,B_,w): return {i:slerp(A[0][i],B_[0][i],w) for i in A[0]},A[1]*(1-w)[:,None]+B_[1]*w[:,None]
def rootpath(P,r0,r1,v0,v1,o0,o1):
    n=len(P);t=np.arange(n)/(n-1);R=np.zeros((n,3));e=60
    for j in(0,1):
        y=P[:,j]-(o0[j]*(1-t)+o1[j]*t);x=np.r_[y[0]+v0[j]*np.arange(-e,0)/120,y,y[-1]+v1[j]*np.arange(1,e+1)/120];g=gf(x,.16*120)[e:-e];R[:,j]=g+(r0[j]-g[0])*(1-smoothstep(t*3))+(r1[j]-g[-1])*smoothstep((t-2/3)*3)
    return R
def idle(k): return Id.at(np.mod(np.asarray(k,float),Id.L))
def raw(c,s): return {i:c['G'][:,i] for i in LEGS[s]},c[s]
def final(nm,G,P,ft,r1,v0,v1,o0,o1,**k):
    A={}
    for s in full:
        for i,g in ft[s][0].items(): G[:,i]=g
        A[s]=ft[s][1]
    G,H,ov=solve(G,P,A);save(nm,G,H,rootpath(P,np.zeros(2),r1,v0,v1,o0,o1),None,**k);print('  alcance',round(ov,4),'fin del recorrido',np.round(r1,3));return H
add=lambda c,C:{q:(v if q=='G' else v+C) for q,v in c.items()}
if __name__=='__main__':
    vW=W.TV[:2]/W.L*120
    # ---- start
    t=np.arange(S0,OFF+1);n=len(t);a=S.at(t.astype(float));i0=idle(np.arange(n));b=W.at((t-OFF).astype(float));j=lambda f:int(f-S0)
    c1=(ball(i0,'L')[0]-ball(a,'L')[j(60)])*[1,1,0];a=add(a,c1);m=j(215);C=(a['P'][m]-b['P'][m])*[1,1,0];b=add(b,C);w=ss(t,150,OFF);ft={}
    for s,f0,(u,v),(u2,v2) in(('L',60,(150,203),None or (150,203)),('R',30,(76,119),(238,OFF))):
        p0=ball(a,s)[j(f0)];dy=float(yw(i0['G'][:1,FT[s]],s)[0]-yw(a['G'][j(f0):j(f0)+1,FT[s]],s)[0]);d=(ball(i0,s)[0]-p0)*[1,1,0];print(s,'quieto contra captura: giro',round(dy,1),'mm',(d*1000).round());q=shift(a,s,p0,dy,d,1-ss(t,u,v));q=crossf(raw(i0,s),q,ss(t,S0,S0+20));ft[s]=crossf(q,raw(b,s),ss(t,u2,v2))
    wi=ss(t,S0,S0+50);G=slerp(slerp(i0['G'],a['G'],wi[:,None]),b['G'],w[:,None]);P=(i0['P']*(1-wi)[:,None]+a['P']*wi[:,None])*(1-w)[:,None]+b['P']*w[:,None];final('Walk_Back_Start',G,P,ft,C[:2],(0,0),vW,i0['P'][0,:2],b['P'][-1,:2]-C[:2],X=t)
    # ---- stop
    E0=OFF+W.L;t=np.arange(E0,END+1);n=len(t);j=lambda f:int(f-E0);a=S.at(t.astype(float));b=W.at((t-E0).astype(float));m=j(660);c1=((ball(b,'R')-ball(a,'R'))[m])*[1,1,0];a=add(a,c1);i1=idle(np.arange(n)-(n-1));C=(ball(b,'R')[m]-ball(i1,'R')[-1])*[1,1,0];i1=add(i1,C);ft={}
    for s in'RL':
        f1=680 if s=='R' else 640;p1=ball(b,s)[j(f1 if s=='R' else 625)];dy=float(yw(b['G'][j(625 if s=='L' else f1):][:1,FT[s]],s)[0]-yw(a['G'][j(625 if s=='L' else f1):][:1,FT[s]],s)[0]);d=(p1-ball(a,s)[j(f1 if s=='R' else 625)])*[1,1,0]
        q=shift(a,s,p1-d,dy,d,np.ones(n));q=crossf(raw(b,s),q,ss(t,E0,E0+(30 if s=='R' else 20)));e=(ball(i1,s)[-1]-(ball(a,s)[j(760)]+d))*[1,1,0];print(s,'dif con la captura mm',(d*1000).round(),'giro',round(dy,1),'| hasta el quieto mm',(e*1000).round(),'giro',round(float(yw(i1['G'][-1:,FT[s]],s)[0]-yw(q[0][FT[s]][j(760):j(760)+1],s)[0]),1));dq=float(yw(i1['G'][-1:,FT[s]],s)[0]-yw(q[0][FT[s]][j(760):j(760)+1],s)[0])
        if s=='R':   # as the heel comes down the foot turns on its ball to the open stance of Idle
            c={'G':a['G'].copy(),s:q[1]}
            for i,g in q[0].items(): c['G'][:,i]=g
            q=shift(c,s,ball(c,s)[j(690)],dq,e,ss(t,624,674))
        ft[s]=crossf(q,raw(i1,s),ss(t,700,760) if s=='R' else ss(t,656,692))
        if s=='L': z=ss(t,672,708);zq=q[1][:,2]*(1-z)+i1[s][:,2]*z;ft[s][1][:,2]=np.maximum(ft[s][1][:,2],zq)+.008*np.sin(np.pi*np.clip((t-664)/42.,0,1))**2   # the last step is low: keep the sole clear until it arrives
    w=ss(t,E0,E0+60);wi=ss(t,END-95,END-4);G=slerp(slerp(b['G'],a['G'],w[:,None]),i1['G'],wi[:,None]);P=(b['P']*(1-w)[:,None]+a['P']*w[:,None])*(1-wi)[:,None]+i1['P']*wi[:,None];final('Walk_Back_Stop',G,P,ft,C[:2],vW,(0,0),b['P'][0,:2],i1['P'][-1,:2]-C[:2],X=t)
