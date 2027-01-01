"""Exits at every step. The same captured takes that already leave the walk at frame 0 and the run at frame 0 are joined at each foot
strike of the loop; for the other foot the take is mirrored (the left turn that starts with the other foot is the captured right turn in a
mirror). Nothing is generated: trans.py / turns.py / turns180.py generalised by roles, F = foot that lands first after leaving the loop, O = the other.
  W_=/home/claude/work/P/ rs_fast.py outdir [names]"""
import sys;sys.path.insert(0,'/home/claude/scripts');import os;os.environ.setdefault('W_','/home/claude/work/P/')
import copy
from turns180 import *
M_=np.diag([-1.,1,1]);ALT={'L':'R','R':'L'}
def partner(n): return n.replace('Left','@').replace('Right','Left').replace('@','Right') if 'Left' in n or 'Right' in n else n[:-1]+ALT[n[-1]] if n[-2:] in('_L','_R') else n
PI=[I[partner(n)] for n in N];LEGB=[i for i,n in enumerate(N) if any(k in n for k in('Leg','Knee','Foot','Toes'))]
def mirG(G):
    o=np.empty_like(G)
    for i,j in enumerate(PI): o[:,j]=M_@G[:,i]@M_ if i in LEGB else M_@G[:,i]@M_@(M_@RR[i]@M_).T@RR[j]
    return o
def mir(c):
    """the same take in a mirror, on the same skeleton (the legs are solved again afterwards)"""
    m=copy.copy(c);m.G=mirG(c.G);m.H=np.empty_like(c.H)
    for i,j in enumerate(PI): m.H[:,j]=c.H[:,i]*[-1,1,1]
    m.P=c.P*[-1,1,1];m.A={ALT[s]:a*[-1,1,1] for s,a in c.A.items()};m.TV=c.TV*[-1,1,1];m.DR=M_@c.DR@M_;return m
