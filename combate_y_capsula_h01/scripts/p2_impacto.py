"""<Clip>_Impact: the same clip up to the contact frame; there the fist / foot / knee meets a soft body: it stops in 3-4 cm, the shoulder and the trunk go on a little, a short rebound, and back to the exact guard.
p2_impacto.py clip...      output P2/cmp/<clip>_Impact.npz"""
import sys;sys.path.insert(0,'/home/claude/scripts')
from p2_build import *
PEN=dict(puño=.034,pie=.045,rodilla=.03);REB=dict(puño=.05,pie=.06,rodilla=.03)
KNEE=dict(Kick_Round=45.)          # a round kick folds sideways, not down
turnr=lambda G,b,R_:turn(G,b,R_)
def fr3(a,nrm): a=unit(a);z=unit(nrm-(nrm*a).sum(-1,keepdims=True)*a);return np.stack([a,np.cross(z,a),z],-1)
def ik2(G,H,names,tgt):
    """two-bone limb to tgt (end joint), exact: keeps its bending plane; with the target already reached nothing changes. turns everything below each bone"""
    u,l,e=(I[k] for k in names);hp,kn,en=H[:,u],H[:,l],H[:,e];a=np.linalg.norm(kn-hp,axis=1);b=np.linalg.norm(en-kn,axis=1);D0=en-hp;D=tgt-hp;L=np.minimum(np.linalg.norm(D,axis=1),(a+b)*.99995);d0,d=unit(D0),unit(D)
    m0=kn-hp;m0=m0-(m0*d0).sum(1)[:,None]*d0;m=np.einsum('nij,nj->ni',arc(d0,d),unit(m0));ca=np.clip((a*a+L*L-b*b)/(2*a*L),-1,1);kn1=hp+a[:,None]*(ca[:,None]*d+np.sqrt(1-ca**2)[:,None]*m);en1=hp+d*L[:,None];n0=np.cross(d0,unit(m0));n1=np.cross(d,m)
    R1=fr3(kn1-hp,n1)@tr(fr3(kn-hp,n0));R2=fr3(en1-kn1,n1)@tr(fr3(en-kn,n0));G=G.copy()
    low=set(SUB[names[1]]);
    for i in SUB[names[0]]: G[:,i]=(R2 if i in low else R1)@G[:,i]
    return G
