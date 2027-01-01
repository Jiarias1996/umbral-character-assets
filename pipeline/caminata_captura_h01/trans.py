"""Walk_To_Run / Run_To_Walk / Run_Stop made only of captured motion. One capture of a person who really changes gait leads;
the walk and the run that it joins are synchronised to it by the strike and toe-off of each foot, and every foot changes
from one capture to the next while it is in the air.   python trans.py outdir"""
import sys;sys.path.insert(0,'/home/claude/scripts');from compose import *
import os;Z_,UA,UB,W2A,W2B,PUSH=[float(x) for x in os.environ.get('TR','.25,20,84,86,144,.14').split(',')]
S5=lambda x,a,b:smoothstep((x-a)/(b-a))
class Shear(Clip):
    """straight-line copy: removes the small heading error of a take with a fixed shear of the floor (planted feet stay planted)"""
    def __init__(s,nz,a,b,x0=0.):
        super().__init__(nz);y=s.P[a:b,1];k=np.polyfit(y,s.P[a:b,0],1);print(nz.split('/')[-1],'deriva lateral cm/m',round(k[0]*100,1))
        for A in(s.P,s.A['L'],s.A['R']): A[:,0]-=np.polyval(k,A[:,1])-x0
def tmap(pairs,end_rate=None):
    x,y=zip(*pairs);f=PchipInterpolator(x,y,extrapolate=True);d=f.derivative();x0,x1=x[0],x[-1];r0,r1=float(d(x0)),float(d(x1)) if end_rate is None else end_rate
    g=lambda q:np.where(q<x0,y[0]+(q-x0)*r0,np.where(q>x1,y[-1]+(q-x1)*r1,f(np.clip(q,x0,x1))));return g
def samp(c,t,tf):
    """pelvis and upper body at time t, each foot at its own event-matched time"""
    a=c.at(t);G=a['G'].copy();o=dict(P=a['P'])
    for s in full: b=c.at(tf[s]);o[s]=b[s];G[:,LEGS[s]]=b['G'][:,LEGS[s]]
    o['G']=G;return o
def march(x0,done,rate,n=2000):
    X=[x0];sub=8
    while not done(X[-1]) and len(X)<n:
        x=X[-1]
        for _ in range(sub): x+=rate(x)/sub
        X.append(x)
    return np.array(X)
def shift(a,C): return {k:(v+C if k!='G' else v) for k,v in a.items()}
def mid(w): return int(np.argmin(abs(w-.5)))
def vjoin(a,b,w,add=0.):
    """offset that places capture b so that the forward SPEED (not the position) passes from one capture to the other"""
    va,vb=np.diff(a['P'][:,1]),np.diff(b['P'][:,1]);m=(w[1:]+w[:-1])/2;y=np.r_[a['P'][0,1],a['P'][0,1]+np.cumsum(va*(1-m)+vb*m)]-add;return np.array([0,y[-1]-b['P'][-1,1],0]),y
def soften(c,k,l0,a,b):
    """hand correction: a runner's start leans more than this character needs; keep the captured curve, reduce what exceeds l0 degrees"""
    v=c.H[:,I['Neck']]-c.H[:,I['Hips']];l=gf(np.degrees(np.arctan2(-v[:,1],v[:,2])),4);d=k*np.logaddexp(0,(l-l0)/3)*3;print('inclinación máx',round(float(l[a:b].max()),1),'queda',round(float((l-d)[a:b].max()),1))
    leg=[I[F+x] for F in full.values() for x in('UpperLeg','LowerLeg','KneeHelper','Foot','Toes')]
    for i,n in enumerate(N):
        if i in leg or n=='Root': continue
        c.G[:,i]=Ro.from_euler('x',(-d*{'Hips':.3,'Spine':.5,'Chest':.75}.get(n,1.))[:,None],degrees=True).as_matrix()@c.G[:,i]
def dt(f,x,h=.5): return float((f(x+h)-f(x-h))/(2*h))
def join(a,b,w,wf,wu=None):
    q=mix(a,b,w,wf,np.zeros(3))
    if wu is not None:   # trunk, head and arms may change more slowly than the pelvis
        g=slerp(a['G'],b['G'],wu[:,None]);low=[I['Hips']]+[i for v in LEGS.values() for i in v];k=[i for i in range(len(N)) if i not in low and 'Leg' not in N[i] and 'Knee' not in N[i]];q['G'][:,k]=g[:,k]
    return q