# ---- steps of the loops: strikes and toe-offs, any number of cycles
class Steps:
    def __init__(s,L,ev): s.L=L;s.ev=sorted(ev);s.n=len(ev)
    def t(s,j): return s.ev[j%s.n][0]+s.L*(j//s.n)
    def off(s,j): return s.t(j)+s.ev[j%s.n][2]
    def foot(s,j): return s.ev[j%s.n][1]
WS=Steps(261,[(10,'R',72),(70,'L',79),(136,'R',77),(202,'L',78)]);RS=Steps(90,[(34,'R',31),(78,'L',32)])
EXW={'R1':0,'L1':1,'R2':2,'L2':3};WF=lambda j:WS.t(j)-10;EXR={'R1':0,'L1':1}   # run: leaves 12 frames after the previous strike
RF=lambda j:RS.t(j-1)+12
def rel(q,o):   # the clip's own origin = the loop's root at the exit frame
    return {k:(v-o if k!='G' else v) for k,v in q.items()}
def rt(C,f): return C.TV*f/C.L
OUT={}
def put(nm,G,H,R,h=None,**k):
    G,H=air(G,H)
    if h is None: save(nm,G,H,R,None,**k)
    else: save2(nm,G,H,R,h,**k)
def turn90(base,tag):
    j=EXW[tag];f0=WF(j);F=WS.foot(j);O=ALT[F];th=WT[base]['th'];other=base.replace('Left','@').replace('Right','Left').replace('@','Right')
    c=WT[base if F=='R' else other];B=Clip(W_+c['z']+'.npz');B=B if F=='R' else mir(B);F1,Oo,O1,Fo,F2,Oo2,O2=(c[k] for k in('R1','Lo','L1','Ro','R2','Lo2','L2'));S=[WS.t(j+i) for i in range(5)];of=[WS.off(j-1+i) for i in range(5)]
    s1=(S[1]-S[0])/(O1-F1);x0=F1-10/s1
    ya=tmap([(F1-60/s1,S[0]-60),(F1,S[0]),(O1,S[1]),(F2,S[2])]);yaf={F:tmap([(x0,f0),(F1,S[0]),(Fo,of[1]),(F2,S[2])]),O:tmap([(x0,f0),(Oo,of[0]-1),(O1,S[1])])}
    yc=tmap([(O1,S[1]),(F2,S[2]),(O2,S[3])],1.);ycf={O:tmap([(O1,S[1]),(Oo2,of[2]),(O2,S[3])],1.),F:tmap([(Fo,of[1]),(F2,S[2]),(O2,S[3])],1.)}
    a1=max(c['w1'][0],x0);w1=lambda x:S5(x,a1,c['w1'][1]);w2=lambda x:S5(x,*c['w2']);rate=lambda x:(1-w1(x))/dt(ya,x)+w1(x)*((1-w2(x))+w2(x)/dt(yc,x));off=lambda f,g,q:f(q)+(g(q)-f(q))*(1-S5(q,x0,x0+12));E_=f0+Wk.L
    X=march(x0,lambda x:float(yc(x))>=E_,rate);tc=yc(X);tc=tc-(tc[-1]-E_)*S5(np.arange(len(X)),len(X)-40,len(X)-1);e=S5(X,O2+1,O2+18);Xb=np.minimum(X,B.L//2-1)
    a=samp(Wk,ya(X),{s:off(yaf[s],ya,X) for s in full});b=samp(B,Xb,{s:Xb for s in full});cc=xf(samp(Wk,tc,{s:ycf[s](X)*(1-e)+tc*e for s in full}),th);p1,p2=w1(X),w2(X);p2[-1]=1
    CB,yab=vj2(a['P'],b['P'],p1);b=shift(b,CB);CC,yy=vj2(yab,cc['P'],p2);cc=shift(cc,CC);f1={O:S5(X,Oo+2,O1-4),F:S5(X,Fo+1,F2-26)};f2={F:S5(X,F2-44,F2-3),O:S5(X,Oo2+2,O2-3)}
    q=join(join(a,b,p1,f1),cc,p2,f2);q['P'][:,:2]=yy;r0=rt(Wk,f0);r1=(Rz(th)@rt(Wk,E_)+CC-r0)[:2];q=rel(q,r0);G,H,ov=solve(q['G'],q['P'],{s:q[s] for s in full});R,h=root2(q['P'],G,r1,th,vw,vw);put(f'{base}_{tag}',G,H,R,h,X=X,Yc=tc,wa=1-p1,wc=np.minimum(p2,np.min([f2[s] for s in full],0)));print('   alcance',round(ov,4))
def turn180(base,tag):
    j=EXW[tag];f0=WF(j);F=WS.foot(j);O=ALT[F];th=WU[base]['th'];other=base.replace('Left','@').replace('Right','Left').replace('@','Right')
    c=WU[base if F=='R' else other];B=Clip(W_+c['z']+'.npz');B=B if F=='R' else mir(B);F1,Oo,O1,Fo,F2,O2,Fo2,F3,Oo3,O3=(c[k] for k in('R1','Lo','L1','Ro','R2','L2','Ro2','R3','Lo3','L3'));S=[WS.t(j+i) for i in range(5)];of=[WS.off(j-1+i) for i in range(5)]
    s1=(S[1]-S[0])/(O1-F1);x0=F1-10/s1;E_=f0+Wk.L
    ya=tmap([(F1-60/s1,S[0]-60),(F1,S[0]),(O1,S[1]),(F2,S[2])]);yaf={F:tmap([(x0,f0),(F1,S[0]),(Fo,of[1]),(F2,S[2])]),O:tmap([(x0,f0),(Oo,of[0]-1),(O1,S[1])])}
    yc=tmap([(O2,S[1]),(F3,S[2]),(O3,S[3])],1.);ycf={O:tmap([(O2,S[1]),(Oo3,of[2]),(O3,S[3])],1.),F:tmap([(Fo2,of[1]),(F3,S[2]),(O3,S[3])],1.)}
    w1=lambda x:S5(x,x0,O1+2);w2=lambda x:S5(x,*c['w2']);rate=lambda x:(1-w1(x))/dt(ya,x)+w1(x)*((1-w2(x))+w2(x)/dt(yc,x));off=lambda f,g,q:f(q)+(g(q)-f(q))*(1-S5(q,x0,x0+12))
    X=march(x0,lambda x:float(yc(x))>=E_,rate);tc=yc(X);tc=tc-(tc[-1]-E_)*S5(np.arange(len(X)),len(X)-40,len(X)-1);e=S5(X,O3+1,O3+18);Xb=np.minimum(X,B.L//2-1);Xa=np.minimum(X,F2)
    a=samp(Wk,ya(Xa),{s:off(yaf[s],ya,Xa) for s in full});b=samp(B,Xb,{s:Xb for s in full});cc=xf(samp(Wk,tc,{s:ycf[s](X)*(1-e)+tc*e for s in full}),th);p1,p2=w1(X),w2(X);p2[-1]=1
    CB,yab=vj2(a['P'],b['P'],p1);b=shift(b,CB);CC,yy=vj2(yab,cc['P'],p2);cc=shift(cc,CC);f1={O:S5(X,Oo+2,O1-4),F:S5(X,Fo+1,F2-c['ho'][1])};f2={F:S5(X,Fo2+6,F3-3),O:S5(X,Oo3+2,O3-3)}
    for s,k0 in((O,Oo+2),(F,Fo+1)):
        i0=int(np.argmax(X>=k0));g=c['ho'][0]*(1-np.exp(-np.arange(len(X)-i0)/c['ho'][0]));dv=lambda x:(x[i0]-x[i0-1]);o=a[s][i0]-b[s][i0];v=dv(a[s])-dv(b[s]);a[s]=a[s].copy();a[s][i0:]=b[s][i0:]+o+g[:,None]*v
        for k in LEGS[s]:
            D=lambda i:a['G'][i,k]@b['G'][i,k].T;D0=D(i0);rv=Ro.from_matrix(D0@D(i0-1).T).as_rotvec();a['G'][i0:,k]=Ro.from_rotvec(rv*g[:,None]).as_matrix()@D0@b['G'][i0:,k]
    q=join(join(a,b,p1,f1),cc,p2,f2);q['P'][:,:2]=yy;wd=c.get('wide',0)
    if wd: i=int(np.argmax(X>=O1));o=unit((q[O][i]-q[F][i])*[1,1,0]);ax=Rz(heading(q['G'])[i])@np.array([1.,0,0]);q[O]=q[O]+(ax*np.sign(o@ax)*wd)*(f1[O]*(1-S5(X,F2+6,O2-5)))[:,None]
    r0=rt(Wk,f0);r1=(Rz(th)@rt(Wk,E_)+CC-r0)[:2];q=rel(q,r0);G,H,ov=solve(q['G'],q['P'],{s:q[s] for s in full});R,h=root2(q['P'],G,r1,th,vw,vw);put(f'{base}_{tag}',G,H,R,h,X=X,Yc=tc,wa=1-p1,wc=np.minimum(p2,np.min([f2[s] for s in full],0)));print('   alcance',round(ov,4))
def torun(tag):
    Z_,UA,UB,W2A,W2B,PUSH=.25,20,84,86,144,.14;cx=(Wk.P[:,0].mean()+Rn.P[:,0].mean())/2
    j=EXW[tag];f0=WF(j);F=WS.foot(j);O=ALT[F];U=Shear(W_+'j55.npz',20,170,cx);soften(U,.4,9,0,110);U.P[:,2]+=(lambda q:Z_*np.logaddexp(0,(.785-q)/.01)*.01)(gf(U.P[:,2],3));U=U if F=='R' else mir(U)
    if F=='L': U.P[:,0]+=2*cx;U.A={s:a+[2*cx,0,0] for s,a in U.A.items()}
    S=[WS.t(j+i) for i in range(4)];of=[WS.off(j-1+i) for i in range(4)];i=-1 if RS.foot(-1)==O else 0;D=[RS.t(i+k) for k in range(3)];do=[RS.off(i-1+k) for k in range(4)]   # run strikes: O, F, O
    x0=20.;ya=tmap([(-10,S[0]-45),(x0,f0),(32,S[0]),(71,S[1]),(106,S[2])]);yaf={F:tmap([(x0,f0),(32,S[0]),(69,of[1]),(106,S[2])]),O:tmap([(x0,f0),(35,of[0]),(71,S[1])])}
    yc=tmap([(71,D[0]),(106,D[1]),(143,D[2])],end_rate=1.);E_=D[2]+12.;ycf={F:tmap([(68,do[0]),(106,D[1]),(131,do[2]),(155,E_)],1.),O:tmap([(71,D[0]),(99,do[1]),(143,D[2])],1.)}
    w1=lambda x:S5(x,20,64);w2=lambda x:S5(x,W2A,W2B);rate=lambda x:(1-w1(x))/dt(ya,x)+w1(x)*((1-w2(x))+w2(x)/dt(yc,x));X=march(x0,lambda x:float(yc(x))>=E_,rate);X=X-(X[-1]-155.)*smoothstep((np.arange(len(X))-(len(X)-30))/29);off=lambda f,g,q:f(q)+(g(q)-f(q))*(1-S5(q,x0,x0+12))
    a=samp(Wk,ya(X),{s:off(yaf[s],ya,X) for s in full});b=samp(U,X,{s:X for s in full});tc=yc(X);tc[-1]=E_;e=S5(X,141,152);c=samp(Rn,tc,{s:ycf[s](X)*(1-e)+tc*e for s in full})
    p1,p2=w1(X),w2(X);p2[-1]=1;CB,yab=vjoin(a,b,p1,PUSH*S5(X,24,66));b=shift(b,CB);ab=dict(P=np.c_[a['P'][:,0]*0,yab,yab*0]);CC,yc_=vjoin(ab,c,p2);c=shift(c,CC);f1={O:S5(X,37,68),F:p1*0};f2={F:S5(X,70,104),O:S5(X,101,141)}
    q=join(join(a,b,p1,f1,S5(X,UA,UB)),c,p2,f2);q['P'][:,1]=yc_;r0=rt(Wk,f0);r1=rt(Rn,E_)+CC-r0;q=rel(q,r0);G,H,ov=solve(q['G'],q['P'],{s:q[s] for s in full});R=root(q['P'],q['P'][0,1],q['P'][-1,1],0,r1[1],-vw,vr,120);put('Walk_To_Run_'+tag,G,H,R,X=X,Yc=tc,wa=1-p1,wc=np.minimum(p2,np.min([f2[s] for s in full],0)));print('   alcance',round(ov,4),CB.round(3),CC.round(3))
def brake(tag):   # P = foot already on the floor at the exit, Q = the one that lands next
    j=EXR[tag];f0=RF(j);Q=RS.foot(j);P=ALT[Q];cx=(Wk.P[:,0].mean()+Rn.P[:,0].mean())/2;D_=Shear(W_+'j57.npz',5,200,cx)
    if Q=='L': D_=mir(D_);D_.P[:,0]+=2*cx;D_.A={s:a+[2*cx,0,0] for s,a in D_.A.items()}
    D=[RS.t(j-1+k) for k in range(3)];do=[RS.off(j-2+k) for k in range(4)]
    ya=tmap([(5,D[0]),(43,D[1]),(83,D[2])]);yaf={P:tmap([(5,D[0]),(33,do[1]),(83,D[2])]),Q:tmap([(-10,do[0]),(43,D[1]),(81,do[2])])};x0=float(np.interp(f0,ya(np.arange(5,60,.01)),np.arange(5,60,.01)))
    return f0,P,Q,D_,ya,yaf,x0,lambda f,g,q:f(q)+(g(q)-f(q))*(1-S5(q,x0,x0+12)),lambda x:S5(x,x0,66),lambda X:{Q:S5(X,x0+1,41),P:S5(X,36,80)}
def runwalk(tag):
    f0,P,Q,D_,ya,yaf,x0,off,w1,fAB=brake(tag);i=0 if Q=='R' else 1;S=[WS.t(i+k) for k in range(5)];of=[WS.off(i+k) for k in range(4)];E_=S[4]-10.
    yc=tmap([(43,S[0]),(83,S[1]),(138,S[2]),(181,S[3])],1.);ycf={P:tmap([(83,S[1]),(142,of[1]),(181,S[3])],1.),Q:tmap([(43,S[0]),(81,of[0]),(138,S[2]),(181,S[3])],1.)};w2=lambda x:S5(x,92,158);rate=lambda x:(1-w1(x))/dt(ya,x)+w1(x)*((1-w2(x))+w2(x)/dt(yc,x))
    X=march(x0,lambda x:float(yc(x))>=E_,rate);tc=yc(X);tc=tc-(tc[-1]-E_)*S5(np.arange(len(X)),len(X)-50,len(X)-1);e=S5(X,183,200)
    a=samp(Rn,ya(X),{s:off(yaf[s],ya,X) for s in full});b=samp(D_,X,{s:X for s in full});c=samp(Wk,tc,{s:ycf[s](X)*(1-e)+tc*e for s in full})
    p1,p2=w1(X),w2(X);CB,yab=vjoin(a,b,p1);b=shift(b,CB);ab=dict(P=np.c_[a['P'][:,0]*0,yab,yab*0]);CC,yc_=vjoin(ab,c,p2);c=shift(c,CC);f2={Q:S5(X,84,136),P:S5(X,145,179)}
    q=join(join(a,b,p1,fAB(X)),c,p2,f2);q['P'][:,1]=yc_;r0=rt(Rn,f0);r1=rt(Wk,E_)+CC-r0;q=rel(q,r0);G,H,ov=solve(q['G'],q['P'],{s:q[s] for s in full});R=root(q['P'],q['P'][0,1],q['P'][-1,1],0,r1[1],vr,-vw,120);put('Run_To_Walk_'+tag,G,H,R,X=X,Yc=tc,wa=1-p1,wc=np.minimum(p2,np.min([f2[s] for s in full],0)));print('   alcance',round(ov,4),CB.round(3),CC.round(3))
def settle(b,X,land):
    """each foot takes its final place for the idle while it is in the air"""
    C=np.array([np.mean([b[s][-1,0]-Id.A[s][0,0] for s in full])*0,np.mean([b[s][-1,1]-Id.A[s][0,1] for s in full]),0])
    for s in full:
        w=S5(X,*land[s]);d=Id.A[s][0]+C-b[s][-1];r=Ro.from_matrix(Id.G[0,LEGS[s][0]]@b['G'][-1,LEGS[s][0]].T).magnitude();print('   ajuste del pie',s,'cm',(d*100).round(1),'grados',round(float(np.degrees(r)),1));b[s]=b[s]+w[:,None]*d
        for i in LEGS[s]: q_=Ro.from_matrix(Id.G[0,i]@b['G'][-1,i].T).as_rotvec();b['G'][:,i]=Ro.from_rotvec(w[:,None]*q_).as_matrix()@b['G'][:,i]
    return b,C
def toidle(nm,q,X,C,f0,C0,v0,bl,**k):
    n=len(X);m=np.mod(np.arange(n)-(n-1),Id.L);i_=dict(G=Id.G[m],P=Id.P[m]+C,**{s:np.tile(Id.A[s][0]+C,(n,1)) for s in full});wi=S5(np.arange(n),n-1-bl,n-1);q=join(q,i_,wi,{s:wi for s in full});r0=rt(C0,f0);q=rel(q,r0)
    G,H,ov=solve(q['G'],q['P'],{s:q[s] for s in full});R=root(q['P'],q['P'][0,1],q['P'][-1,1],0,(C-r0)[1],v0,0,120);put(nm,G,H,R,X=X,wi=wi,**k);print('   alcance',round(ov,4),C.round(3))
def runstop(tag):
    f0,P,Q,D_,ya,yaf,x0,off,w1,fAB=brake(tag);rate=lambda x:(1-w1(x))/dt(ya,x)+w1(x);X=march(x0,lambda x:x>=262,rate);X=X-(X[-1]-262)*S5(np.arange(len(X)),len(X)-40,len(X)-1)
    a=samp(Rn,ya(X),{s:off(yaf[s],ya,X) for s in full});b=samp(D_,X,{s:X for s in full});p1=w1(X);CB,yab=vjoin(a,b,p1);b=shift(b,CB);b,C=settle(b,X,{Q:(84,136),P:(145,179)});q=join(a,b,p1,fAB(X));q['P'][:,1]=yab;toidle('Run_Stop_'+tag,q,X,C,f0,Rn,vr,95,wa=1-p1)
def quickstop(tag):
    """the person stops two steps later: the last two steps of CMU 104_19"""
    j=EXW[tag];f0=WF(j);F=WS.foot(j);O=ALT[F];S_=Clip(W_+'ss.npz');S_=S_ if F=='R' else mir(S_);S=[WS.t(j+i) for i in range(4)];of=[WS.off(j-1+i) for i in range(4)];c=QS;F1,Oo,O1,Fo,F2,E_=c['F1'],c['Oo'],c['O1'],c['Fo'],c['F2'],c['end'];s1=(S[1]-S[0])/(O1-F1);x0=F1-10/s1
    ya=tmap([(F1-60/s1,S[0]-60),(F1,S[0]),(O1,S[1]),(F2,S[2])]);yaf={F:tmap([(x0,f0),(F1,S[0]),(Fo,of[1]),(F2,S[2])]),O:tmap([(x0,f0),(Oo,of[0]),(O1,S[1])])};off=lambda f,g,q:f(q)+(g(q)-f(q))*(1-S5(q,x0,x0+10));w1=lambda x:S5(x,x0,c['w1']);rate=lambda x:(1-w1(x))/dt(ya,x)+w1(x)*c.get('rate',1.)
    X=march(x0,lambda x:x>=E_,rate);X=X-(X[-1]-E_)*S5(np.arange(len(X)),len(X)-40,len(X)-1);Xa=np.minimum(X,F2);a=samp(Wk,ya(Xa),{s:off(yaf[s],ya,Xa) for s in full});b=samp(S_,X,{s:X for s in full});p1=w1(X);CB,yab=vjoin(a,b,p1);b=shift(b,CB);b,C=settle(b,X,{O:(Oo+2,O1-3),F:(Fo+1,F2-4)});q=join(a,b,p1,{O:S5(X,Oo+2,O1-3),F:S5(X,Fo+1,F2-4)});q['P'][:,1]=yab;toidle('Walk_Stop_Quick_'+tag,q,X,C,f0,Wk,-vw,c['bl'],wa=1-p1)
QS=dict(F1=528,Oo=536,O1=577,Fo=621,F2=654,end=742,w1=578,bl=70)
def quickstart():
    """the same captured start, without the first half second of stillness, handed over to the walk one step earlier"""
    c=QT;S_=Clip(W_+'ss.npz');x0=c['s0'];yc=tmap([(162,70),(234,136),(311,202)]);ycf={'L':tmap([(162,70),(227,149),(311,202)]),'R':tmap([(150,82),(234,136),(311,202)])};E_=192.;w2=lambda x:S5(x,*c['w2']);rate=lambda x:(1-w2(x))*c['rate']+w2(x)/dt(yc,x)
    X=march(x0,lambda x:float(yc(x))>=E_,rate);tc=yc(X);tc=tc-(tc[-1]-E_)*S5(np.arange(len(X)),len(X)-40,len(X)-1);n=len(X);e=S5(X,c['e'],X[-1]);b=samp(S_,X,{s:X for s in full});cc=samp(Wk,tc,{s:ycf[s](X)*(1-e)+tc*e for s in full});p2=w2(X);p2[-1]=1
    k=np.mod(np.arange(n),Id.L);d={s:Id.A[s][0]-b[s][0] for s in full};print('   pie a pie con el quieto cm',{s:(v*100).round(1).tolist() for s,v in d.items()});wi=1-S5(np.arange(n),0,c['bl']);i_=dict(G=Id.G[k],P=Id.P[k],**{s:np.tile(Id.A[s][0],(n,1)) for s in full});CC,yy=vjoin(b,cc,p2);cc=shift(cc,CC);f2={'R':S5(X,156,229),'L':S5(X,231,c['fl'])};q=join(b,cc,p2,f2);q['P'][:,1]=yy;q=join(q,i_,wi,{s:wi for s in full})
    G,H,ov=solve(q['G'],q['P'],{s:q[s] for s in full});R=root(q['P'],q['P'][0,1],q['P'][-1,1],0,(rt(Wk,E_)+CC)[1],0,-vw,120);R[:,0]=0;put('Walk_Start_Quick',G,H,R,X=X,Yc=tc,wc=np.minimum(p2,np.min([f2[s] for s in full],0)));print('   alcance',round(ov,4),CC.round(3))
QT=dict(s0=58,w2=(150,292),e=270,fl=297,bl=26,rate=1.)
# ---- two new takes: a person who leaves from still straight into a run (CMU 143_03) and one who stops a run dead (CMU 143_02)
RQ=os.environ.get('RSRC','/home/claude/work/RS/src/')
def runstart():
    c=RT;B=Clip(RQ+'rs3.npz');h=B.L//2;B.P=B.P[:h+1].copy();B.A={s:a[:h+1].copy() for s,a in B.A.items()};B.G=B.G[:h+1];B.H=B.H[:h+1];x0=c['s0'];cx=Rn.P[:,0].mean()
    soften(B,c['soft'],c['lean'],0,130)
    yc=tmap([(c['R1'],34),(c['L1'],78)]);ycf={'R':tmap([(c['R0'],-25),(c['R1'],34),(c['Ro'],65)]),'L':tmap([(c['Lo'],20),(c['L1'],78)])};w2=lambda x:S5(x,*c['w2']);rate=lambda x:(1-w2(x))*c['rate']+w2(x)/dt(yc,x);X=march(x0,lambda x:float(yc(x))>=90,rate);tc=yc(X);n=len(X);tc=tc-(tc[-1]-90)*S5(np.arange(n),n-24,n-1);e=S5(X,c['L1']-8,X[-1])
    Xb=np.minimum(X,h-1);b=samp(B,Xb,{s:Xb for s in full});b=shift(b,np.r_[np.mean([Id.A[s][0]-b[s][0] for s in full],0)[:2],0]);cc=samp(Rn,tc,{s:ycf[s](X)*(1-e)+tc*e for s in full});p2=w2(X);p2[-1]=1
    for s,(u,v) in(('R',(c['R0'],c['R1']-2)),('L',(c['Lo']+1,c['L1']-3))):   # both feet leave from the idle stance
        w=1-S5(X,u,v);d=Id.A[s][0]-b[s][0];print('   pie',s,'desde el quieto cm',(d*100).round(1),end=' ');b[s]=b[s]+d*w[:,None]
        for i in LEGS[s]: q_=Ro.from_matrix(Id.G[0,i]@b['G'][0,i].T).as_rotvec();b['G'][:,i]=Ro.from_rotvec(q_*w[:,None]).as_matrix()@b['G'][:,i]
    print();CC,yy=vjoin(b,cc,p2);cc=shift(cc,CC);f2={'R':S5(X,*c['fR']),'L':S5(X,c['Lo']+2,c['L1']-3)};q=join(b,cc,p2,f2);q['P'][:,1]=yy;k=np.mod(np.arange(n),Id.L);wi=1-S5(np.arange(n),0,c['bl']);i_=dict(G=Id.G[k],P=Id.P[k],**{s:np.tile(Id.A[s][0],(n,1)) for s in full});q=join(q,i_,wi,{s:wi for s in full})
    G,H,ov=solve(q['G'],q['P'],{s:q[s] for s in full});R=root(q['P'],q['P'][0,1],q['P'][-1,1],0,(rt(Rn,90)+CC)[1],0,vr,120);R[:,0]=0;put('Run_Start',G,H,R,X=X,Yc=tc,wc=np.minimum(p2,np.min([f2[s] for s in full],0)));print('   alcance',round(ov,4),CC.round(3))
RT=dict(s0=44,R0=65,R1=98,Ro=118,Lo=101,L1=130,w2=(84,138),fR=(78,98),rate=1.,bl=26,soft=.4,lean=10)
def quickrunstop(tag):
    """stops in two contacts: one foot, a small hop, both feet"""
    c=RK_;j=EXR[tag];f0=RF(j);Q=RS.foot(j);P=ALT[Q];B=Clip(RQ+'rs2.npz');h=B.L//2;B.P=B.P[:h+1];B.A={s:a[:h+1] for s,a in B.A.items()};B.G=B.G[:h+1];t_=np.arange(h+1);B.P[:,1]*=c['ky'];[B.A[s_].__setitem__((slice(None),1),B.A[s_][:,1]*c['ky']) for s_ in full];B.A['R'][:,2]-=.0155*S5(t_,48,59)*(1-S5(t_,67,78));B=B if Q=='R' else mir(B)
    D=[RS.t(j-1+k) for k in range(3)];do=[RS.off(j-2+k) for k in range(4)];s1=(D[1]-f0)/(c['Q1']-c['x0']);x0=c['x0'];ya=lambda x:f0+(np.asarray(x,float)-x0)*s1;yaf={P:tmap([(x0,f0),(c['Po'],do[1]),(c['P1'],D[2])]),Q:tmap([(x0,f0),(c['Q1'],D[1]),(c['Qo'],do[2])])};w1=lambda x:S5(x,x0,c['w1']);rate=lambda x:(1-w1(x))/s1+w1(x)
    X=march(x0,lambda x:x>=c['end'],rate);n=len(X);X=X-(X[-1]-c['end'])*S5(np.arange(n),n-30,n-1);Xa=np.minimum(X,c['P1']);a=samp(Rn,ya(Xa),{s:yaf[s](Xa) for s in full});b=samp(B,X,{s:X for s in full});p1=w1(X);CB,yab=vjoin(a,b,p1);b=shift(b,CB);wP,wQ=(c['Po']+1,c['P1']-2),(x0+1,c['Q1']-1);b,C=settle(b,X,{P:wP,Q:(c['Qo']+1,c['Q2'])} if c['late'] else {P:wP,Q:wQ});q=join(a,b,p1,{P:S5(X,*wP),Q:S5(X,*wQ)});q['P'][:,1]=yab;toidle('Run_Stop_Quick_'+tag,q,X,C,f0,Rn,vr,c['bl'],wa=1-p1)
RK_=dict(x0=34,Q1=59,Qo=67,Q2=82,Po=48,P1=79,w1=70,end=168,bl=70,late=0,ky=.76)
Wk=Clip(W_+'c0702.npz');Rn=Clip(W_+'r0907.npz');Id=Clip(W_+'cmp/Idle.npz');vw=-Wk.TV[1]/Wk.L*120;vr=Rn.TV[1]/Rn.L*120
JOBS={}
for t in EXW:
    JOBS['Walk_Stop_Quick_'+t]=lambda t=t:quickstop(t)
    for b in WT: JOBS[f'{b}_{t}']=lambda b=b,t=t:turn90(b,t)
    for b in WU: JOBS[f'{b}_{t}']=lambda b=b,t=t:turn180(b,t)
    JOBS['Walk_To_Run_'+t]=lambda t=t:torun(t)
for t in EXR: JOBS['Run_To_Walk_'+t]=lambda t=t:runwalk(t);JOBS['Run_Stop_'+t]=lambda t=t:runstop(t)
JOBS['Walk_Start_Quick']=quickstart;JOBS['Run_Start']=runstart
for t in EXR: JOBS['Run_Stop_Quick_'+t]=lambda t=t:quickrunstop(t)
OLD=[k for k in JOBS if k.endswith('_R1') and 'Quick' not in k]   # already delivered without suffix
if __name__=='__main__':
    for _k,_v in json.loads(os.environ.get('RSP','{}')).items(): globals()[_k].update(_v)
    for k in (sys.argv[2].split(',') if len(sys.argv)>2 else [k for k in JOBS if k not in OLD]): print(k);JOBS[k]()
