"""armed clips of humano 01 on another human. Body as in h_rt.py; then the weapon is placed for this body (pistol: in front of his own eye; shotgun: stock on his own shoulder,
barrel clear of his own belly) and both hands go to it. Also frame by frame, so joins stay exact.     h_arm.py NN [regex]"""
import sys,os,re,glob;sys.path.insert(0,'/home/claude/scripts')
from h_rt import *
EYE0=np.array([0.,-.0473,1.5885])   # between the eyes of humano 01, rest pose
def eye(T,n): d=np.load(f'{HW}{n}/ex/build.npz');return (d['eyeL']+d['eyeR'])/2000.
def knuck(B,k): return B.RH[B.I[FULL[k]+'MiddleProximal']]-B.RH[B.I[FULL[k]+'Hand']]
def pt(B,G,H,b,p): i=B.I[b];return H[:,i]+mc(G[:,i]@B.RR[i].T,p-B.RH[i])
GUNP={'P':np.array([[0,.02,.05],[0,.10,.05],[0,.15,.05]]),'S':np.array([[0,-.34,0],[0,-.18,.01],[0,0,.03],[0,.16,.05],[0,.30,.04],[0,.46,.05],[0,.62,.05]])}
def arm_to(S,T,Gs,Hs,G,H,k,Wt,Hf,w,Du,sm,opn=True):
    """two bones of one arm to the wrist target Wt with hand rotation Hf, weight w against the arm already there"""
    F=FULL[k];I,J=S.I,T.I;n=len(G);iA,iE,iW=(I[F+x] for x in('UpperArm','LowerArm','Hand'));A0=H[:,J[F+'UpperArm']];W0=H[:,J[F+'Hand']];H0=G[:,J[F+'Hand']];w_=w[:,None];Wt=W0*(1-w_)+Wt*w_;Hd=slerp(H0,Hf,w);a,b=T.UA[k],T.FA[k]
    dv=Wt-A0;Dd=np.linalg.norm(dv,axis=1);L=(a+b);D2=L*.9975-.006*np.logaddexp(0,(L*.9975-Dd)/.006);D2=np.maximum(D2,abs(a-b)+.03);e=unit(dv);xx=(a*a-b*b+D2*D2)/(2*D2);hh=np.sqrt(np.maximum(a*a-xx*xx,0))
    hs=slerp(G[:,J[F+'UpperArm']],Gs[:,iA],w)[:,:,0];pl=np.cross(Hs[:,iE]-Hs[:,iA],Hs[:,iW]-Hs[:,iE]);m_=np.linalg.norm(pl,axis=1)>.02;sgn=float(np.sign(np.median((pl*Gs[:,iA,:,0]).sum(1)[m_]))) if m_.any() else 1.
    pv=Hs[:,iE]-Hs[:,iA];es=unit(Hs[:,iW]-Hs[:,iA]);po=np.cross(e,hs*sgn);po=unit(po-(po*e).sum(1,keepdims=True)*e);out=Du[:,:,0]*SG[k];oo=out-(out*e).sum(1,keepdims=True)*e;oo=oo/np.maximum(np.linalg.norm(oo,axis=1,keepdims=True),.25);co_=(po*oo).sum(1);tg=oo-co_[:,None]*po;dl=np.degrees(np.arctan2(np.linalg.norm(tg,axis=1),co_));tg=tg/np.maximum(np.linalg.norm(tg,axis=1,keepdims=True),.25)
    def elb(x): x_=np.radians(dl*np.tanh(np.reshape(x,-1)*np.ones(n)/np.maximum(dl,8.)));return A0+e*xx[:,None]+unit(po*np.cos(x_)[:,None]+tg*np.sin(x_)[:,None])*hh[:,None]
    We=A0+e*D2[:,None];E1=elb(np.zeros(n))
    if opn:
        def gp(B,GG,HH,A,E,W): p=np.stack([A*.3+E*.7,E,E*.65+W*.35,E*.33+W*.67],1);r=np.array([B.rad[k][z] for z in('ua','el','f1','f2')]);return softmin(np.minimum(B.gaptrunk(B.totrunk(GG,HH,p))[0],B.gapthigh(GG,HH,p))-r,.006)
        gs=gp(S,Gs,Hs,Hs[:,iA],Hs[:,iE],Hs[:,iW]);XE=np.array([0,8,16,26,38,52.]);gg=np.maximum.accumulate(np.stack([gp(T,G,H,A0,elb(x),We) for x in XE],1)+np.linspace(0,1e-5,6),axis=1);E1=elb(sm.v(cross(gg,XE,np.minimum(gs,.04))*w))
    X=np.cross(E1-A0,We-E1);nn=np.linalg.norm(X,axis=1);wq=ss((np.degrees(np.arcsin(np.clip(nn/(a*b),0,1)))-4)/10)[:,None];X=unit(unit(X)*sgn*wq+hs*(1-wq))
    def fr(y): y=unit(y);x_=unit(X-(X*y).sum(1,keepdims=True)*y);return np.stack([x_,y,np.cross(x_,y)],-1)
    G[:,J[F+'UpperArm']]=fr(E1-A0);G[:,J[F+'LowerArm']]=fr(We-E1);G[:,J[F+'Hand']]=Hd;return float((Dd/L).max())