def report(name,A,G,H,ov,C): print('  ',name,'alcance',round(ov,4),C)
if __name__=='__main__':
    Wk=Clip(W_+'c0702.npz');Rn=Clip(W_+'r0907.npz');cx=(Wk.P[:,0].mean()+Rn.P[:,0].mean())/2;U=Shear(W_+'j55.npz',20,170,cx);D=Shear(W_+'j57.npz',5,200,cx);soften(U,.4,9,0,110);U.P[:,2]+=(lambda q:float(Z_)*np.logaddexp(0,(.785-q)/.01)*.01)(gf(U.P[:,2],3));vw=Wk.TV[1]/Wk.L*120;vr=Rn.TV[1]/Rn.L*120
    which=sys.argv[2].split(',') if len(sys.argv)>2 else('Walk_To_Run','Run_To_Walk','Run_Stop')
    if 'Walk_To_Run' in which:
        ya=tmap([(-10,-35),(20,0),(32,10),(71,70),(106,136)]);yaf={'R':tmap([(20,0),(32,10),(69,82),(106,136)]),'L':tmap([(20,0),(35,19),(71,70)])}
        yc=tmap([(71,-12),(106,34),(143,78)],end_rate=1.);ycf={'R':tmap([(68,-25),(106,34),(131,65),(155,90)],1.),'L':tmap([(71,-12),(99,20),(143,78)],1.)}
        w1=lambda x:S5(x,20,64);w2=lambda x:S5(x,W2A,W2B);rate=lambda x:(1-w1(x))/dt(ya,x)+w1(x)*((1-w2(x))+w2(x)/dt(yc,x))
        x0=20.;X=march(x0,lambda x:float(yc(x))>=90,rate);X=X-(X[-1]-float(143+12))*smoothstep((np.arange(len(X))-(len(X)-30))/29)
        off=lambda f,g,q:f(q)+(g(q)-f(q))*(1-S5(q,x0,x0+12))      # the clip leaves exactly from walk frame 0
        a=samp(Wk,ya(X),{s:off(yaf[s],ya,X) for s in full});b=samp(U,X,{s:X for s in full});tc=yc(X);tc[-1]=90.;e=S5(X,141,152);c=samp(Rn,tc,{s:ycf[s](X)*(1-e)+tc*e for s in full})
        p1,p2=w1(X),w2(X);p2[-1]=1;CB,yab=vjoin(a,b,p1,PUSH*S5(X,24,66));b=shift(b,CB);ab=dict(P=np.c_[a['P'][:,0]*0,yab,yab*0]);CC,yc_=vjoin(ab,c,p2);c=shift(c,CC)
        f1={'L':S5(X,37,68),'R':p1*0};f2={'R':S5(X,70,104),'L':S5(X,101,141)};q=join(join(a,b,p1,f1,S5(X,UA,UB)),c,p2,f2);q['P'][:,1]=yc_;G,H,ov=solve(q['G'],q['P'],{s:q[s] for s in full})
        R=root(q['P'],q['P'][0,1],q['P'][-1,1],0,CC[1]+Rn.TV[1],vw,vr,120);save('Walk_To_Run',G,H,R,None,X=X,Ya=ya(X),Yc=tc,wa=1-p1,wc=p2);print('  alcance',round(ov,4),CB.round(3),CC.round(3))
    # the run begins to brake at run frame 0, with the left foot on the floor
    ya=tmap([(5,-12),(43,34),(83,78)]);yaf={'L':tmap([(5,-12),(33,20),(83,78)]),'R':tmap([(-10,-25),(43,34),(81,65)])};x0=float(np.interp(0,ya(np.arange(5,60,.01)),np.arange(5,60,.01)));off=lambda f,g,q:f(q)+(g(q)-f(q))*(1-S5(q,x0,x0+12))
    w1=lambda x:S5(x,x0,66);fAB=lambda X:{'R':S5(X,x0+1,41),'L':S5(X,36,80)}
    if 'Run_To_Walk' in which:
        yc=tmap([(43,10),(83,70),(138,136),(181,202)],1.);ycf={'L':tmap([(83,70),(142,149),(181,202)],1.),'R':tmap([(43,10),(81,82),(138,136),(181,202)],1.)};w2=lambda x:S5(x,92,158);rate=lambda x:(1-w1(x))/dt(ya,x)+w1(x)*((1-w2(x))+w2(x)/dt(yc,x))
        L=Wk.L;X=march(x0,lambda x:float(yc(x))>=L,rate);tc=yc(X);tc=tc-(tc[-1]-L)*S5(np.arange(len(X)),len(X)-50,len(X)-1);e=S5(X,183,200)
        a=samp(Rn,ya(X),{s:off(yaf[s],ya,X) for s in full});b=samp(D,X,{s:X for s in full});c=samp(Wk,tc,{s:ycf[s](X)*(1-e)+tc*e for s in full})
        p1,p2=w1(X),w2(X);CB,yab=vjoin(a,b,p1);b=shift(b,CB);ab=dict(P=np.c_[a['P'][:,0]*0,yab,yab*0]);CC,yc_=vjoin(ab,c,p2);c=shift(c,CC);f2={'R':S5(X,84,136),'L':S5(X,145,179)}
        q=join(join(a,b,p1,fAB(X)),c,p2,f2);q['P'][:,1]=yc_;G,H,ov=solve(q['G'],q['P'],{s:q[s] for s in full});R=root(q['P'],q['P'][0,1],q['P'][-1,1],0,CC[1]+Wk.TV[1],vr,vw,120);save('Run_To_Walk',G,H,R,None,X=X,Ya=ya(X),Yc=tc,wa=1-p1,wc=p2);print('  alcance',round(ov,4),CB.round(3),CC.round(3))
    if 'Run_Stop' in which:
        Id=Clip(f'{sys.argv[1]}/Idle.npz');rate=lambda x:(1-w1(x))/dt(ya,x)+w1(x);X=march(x0,lambda x:x>=262,rate);X=X-(X[-1]-262)*S5(np.arange(len(X)),len(X)-40,len(X)-1);n=len(X)
        a=samp(Rn,ya(X),{s:off(yaf[s],ya,X) for s in full});b=samp(D,X,{s:X for s in full});p1=w1(X);CB,yab=vjoin(a,b,p1);b=shift(b,CB)
        C=np.array([0,np.mean([b[s][-1,1]-Id.A[s][0,1] for s in full]),0]);land={'R':(84,136),'L':(145,179)}
        for s in full:   # each foot takes its final place for the idle while it is in the air
            w=S5(X,*land[s]);d=Id.A[s][0]+C-b[s][-1];print('  ajuste del pie',s,'cm',(d*100).round(1),end=' ');b[s]=b[s]+w[:,None]*d
            r=Ro.from_matrix(Id.G[0,LEGS[s][0]]@b['G'][-1,LEGS[s][0]].T).as_rotvec();print('grados',np.degrees(r).round(1))
            for i in LEGS[s]: q_=Ro.from_matrix(Id.G[0,i]@b['G'][-1,i].T).as_rotvec();b['G'][:,i]=Ro.from_rotvec(w[:,None]*q_).as_matrix()@b['G'][:,i]
        q=join(a,b,p1,fAB(X));q['P'][:,1]=yab;k=np.mod(np.arange(n)-(n-1),Id.L);i_=dict(G=Id.G[k],P=Id.P[k]+C,**{s:np.tile(Id.A[s][0]+C,(n,1)) for s in full});wi=S5(np.arange(n),n-1-95,n-1);q=join(q,i_,wi,{s:wi for s in full})
        G,H,ov=solve(q['G'],q['P'],{s:q[s] for s in full});R=root(q['P'],q['P'][0,1],q['P'][-1,1],0,C[1],vr,0,120);save('Run_Stop',G,H,R,None,X=X,Ya=ya(X),wa=1-p1,wi=wi);print('  alcance',round(ov,4),CB.round(3),C.round(3))
