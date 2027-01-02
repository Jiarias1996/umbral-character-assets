"""start and stop of a walking loop from/to a standing state, out of the captured strides themselves: the trajectory of each boot in the air is the captured one,
carried rigidly so that it leaves from (or lands on) the stance of Idle; the carry only changes while the boot is in the air, so nothing planted slides. The pelvis advances with
the captured speed brought up from (down to) zero. The loop must begin just before the boot X leaves the floor; both clips use X first, then Y.
tr_bridge.py out.npz start|stop loop.npz state.npz state_frame '{"k":0.6,...}'"""
import sys;_a=sys.argv[1:] if __name__=='__main__' else [];_av=sys.argv;sys.argv=['x',''];sys.path.insert(0,'/home/claude/scripts');import os;os.environ['W_']='/home/claude/work/'
from polish import *;from scipy.spatial.transform import Rotation as Ro;from compose import Clip,smoothstep,solve,LEGS
import json
FT={s:I[F+'Foot'] for s,F in full.items()};TO={s:I[F+'Toes'] for s,F in full.items()};BO={s:RR[FT[s]].T@(RH[TO[s]]-RH[FT[s]]) for s in full};ss=lambda x,a,b:smoothstep((np.asarray(x,float)-a)/(b-a))
_T='/tmp/hr_br_%d.npz'%os.getpid()
def clip(f):
    d=dict(np.load(f));d.setdefault('ev',json.dumps({'L':[],'R':[]}));d.setdefault('TV',np.array([0,-float(d['travel']),0]));np.savez(_T,**{k:d[k] for k in('names','G','H','fps','TV','travel','ev')});c=Clip(_T);return c
def yaw(R,s): f=np.einsum('nij,kj,k->ni',R,RR[FT[s]],np.array([0,-1.,0]));return np.degrees(np.arctan2(f[:,0],-f[:,1]))
def ball(G,A,s): return A+np.einsum('nij,j->ni',G[:,FT[s]],BO[s])
def swings(W,thr=.0045):
    """air intervals of each boot over three cycles (frames counted from the loop start)"""
    G,H=W.G,W.H;c=clearance(G,H);n=W.L;o={}
    for s in full:
        v=np.linalg.norm(np.gradient(H[:,TO[s],:2],axis=0),axis=1)*120;a=(((c[s]>thr)&(v>.12))|(v>.34))[:n];a=np.r_[a,a,a,a];a=~gf((~a).astype(float),2.5).__gt__(.5);e=np.diff(np.r_[0,a.astype(int),0]);u,v_=np.where(e==1)[0],np.where(e==-1)[0]
        iv=[]
        for x,y in zip(u,v_):
            if iv and x-iv[-1][1]<9: iv[-1][1]=y
            else: iv.append([x,y])
        o[s]=[(x-2*n,y-2*n) for x,y in iv if y-x>12]
    return o
def carry(Gf,A,s,piv,dy,d,k):
    Q=Ro.from_euler('z',(dy*k)[:,None],degrees=True).as_matrix();return {i:Q@Gf[i] for i in Gf},np.einsum('nij,nj->ni',Q,A-piv)+piv+d*k[:,None]