def make(nm):
    z=np.load(OUT+nm+'.npz');G0=z['G'].astype(float);H0=z['H'].astype(float);root=H0[:,0].copy();G0[:,0]=RR[0];hits=json.loads(str(z['hits']));n=len(G0);f=np.arange(n);G=G0.copy();P=H0[:,1].copy();chain=len(hits)>1
    for k,(s,part,c) in enumerate(hits):
        nx=hits[k+1][2]-14 if k+1<len(hits) else n-10;F=full[s];last=k==len(hits)-1;free=nx-c
        # ---- the body: brakes after the contact, then catches up with the clip
        if free>34: m=min(nx,c+64);x=np.r_[f[:c+1],PchipInterpolator([c,c+2,c+10,c+26,m,m+1],[c,c+1.8]+[c+q for q in dict(puño=(6.,18),pie=(9.5,33),rodilla=(5,24))[part]]+[m,m+1])(f[c+1:m+1]),f[m+1:]]
        else: x=f.astype(float)
        Gb=sample(G,x);Pb=sample(P,x);p_=hp_(FK(G,P,root),s,part);clear=lambda q:(lambda k:int(k[0]) if len(k) else 99)(np.where(((q-q[c])@unit(p_[c]-p_[c-1]))[c+6:nx]<-.02)[0])+6;far=clear(p_);lost=free>34 and part=='puño' and far>28
        if lost: y=np.minimum(f,c+2+np.maximum(f-c-2,0)*.45);y=np.where(f<=c,f,c+(y-c)*.9);Gb=sample(G,y);w=smoothw(f,c+5,min(n-9,c+52));Ge=np.broadcast_to(G0[-1],Gb.shape).copy();Gb=GLO(sl(LOC(Gb),LOC(Ge),w[:,None]));      # the blow is stopped: the trunk does not follow it round, it goes back the way it came
        t=f-c;kick=part!='puño';am=1. if free>34 else .55
        bump=lambda a,p,e:np.where(t>0,np.where(t<p,smooth5(t/p),1-smooth5((t-p)/(e-p))),0.)*a*am
        sg=1 if s=='L' else -1
        yw=bump(-sg*2.6,4,16)+bump(sg*3.6,12,min(34,free-2)) if not kick else 0*t        # the shoulder goes on, then the blow comes back up the arm
        for b,w in(('Chest',.5),('UpperChest',.5)): Gb=turn(Gb,b,Rz(np.radians(yw*w)))
        lean=bump(-1.6,4,14)+bump(2.8 if not kick else 4.5,11,min(36,free-2))
        for b,w in(('Spine',.4),('Chest',.3),('UpperChest',.3)): Gb=turn(Gb,b,eu('x',lean*w))
        nod=bump(-4.5,6,16)+bump(2.5,15,min(34,free-2));Gb=turn(Gb,'Neck',eu('x',nod*.5-lean*.5));Gb=turn(Gb,'Head',eu('x',nod*.5-lean*.3))
        dr=(lambda H:(lambda v:unit(v*[1,1,0]))(hp_(H,s,part)[c]-hp_(H,s,part)[c-2]))(H0) if part!='rodilla' else np.array([0,-1.,0])
        Pb=Pb+np.outer((bump(.008,4,14)-bump(.014,12,min(38,free-2)) if not kick else -bump(.045 if nm in KNEE else .022,7 if nm in KNEE else 12,min(38,free-2))),dr)
        # ---- feet stay where the clip has them
        H1=FK(Gb,Pb,root)
        for q,Fq in full.items():
            if part!='puño' and q==s: continue
            ft=I[Fq+'Foot'];g=sample(G[:,[ft,I[Fq+'Toes']]],x);px=sample(FK(G,P,root)[:,ft],x)
            Gb=ik2(Gb,H1,(Fq+'UpperLeg',Fq+'LowerLeg',Fq+'Foot'),px);Gb[:,[ft,I[Fq+'Toes']]]=g
        H1=FK(Gb,Pb,root)
        # ---- the limb: stops inside the soft body, comes back 3-5 cm, and meets the recovery of the clip
        Hc=FK(G,P,root);pc=hp_(Hc,s,part);v=(pc[c]-pc[c-1]);sp=np.linalg.norm(v);d=v/sp;tau=max(PEN[part]*np.e/sp,1.);pen=sp*np.maximum(t,0)*np.exp(-np.maximum(t,0)/tau);reb=REB[part]*smooth5((t-2.2*tau)/8)*am;t0=c+(lambda k:int(k[0]) if len(k) else 30)(np.where(((hp_(H1,s,part)-pc[c])@d)[c+6:nx]<-.02)[0])+6;w0_=max(c+(7 if free>34 else 5),min(t0-5,nx-16));w_end=min(max(c+27,w0_+18),nx) if free>34 else nx+6;w=smoothw(f,w0_,w_end)*(t>0);print('   vuelve con la toma desde',w0_,w_end,'guardia directa' if lost else '')
        if part=='rodilla':
            th=I[F+'UpperLeg'];a_=np.cross(H1[:,I[F+'LowerLeg']]-H1[:,th],np.broadcast_to(np.array([0,0,1.]),(n,3)));R_=eqrot(unit(a_),-np.radians(bump(7,10,34)));
            for i in SUB[F+'UpperLeg']: Gb[:,i]=R_@Gb[:,i]
        else:
            if lost:
                LL=LOC(Gb);ar=[I[F+'Shoulder']]+[i for i in SUB[F+'UpperArm']];Le=LOC(G0[-1:])[0];LL[:,ar]=sl(np.broadcast_to(LL[c,ar],LL[:,ar].shape).copy(),np.broadcast_to(Le[ar],LL[:,ar].shape).copy(),smoothw(f,c+5,min(c+38,n-8))[:,None]);LL=np.where((t>0)[:,None,None,None],LL,LOC(Gb));Gb=GLO(LL);H1=FK(Gb,Pb,root);w=smoothw(f,c+5,c+20)*(t>0)
            tr_=.5 if kick else 1.6;tip=hp_(H1,s,part);tp=pc[c]+np.outer(pen-reb,d);tp=np.where(t[:,None]>0,tp,tip);off=(tp-tip)*(1-w)[:,None];e=I[F+('Hand' if part=='puño' else 'Foot')];hg=Gb[:,SUB[F+('Hand' if part=='puño' else 'Foot')]].copy()
            # the hand / foot keeps the direction it landed with
            j=SUB[F+('Hand' if part=='puño' else 'Foot')];Rk=Gb[:,e];Rt=sample(G[:,e],np.clip(c+tr_*(1-np.exp(-np.maximum(t,0)/tr_)),0,n-1));wr=(1-w)*(t>0);Rn=sl(Rk,Rt,wr);dR=Rn@tr(Rk);arm=tip-H1[:,e];tg=H1[:,e]+off+arm-np.einsum('nij,nj->ni',dR,arm);tg=np.where(t[:,None]>0,tg,H1[:,e])
            Gb=ik2(Gb,H1,(F+('UpperArm' if part=='puño' else 'UpperLeg'),F+('LowerArm' if part=='puño' else 'LowerLeg'),F+('Hand' if part=='puño' else 'Foot')),tg);Gb[:,j]=dR[:,None]@hg
            if nm in KNEE: hg=Gb[:,j].copy();HH=FK(Gb,Pb,root);ax=unit(HH[:,e]-HH[:,I[F+'UpperLeg']]);Gb=turnr(Gb,F+'UpperLeg',eqrot(ax,np.radians(bump(KNEE[nm],5,26))));Gb[:,j]=hg
        Gb[:c+1]=G[:c+1];Pb[:c+1]=P[:c+1]
        u=smoothw(f,c+6,nx+8) if not last else 0*f;u=np.where(f<=c,0,u);LA,LB=LOC(Gb),LOC(G);G=GLO(sl(LA,LB,u[:,None])) if not last else Gb;P=Pb*(1-u)[:,None]+P*u[:,None]
    fg=np.stack([tr(G[:,par[i]])@G[:,i] if par[i]>=0 else G[:,i] for i in range(len(N))],1);G=helpersf(G,fg);G[-1]=G0[-1];P[-1]=H0[-1,1]
    H=FK(G,P,root);c0=hits[0][2]
    G2,_=PC.unclip(G.copy(),H,rounds=4,lock=1,verb=False);w=smoothw(f,c0,c0+6)[:,None];G=GLO(sl(LOC(G),LOC(G2),w));G[:c0+1]=G0[:c0+1];G=helpersf(G,fg);G[:c0+1]=G0[:c0+1];G[-1]=G0[-1]
    H=save(OUT+nm+'_Impact.npz',G,P,root,hits=str(z['hits']),ext=str(z['ext']))
    for s,part,c in hits:
        p=hp_(H,s,part);v=np.linalg.norm(np.diff(p,axis=0),axis=1)*120;d=unit(p[c]-p[c-1]);q=(p[c:c+40]-p[c])@d;print(f'  impacto {nm} {part} {s} cuadro {c}: llega a {v[c-1]:.1f} m/s, entra {q.max()*100:.1f} cm en {q.argmax()} cuadros, rebota {(q.max()-q[:20][q[:20].argmin()])*100:.1f} cm, v a +4: {v[c+3]:.1f}')
def hp_(H,s,part):
    F=full[s];return (H[:,I[F+'IndexProximal']]+H[:,I[F+'MiddleProximal']])/2 if part=='puño' else H[:,I[F+'LowerLeg']] if part=='rodilla' else H[:,I[F+'Toes']]
if __name__=='__main__':
    for k in sys.argv[1:]: make(k)
