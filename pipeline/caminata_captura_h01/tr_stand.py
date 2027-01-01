"""standing and crouched states on the exact feet of Idle: captured pelvis, trunk, arms and head; the legs are solved again on those feet.
Quiet loops are a captured stretch whose last frames dissolve into the captured frames that come before its first one.   tr_stand.py outdir"""
import sys,os;os.environ.setdefault('W_','/home/claude/work/N/');_o=sys.argv[1];sys.argv=['x',_o];sys.path.insert(0,'/home/claude/scripts')
from compose import *;SRC='/home/claude/work/TR/src/'
import compose
compose.W_=W_
def npz(f): d=np.load(f);return d['G'].astype(float),d['H'].astype(float)
IG,IH=npz(W_+'cmp/Idle.npz');iDR=np.einsum('nij,kj->nik',IG[:,I['Hips']],RR[I['Hips']]);IP=IH[:,I['Hips']]-np.einsum('nij,j->ni',iDR,RH[I['Hips']]-hc);LI=len(IG)-1
FI={s:IH[0,I[F+'Foot']] for s,F in full.items()};MI=(FI['L']+FI['R'])/2*[1,1,0]
class Take:
    def __init__(s,k,raw0,still=None,dz=0.,dy=0.):   # raw0 = raw frame of its frame 0;  still = raw frames where both feet are planted, to centre them
        s.G,H=npz(SRC+k+'.npz');DR=np.einsum('nij,kj->nik',s.G[:,I['Hips']],RR[I['Hips']]);s.P=H[:,I['Hips']]-np.einsum('nij,j->ni',DR,RH[I['Hips']]-hc);a,b=(still[0]-raw0,still[1]-raw0) if still else(0,len(H));s.o=raw0
        m=np.mean([H[a:b,I[F+'Foot']].mean(0) for F in full.values()],0)*[1,1,0];s.P=s.P-m+MI+[0,dy,dz]
    def at(s,x):
        y=np.clip(np.asarray(x,float)-s.o,0,len(s.G)-1.0001);i=y.astype(int);w=y-i;return slerp(s.G[i],s.G[i+1],w[:,None]),s.P[i]*(1-w)[:,None]+s.P[i+1]*w[:,None]
def idle(k): k=np.mod(np.asarray(k),LI).astype(int);return IG[k].copy(),IP[k].copy()
def mixp(a,b,w): w=np.broadcast_to(w,(len(a[0]),)).astype(float);return slerp(a[0],b[0],w[:,None]),a[1]*(1-w)[:,None]+b[1]*w[:,None]
def knees_in(G,P,A,k):
    """deep crouch on a narrower stance than the capture's: the knees come back towards the front by a fraction k of how much they open, only when she is low"""
    DR=np.einsum('nij,kj->nik',G[:,I['Hips']],RR[I['Hips']]);fw=np.einsum('nij,j->ni',DR,[0,-1.,0])*[1,1,0];fw=unit(fw);w=smoothstep((.72-P[:,2])/.25);o={}
    for s,F in full.items():
        Hp=P+np.einsum('nij,j->ni',DR,RH[I[F+'UpperLeg']]-hc);e=unit(A[s]-Hp);i=I[F+'UpperLeg'];hx=G[:,i,:,0];hx=unit(hx-(hx*e).sum(1,keepdims=True)*e);f=np.cross(hx,e);f*=np.sign((f*fw).sum(1,keepdims=True));q=unit(fw-(fw*e).sum(1,keepdims=True)*e);an=np.arctan2((np.cross(f,q)*e).sum(1),(f*q).sum(1));G[:,i]=Ro.from_rotvec(e*(an*k*w)[:,None]).as_matrix()@G[:,i];o[s]=round(float(np.degrees(np.abs(an*w)).max()))
    print('   rodillas abiertas',o,'grados, se cierran',k)
def put(nm,GP,kn=0,**k):
    G,P=GP;n=len(G);G=G.copy();A={}
    for s in full:
        A[s]=np.tile(FI[s],(n,1))
        for i in LEGS[s]: G[:,i]=IG[0,i]
    if kn: knees_in(G,P,A,kn)
    G,H,ov=solve(G,P,A);save(nm,G,H,np.zeros((n,3)),None,**k);print('   alcance',round(ov,3))