def crossf(a,b,w): return {i:slerp(a[0][i],b[0][i],w) for i in a[0]},a[1]*(1-w)[:,None]+b[1]*w[:,None]
def run(out,mode,wf,tf,tk,c):
    W=clip(wf);T=clip(tf);sw=swings(W);n=W.L;VW=W.TV[1]/n*120;i0=dict(G=T.G,P=T.P)
    first=min(((x,y,s) for s in full for x,y in sw[s] if x>=c.get('from',-6)));X=first[2];Y={'L':'R','R':'L'}[X]
    if mode=='stop': sx=(first[0],first[1]);sy=min(q for q in sw[Y] if q[0]>=sx[0]+4);t0,t1=0,int(sy[1]+c.get('tail',50))
    else:
        sy=max(q for q in sw[Y] if q[1]<=c.get('last',8));sx=max(q for q in sw[X] if q[0]<sy[0]-4);t0,t1=int(sx[0]-c.get('lead',46)),0
    t=np.arange(t0,t1+1.);m=len(t);w_=W.at(t);tt=T.at(np.mod(tk+(t-t0 if mode=='start' else t-t1),T.L) if c.get('cyc_state',1) else np.clip(tk+(t-t0 if mode=='start' else t-t1),0,T.L));G0=T.G[:1]
    idf={s:{i:np.repeat(T.G[:1,i],m,0) for i in LEGS[s]} for s in full};idA={s:np.tile(T.A[s][0],(m,1)) for s in full}
    flat={}
    for s,(u,v) in((X,sx),(Y,sy)):
        # frame where the boot lies flat: before its swing (start) or after it (stop)
        prev=[q for q in sw[s] if q[1]<=u];nxt=[q for q in sw[s] if q[0]>=v]
        if mode=='start': a=max(q[1] for q in prev);b=u
        else: a=v;b=min(q[0] for q in nxt)
        r=np.arange(a,b+1);z=W.at(r.astype(float));p=ball(z['G'],z[s],s);z_=z['G'][:,FT[s]];tl=np.abs(np.einsum('nij,kj,k->ni',z_,RR[FT[s]],np.array([0,-1.,0]))[:,2]);q=np.linalg.norm(np.gradient(p,axis=0),axis=1)*120+tl*2;flat[s]=float(r[np.argmin(q)])
    fp={s:W.at(np.array([flat[s]])) for s in full};B0={s:ball(T.G[:1],T.A[s][:1],s)[0] for s in full};Bw={s:ball(fp[s]['G'],fp[s][s],s)[0] for s in full}
    hx=W.at(np.linspace(-n/2,n/2,60));latw=hx['P'][:,0].mean();v_=np.gradient(W.at(np.arange(t0-2,t1+3.))['P'][:,1])[2:-2]
    def path(e):   # pelvis advance and where Idle ends up, for a ramp end e
        if mode=='stop': r=1-ss(t,sx[0]-5,e);y=w_['P'][0,1]+np.r_[0,np.cumsum((v_*r)[:-1])];C=y[-1]-tt['P'][-1,1]
        else: r=ss(t,e,sy[1]-4);y=w_['P'][-1,1]-np.r_[np.cumsum((v_*r)[1:][::-1])[::-1],0];C=y[0]-tt['P'][0,1]
        return y,C
    k=c.get('k',.6);L_=None
    def frac(e):
        y,C=path(e)
        if mode=='stop': q=Bw[X][1]-W_Y;return ((B0[X][1]+C)-W_Y)/q
        q=Bxl-(W_Y);return (Bxl-(B0[Y][1]+C))/q
    if mode=='stop': z=W.at(np.array([sy[0]-8.]));W_Y=ball(z['G'],z[Y],Y)[0,1]
    else:
        z=W.at(np.array([sx[1]+8.]));Bxl=ball(z['G'],z[X],X)[0,1];z=W.at(np.array([sx[0]+6.]));W_Y=ball(z['G'],z[Y],Y)[0,1]
    lo,hi=(sx[1]-10.,sy[1]+30.) if mode=='stop' else (sx[0]-30.,sy[0]+10.);E=np.linspace(lo,hi,60);e=E[np.argmin([abs(frac(x)-k) for x in E])];y,Cy=path(e)
    lat=(ball(w_['G'],w_[X],X)[-1 if mode=='start' else 0,0]+Bw[Y][0])/2;C=np.array([latw-T.P[:,0].mean(),Cy,0])
    # pelvis
    ft={};D={}
    for s,(u,v) in((X,sx),(Y,sy)):
        dy=float(yaw(T.G[:1,FT[s]],s)[0]-yaw(fp[s]['G'][:,FT[s]],s)[0]);dy=(dy+180)%360-180;tgt=B0[s]+C;piv=Bw[s].copy();d=(tgt-piv)*[1,1,0];D[s]=(d,dy);kk=(1-ss(t,u,v)) if mode=='start' else ss(t,u,v)
        ws=w_[s].copy()
        if (mode=='start' and s==X) or (mode=='stop' and s==Y):   # a short step is also a low one
            kk_=ss(t,u,v);zb=np.interp(u,t,ws[:,2])*(1-kk_)+np.interp(v,t,ws[:,2])*kk_;in_=(t>u)&(t<v);ws[:,2]=np.where(in_,zb+(ws[:,2]-zb)*(1-(1-c.get('bajo',.55))*ss(t,u,u+.4*(v-u))*(1-ss(t,v-.4*(v-u),v))*(ws[:,2]>zb)),ws[:,2])
        raw=({i:w_['G'][:,i] for i in LEGS[s]},ws);q=carry(raw[0],raw[1],s,piv,dy,d,kk);f=flat[s]
        if mode=='start': a,b=(u-c.get('roll',30),u-2) if f<u-c.get('roll',30) else (f-4,u-2);cw=ss(t,a,b);cw=np.where(t>=u-2,1,cw);ft[s]=crossf((idf[s],idA[s]+C),q,cw)
        else: a=min(max(f-14,v-6),t1-34);b=min(a+c.get('settle',30),t1-4);ft[s]=crossf(q,(idf[s],idA[s]+C),ss(t,a,b))
    if mode=='start': wu=ss(t,t0,sx[1]+10);wl=ss(t,t0+4,sx[0]+4);px=(w_['P'][:,0]+D[Y][0][0]*(1-ss(t,*sy)));P=np.c_[(tt['P'][:,0]+C[0])*(1-wl)+px*wl,y+(tt['P'][:,1]-tt['P'][0,1])*(1-wu)+0,tt['P'][:,2]*(1-wu)+w_['P'][:,2]*wu]
    else: wu=1-ss(t,sx[0]-4,sy[1]+18);wl=1-ss(t,sy[0]-6,sy[1]+24);px=(w_['P'][:,0]+D[X][0][0]*ss(t,*sx));P=np.c_[(tt['P'][:,0]+C[0])*(1-wl)+px*wl,y+(tt['P'][:,1]-tt['P'][-1,1])*(1-wu),tt['P'][:,2]*(1-wu)+w_['P'][:,2]*wu]
    G=slerp(tt['G'],w_['G'],wu[:,None]);A={}
    for s in full:
        for i in LEGS[s]: G[:,i]=ft[s][0][i]
        A[s]=ft[s][1]
    # the sole never goes under the floor
    G,H,ov=solve(G,P,A);cl=clearance(G,H)
    for s in full:
        low=np.maximum(-cl[s],0);A[s]=A[s]+np.c_[low*0,low*0,gf(low,2)*1.1*np.clip(np.minimum(np.arange(m),m-1-np.arange(m))/6.,0,1)]
    G,H,ov=solve(G,P,A);cl=clearance(G,H)
    # root and origin: the clip starts at the origin
    r0=C if mode=='start' else np.zeros(3);rT=W.TV/n
    rootW=lambda q:rT*q;end=rootW(0) if mode=='start' else C;R=np.zeros((m,3));u_=np.gradient(y)*120;yy=y-y[0]
    from compose import root
    s0,s1=(C[1],0.) if mode=='start' else (0.,C[1]);ry=root(P,P[0,1],P[-1,1],s0,s1,0 if mode=='start' else VW,VW if mode=='start' else 0,120)[:,1];R[:,1]=ry;x0=C[0];R[:,0]=x0*(1-ss(t,sx[0],t1)) if mode=='start' else x0*ss(t,t0,sy[1]);o=R[0].copy();H=H-o;R=R-o
    G[:,I['Root']]=RR[I['Root']];H[:,0]=R;np.savez(out,wu=wu,names=N,G=G,H=H,fps=120.,TV=R[-1]-R[0],travel=abs(R[-1,1]-R[0,1]),ev=json.dumps({'L':[],'R':[]}),vuelo=json.dumps({X:[int(sx[0]-t0),int(sx[1]-t0)],Y:[int(sy[0]-t0),int(sy[1]-t0)]}))
    sl={s:[] for s in full}
    for s in full:
        b=H[:,TO[s],:2];v=np.linalg.norm(np.diff(b,axis=0),axis=1)*120;g=(cl[s][1:]<.003)&(cl[s][:-1]<.003);sl[s]=round(float(v[g].max()) if g.any() else 0,2)
    print(os.path.basename(out)[:-4],m-1,'cuadros',round((m-1)/120,2),'s avance',round(float(R[-1,1]-R[0,1]),2),'lado',round(float(R[-1,0]-R[0,0]),3),f'| {X} vuela {sx} luego {Y} {sy} | paso corto {frac(e):.2f} rampa {e:.0f}','| lleva mm/grados',{s:(D[s][0][:2]*1000).round().tolist()+[round(D[s][1])] for s in D},'| alcance',round(ov,3),'| piso min mm',{s:round(float(cl[s].min())*1000,1) for s in cl},'| apoyado, vel max m/s',sl,flush=True)
if __name__=='__main__': run(_a[0],_a[1],_a[2],_a[3],int(_a[4]),json.loads(_a[5]) if len(_a)>5 else {})