def armed(d,T,st,name,eyeT):
    # raising starts as his low guard and ends as his aim: each has its own share of the character, blended along the clip
    if name.endswith(('_Raise','_Lower')):
        w=name.split('_')[0];a,b=(armed_(d,T,st,w+x,eyeT) for x in('_Low_Idle','_Aim_Idle'));n=len(a[0]);t=ss(np.arange(n)/(n-1));t=t if name.endswith('Raise') else 1-t;G=a[0].copy()
        for i in range(G.shape[1]): G[:,i]=slerp(a[0][:,i],b[0][:,i],t)
        H=T.fk(G,a[1][:,0]*(1-t)[:,None]+b[1][:,0]*t[:,None],a[1][:,T.I['Hips']]*(1-t)[:,None]+b[1][:,T.I['Hips']]*t[:,None]);return G,H,a[2]
    return armed_(d,T,st,name,eyeT)
def armed_(d,T,st,name,eyeT):
    S=calib();I,J=S.I,T.I;Gs=np.asarray(d['G'],float);Hs=np.asarray(d['H'],float);pis=name.startswith('Pistol');st=dict(st);q=.35 if 'Aim' in name else .6
    for k in('lean','neck','head','sh_fw','sh_up','pelvis'): st[k]=st.get(k,0)*q
    if not(pis and 'Low' in name):
        for k in('swing','tho_yaw','tho_roll','head_yaw'): st[k]=1+(st.get(k,1)-1)*.4
        st['elbow']=st['abd']=0
    if 'Aim' in name or name.split('_')[1] in('Raise','Lower'): st['tho_yaw']=1;st['head_yaw']=1;st['tho_roll']=1
    sm=Smooth(Gs,d.get('keys',()));G,H,info=retarget(d,T,st,sm=sm);root=H[:,0].copy();hips=H[:,J['Hips']].copy();n=len(G);Du=G[:,J['UpperChest']]@T.RR[J['UpperChest']].T;Dus=Gs[:,I['UpperChest']]@S.RR[I['UpperChest']].T
    R=Gs[:,I['WeaponSocket_R']];p=Hs[:,I['WeaponSocket_R']];k_=1.
    Ms=(Hs[:,I['LeftUpperArm']]+Hs[:,I['RightUpperArm']])/2;Mt=(H[:,J['LeftUpperArm']]+H[:,J['RightUpperArm']])/2;Es,Et=pt(S,Gs,Hs,'Head',EYE0),pt(T,G,H,'Head',eyeT)
    zr=mv(tr(Dus),p-Ms);KL=pt(S,Gs,Hs,'LeftHand',S.RH[I['LeftMiddleProximal']]);b_=mv(tr(R),KL-p);dl=np.linalg.norm(b_-np.array([0,.02 if pis else .24,.0]),axis=1)
    if pis:
        w1=ss((zr[:,2]+.36)/.26)*ss((-zr[:,1]-.12)/.16);rf=(T.arm/S.arm);pe=Et+(p-Es)*np.array([1,1,1.]);fw=R[:,:,1];pe=pe+fw*((rf-1)*.5)[None] if False else pe+fw*(rf-1)*.5;w2=np.clip(sm.v(ss((.30-dl)/.14)),0,1);w1=np.clip(sm.v(np.maximum(w1,w2)),0,1)
        we=ss((zr[:,2]+.17)/.24)[:,None];ps=Mt+mv(Du,zr*np.array([1,rf,1.]));pg=ps*(1-we)+pe*we   # up: in front of his own eye; down: where she held it against her chest
    else:
        w1=np.ones(n);lop=np.array([0,-.33,0.]);bs=p+mc(R,lop);l=S.totrunk(Gs,Hs,bs[:,None]);g,tt,zz=S.gaptrunk(l);zsh=(S.RH[I['RightUpperArm']][2],T.RH[J['RightUpperArm']][2]);zt=zz+(zsh[1]-zsh[0]);y0s=l[...,1];xs=l[...,0];xr=T.RH[J['RightUpperArm']][0]/S.RH[I['RightUpperArm']][0]
        # stock: same place against the shoulder; its depth follows the chest of this body at that spot
        def front(B,x,z): # y of the chest in front of (x,z), searched on the radius field
            yy=np.linspace(-.34,.0,35);o=np.stack([B.gaptrunk(np.stack([x,np.full_like(x,y),z],-1))[0][:,0] for y in yy],1);return np.interp(cross(np.maximum.accumulate(-o+np.linspace(0,1e-5,35),axis=1),np.arange(35.),np.full(len(o),-.035)),np.arange(35),yy)[:,None]
        xt=xs*(1+(xr-1)*.8);d_=y0s-front(S,xs,np.clip(zz,1.0,1.36));yt=front(T,xt,np.clip(zt,1.0,1.36))+d_;lt=np.stack([xt,yt,zt],-1);bt=T.fromtrunk(G,H,lt)[:,0];pg=bt-mc(R,lop);w2=np.clip(sm.v(ss((.36-dl)/.20)),0,1)
    # barrel and receiver keep off the body
    gp=GUNP['P' if pis else 'S'];gp=gp[2:] if not pis else gp
    def gg(B,GG,HH,P_): q=P_[:,None]+np.einsum('nab,vb->nva',R,gp);return softmin(np.minimum(B.gaptrunk(B.totrunk(GG,HH,q))[0],B.gapthigh(GG,HH,q))-.028,.005)
    ms=gg(S,Gs,Hs,p);fo=unit(-Du[:,:,1]*[1,1,0]);XS=np.array([0,.02,.04,.07,.10,.14]);M=np.maximum.accumulate(np.stack([gg(T,G,H,pg+fo*x) for x in XS],1)+np.linspace(0,1e-5,6),axis=1);x=sm.v(cross(M,XS,np.minimum(ms,.03)));pg=pg+fo*(x*w1)[:,None]
    o_=p-Ms+Mt;pg=o_+mv(Du,sm.v(mv(tr(Du),pg-o_)))   # measured from the shoulders: the path is not the same length
    # both arms must reach: bring the weapon back along the barrel, or the stock along the chest
    SO=lambda B,kk:(B.RR[B.I['WeaponSocket_'+kk]].T@B.RR[B.I[FULL[kk]+'Hand']],B.RR[B.I['WeaponSocket_'+kk]].T@(B.RH[B.I[FULL[kk]+'Hand']]-B.RH[B.I['WeaponSocket_'+kk]]))
    AR,bR=SO(T,'R');HR=R@AR;AL=tr(R)@Gs[:,I['LeftHand']]@S.RR[I['LeftHand']].T@T.RR[J['LeftHand']];HL=R@AL;kL=mc(HL@T.RR[J['LeftHand']].T,knuck(T,'L'));thk=(T.rad['L']['kn']-S.rad['L']['kn'])
    for it in range(3):
        WR=pg+mc(R,bR);WL=pg+mv(R,b_)-kL;nr=np.linalg.norm(WR-H[:,J['RightUpperArm']],axis=1)-.985*(T.UA['R']+T.FA['R']);nl=(np.linalg.norm(WL-H[:,J['LeftUpperArm']],axis=1)-.985*(T.UA['L']+T.FA['L']));nl=np.where(w2>.01,nl,-1);ned=.004*(np.logaddexp(0,nr/.004)+w2*np.logaddexp(0,nl/.004));
        if pis: pg=pg-R[:,:,1]*(ned*w1)[:,None]
        else: pg=pg-R[:,:,1]*(ned*.0)[:,None]
    # a far hand first brings its shoulder forward
    for kk,W_,w in(('R',WR,w1),('L',WL,w2)):
        F=FULL[kk];A=H[:,J[F+'UpperArm']];sh=H[:,J[F+'Shoulder']];D=W_-A;L=np.linalg.norm(D,axis=1);need=np.clip(.004*np.logaddexp(0,(L-.975*(T.UA[kk]+T.FA[kk]))/.004),0,.07)*w;v=A-sh;u_=v+unit(D)*need[:,None];ax_=np.cross(v,u_);an=np.degrees(np.arctan2(np.linalg.norm(ax_,axis=1),(v*u_).sum(1)));G[:,J[F+'Shoulder']]=rv(unit(ax_+1e-9)*an[:,None])@G[:,J[F+'Shoulder']]
    H=T.fk(G,root,hips)
    if not pis:   # cheek on the stock: the eye goes where hers was over the sight line
        aim=ss((R[:,:,1]*unit(Gs[:,I['Head']]@S.RR[I['Head']].T@np.array([0,-1.,0]))).sum(1)*2.5-1.2);df=(Es-p)-(Et-pg);df=df-(df*R[:,:,1]).sum(1,keepdims=True)*R[:,:,1];df=np.clip(df,-.09,.09)*aim[:,None];nk=H[:,J['Neck']];
        for it in range(3):
            Et=pt(T,G,T.fk(G,root,hips),'Head',eyeT);df=((Es-p)-(Et-pg));df=(df-(df*R[:,:,1]).sum(1,keepdims=True)*R[:,:,1])*aim[:,None];r_=Et-nk;ax_=np.cross(r_,df)/np.maximum((r_**2).sum(1,keepdims=True),1e-4);an=np.degrees(np.linalg.norm(ax_,axis=1));ax_=unit(ax_+1e-9)*np.minimum(an,8)[:,None];G[:,J['Neck']]=rv(ax_)@G[:,J['Neck']];G[:,J['Head']]=rv(ax_*.55)@G[:,J['Head']]
        for b in('Neck','Head'): G[:,J[b]]=sm.R(Gs[:,I[b]]@S.RR[I[b]].T@T.RR[J[b]],G[:,J[b]])
        H=T.fk(G,root,hips);Et=pt(T,G,H,'Head',eyeT)
    r1=arm_to(S,T,Gs,Hs,G,H,'R',WR,HR,w1,Du,sm);H=T.fk(G,root,hips)
    # the left hand goes to the weapon as it ended up in the right hand
    hr=G[:,J['RightHand']];Rw=hr@AR.T;pw=H[:,J['RightHand']]-mc(Rw,bR);WL=pw+mv(Rw,b_)-mc(Rw@AL@T.RR[J['LeftHand']].T,knuck(T,'L'));r2=arm_to(S,T,Gs,Hs,G,H,'L',WL,Rw@AL,w2,Du,sm);fingers(S,T,Gs,G);H=T.fk(G,root,hips)
    Es2=pt(T,G,H,'Head',eyeT);off=lambda E_,P_,R_:(mv(tr(R_),E_-P_))[:,[0,2]];info.update(al=(round(r1,3),round(r2,3)),w1=(round(float(w1.min()),2),round(float(w1.max()),2)),w2=(round(float(w2.min()),2),round(float(w2.max()),2)),saca=round(float(x.max()),3),ojo=np.round((off(Es2,pw,Rw)-off(Es,p,R))[n//2]*1000).tolist());return G,H,info
if __name__=='__main__':
    from h_tempo import KP,base as tbase
    import h_estilos;n=sys.argv[1];rx_=sys.argv[2] if len(sys.argv)>2 else '.';T=target(n);e=eye(T,n);print(n,'ojo',e);O=f'{HW}{n}/arm';os.makedirs(O,exist_ok=True);S=base()
    for f in sorted(glob.glob('/home/claude/work/N/arm/*.npz')):
        c=os.path.basename(f)[:-4]
        if not re.match(rx_,c): continue
        d=np.load(f);d={k:d[k] for k in d.files};d['keys']=KP.get(tbase(c),());st=h_estilos.E[n];G,H,i=armed(d,T,st,c,e);k_=st.get('stride',1.)*T.leg/S.leg;o={k:v for k,v in d.items() if k in('fps','yaw','turn')};TV=(np.array(d['TV'],float) if 'TV' in d else np.array([0,-float(d['travel']),0]))*k_;np.savez(f'{O}/{c}.npz',names=T.N,G=G.astype(np.float32),H=H,TV=TV,travel=-TV[1],**o)
        if rx_!='.' or i['al'][0]>1.02: print(c,{k:v for k,v in i.items() if k not in('abre','mano','alcance','piso')},flush=True)