def loop(T,a,b,x,rate=1.,rot=0):
    """raw frames a..b as a loop; the last x frames dissolve into a-x..a"""
    n=int(round((b-a)/rate));t=a+(b-a)*np.arange(n+1)/n;g=T.at(t);u=t-(b-a);w=smoothstep((t-(b-x))/x);return mixp(g,T.at(np.maximum(u,T.o)),w)
def ramp(n,a,b): return smoothstep((np.arange(n)-a)/(b-a))
def cost(T,lo,hi,Lm,LM,x):
    """best loop in a stretch"""
    best=[];K=[I[k] for k in('Hips','Chest','UpperChest','Head','LeftUpperArm','RightUpperArm','LeftLowerArm','RightLowerArm')]
    for L in range(Lm,LM,6):
        for a in range(lo+x,hi-L,6):
            b=a+L;e=0
            for q in(0,x//2,x): g,p=T.at([a-q,b-q]);e+=np.degrees(np.linalg.norm(Ro.from_matrix(np.swapaxes(g[0][K],1,2)@g[1][K]).as_rotvec(),axis=1)).mean()+np.linalg.norm(p[0]-p[1])*100
            best.append((round(e/3,1),a,b))
    best.sort();print(best[:4]);return best[0][1:]
if __name__=='__main__':
    # alert
    A=Take('al4',1066,(1070,1505));a,b=cost(A,1066,1512,250,380,40);put('Idle_Alert',loop(A,a,b,40),raw=[a,b])
    A=Take('al5',1664,(1670,2190));a,b=cost(A,1664,2194,300,460,40);put('Idle_Alert_B',loop(A,a,b,40),raw=[a,b])
    # looks around: from Idle and back to Idle
    A=Take('look',4,(4,440));t=np.arange(4,471.);n=len(t);g=A.at(t);g=mixp(idle(np.arange(n)),g,ramp(n,0,60));put('Idle_Look_Around',mixp(g,idle(np.arange(n)-(n-1)),ramp(n,n-75,n-1)))
    # scared
    A=Take('scared',4,(4,470));a,b,x=300,632,56;L=loop(A,a,b,x);put('Scared_Idle',L);t=np.arange(36,a+1.);n=len(t);put('Scared_Enter',mixp(idle(np.arange(n)),A.at(t),ramp(n,0,40)))
    ex=b-x-1;t=np.arange(ex,800.);n=len(t);g=A.at(t);put('Scared_Exit',mixp(g,idle(np.arange(n)-(n-1)),ramp(n,n-60,n-1)),sale_de=ex-a)
    # hurt
    A=Take('hurt0',4);a,b=cost(A,4,286,190,250,30);print(a,b);B=Take('hurt9',1960);put('Injured_Idle',loop(A,a,b,30),raw=[a,b]);put('zz_hurt9',B.at(np.arange(1960,2078.)))
    # cower
    A=Take('cower',500,(540,900));t=np.arange(588,690.);n=len(t);a,b,x,r=690,812,30,.5
    # the quiet loop runs at half speed; going in slows down to it and coming out speeds up from it, so the joins keep the speed too
    def times(a,b,r0,r1,m,end):
        rt=lambda k,n:(r0+(r1-r0)*smoothstep((k-(n-m))/m)) if end else (r0+(r1-r0)*smoothstep(k/m))
        for n in range(20,900):
            q=np.r_[0,np.cumsum(rt(np.arange(n)+.5,n))]
            if q[-1]>=b-a: return a+q*(b-a)/q[-1]
    K=.45;put('Cower_Idle',loop(A,a,b,x,r),K);t=times(588,a,.9,r,40,1);n=len(t)-1;put('Cower_Enter',mixp(idle(np.arange(n+1)),A.at(t),ramp(n+1,0,34)),K)
    ex=b-x;t=times(ex,929.,r,1.,36,0);n=len(t);put('Cower_Exit',mixp(A.at(t),idle(np.arange(n)-(n-1)),ramp(n,n-60,n-1)),K,sale_de=int((ex-a)/r))
