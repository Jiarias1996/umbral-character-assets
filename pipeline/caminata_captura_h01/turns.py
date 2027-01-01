"""Turn_Left_90 / Turn_Right_90 (on the spot) and Walk_Turn_Left_90 / Walk_Turn_Right_90, made only of captured turns.
Same idea as trans.py, in two dimensions: the turning person leads the time, every foot changes capture in the air, and the clip
ends exactly on the first frame of Idle or Walk, rotated 90 degrees. The Root bone carries the path and the heading.  turns.py outdir [clips]"""
import sys;sys.argv=[sys.argv[0]]+sys.argv[1:];sys.path.insert(0,'/home/claude/scripts');from trans import *
Rz=lambda a:Ro.from_euler('z',np.asarray(a,float)[...,None] if np.ndim(a) else a,degrees=True).as_matrix()
def xf(a,th,T=np.zeros(3)):
    R=Rz(th);o={k:v@R.T+T for k,v in a.items() if k!='G'};o['G']=R@a['G'];return o
def vj2(Pa,Pb,w):
    """forward speed (not position) passes from one capture to the other, in the floor plane"""
    m=((w[1:]+w[:-1])/2)[:,None];va,vb=np.diff(Pa[:,:2],axis=0),np.diff(Pb[:,:2],axis=0);y=np.r_[Pa[:1,:2],Pa[:1,:2]+np.cumsum(va*(1-m)+vb*m,axis=0)];return np.r_[y[-1]-Pb[-1,:2],0],y
def heading(G):
    f=np.einsum('nij,kj,k->ni',G[:,I['Hips']],RR[I['Hips']],np.array([0,-1,0.]));return np.degrees(np.unwrap(np.arctan2(f[:,0],-f[:,1])))
def root2(P,G,r1,th,v0,v1,fps=120):
    """smooth ground path and heading of the Root bone; starts at the origin, ends at r1 with heading th"""
    n=len(P);t=np.arange(n)/(n-1);e=70;q=P[:,:2]-((P[0,:2])*(1-t)[:,None]+(P[-1,:2]-r1)*t[:,None]);d1=Rz(th)[:2,:2]@np.array([0,-1.]);ext=np.r_[q[0]+np.outer(np.arange(-e,0)/fps,[0,-v0]),q,q[-1]+np.outer(np.arange(1,e+1)/fps,d1*v1)];g=gf(ext,.14*fps,axis=0)[e:-e]
    g=g+(0-g[0])*(1-smoothstep(t*3))[:,None]+(r1-g[-1])*smoothstep((t-2/3)*3)[:,None];h=heading(G);h=h-(h[0]*(1-t)+(h[-1]-th)*t);h=gf(np.r_[np.zeros(e),h,np.full(e,th)],.08*fps)[e:-e];h=h+(0-h[0])*(1-smoothstep(t*4))+(th-h[-1])*smoothstep((t-.75)*4);return np.c_[g,np.zeros(n)],h
def save2(name,G,H,R,h,**k):
    G=G.copy();H=H.copy();G[:,I['Root']]=Rz(h)@RR[I['Root']];H[:,I['Root']]=R;np.savez(f'{sys.argv[1]}/{name}.npz',names=N,G=G,H=H,fps=120.,travel=float(np.linalg.norm(R[-1]-R[0])),TV=R[-1]-R[0],turn=h[-1]-h[0],yaw=h,ev=json.dumps({'L':[],'R':[]}),**k);print(name,len(G)-1,'cuadros',round((len(G)-1)/120,2),'s, termina en',R[-1].round(2),'rumbo',round(float(h[-1]),2))
WT={'Walk_Turn_Left_90':dict(z='w19',th=90.,R1=93,Lo=104,L1=163,Ro=174,R2=243,Lo2=253,L2=312,w1=(0,150),w2=(200,268)),
    'Walk_Turn_Right_90':dict(z='w17',th=-90.,R1=131,Lo=145,L1=194,Ro=208,R2=261,Lo2=278,L2=334,w1=(0,180),w2=(226,292))}
ST={'Turn_Left_90':dict(z='t17',th=90.,x=(52,250),sw={'L':(88,121),'R':(165,208)}),'Turn_Right_90':dict(z='t19',th=-90.,x=(48,262),sw={'R':(78,133),'L':(181,211)})}
if __name__=='__main__':
    Wk=Clip(W_+'c0702.npz');vw=-Wk.TV[1]/Wk.L*120;which=sys.argv[2].split(',') if len(sys.argv)>2 else list(ST)+list(WT)
    for nm in which:
        if nm in WT:
            c=WT[nm];B=Clip(W_+c['z']+'.npz');th=c['th'];s1=60/(c['L1']-c['R1']);x0=c['R1']-10/s1
            ya=tmap([(c['R1']-60/s1,-50),(c['R1'],10),(c['L1'],70),(c['R2'],136)]);yaf={'R':tmap([(x0,0),(c['R1'],10),(c['Ro'],82),(c['R2'],136)]),'L':tmap([(x0,0),(c['Lo'],18),(c['L1'],70)])}
            yc=tmap([(c['L1'],70),(c['R2'],136),(c['L2'],202)],1.);ycf={'L':tmap([(c['L1'],70),(c['Lo2'],149),(c['L2'],202)],1.),'R':tmap([(c['Ro'],82),(c['R2'],136),(c['L2'],202)],1.)}
            a1=max(c['w1'][0],x0);w1=lambda x:S5(x,a1,c['w1'][1]);w2=lambda x:S5(x,*c['w2']);rate=lambda x:(1-w1(x))/dt(ya,x)+w1(x)*((1-w2(x))+w2(x)/dt(yc,x));off=lambda f,g,q:f(q)+(g(q)-f(q))*(1-S5(q,x0,x0+12))
            X=march(x0,lambda x:float(yc(x))>=Wk.L,rate);tc=yc(X);tc=tc-(tc[-1]-Wk.L)*S5(np.arange(len(X)),len(X)-40,len(X)-1);e=S5(X,c['L2']+1,c['L2']+18);Xb=np.minimum(X,B.L//2-1)
            a=samp(Wk,ya(X),{s:off(yaf[s],ya,X) for s in full});b=samp(B,Xb,{s:Xb for s in full});cc=xf(samp(Wk,tc,{s:ycf[s](X)*(1-e)+tc*e for s in full}),th);p1,p2=w1(X),w2(X);p2[-1]=1
            CB,yab=vj2(a['P'],b['P'],p1);b=shift(b,CB);CC,yy=vj2(yab,cc['P'],p2);cc=shift(cc,CC);f1={'L':S5(X,c['Lo']+2,c['L1']-4),'R':S5(X,c['Ro']+1,c['R2']-26)};f2={'R':S5(X,c['R2']-44,c['R2']-3),'L':S5(X,c['Lo2']+2,c['L2']-3)}
            q=join(join(a,b,p1,f1),cc,p2,f2);q['P'][:,:2]=yy;G,H,ov=solve(q['G'],q['P'],{s:q[s] for s in full});r1=(Rz(th)@np.array([0,Wk.TV[1],0])+CC)[:2]
            R,h=root2(q['P'],G,r1,th,vw,vw);save2(nm,G,H,R,h,X=X,Ya=ya(X),Yc=tc,wa=1-p1,wc=p2);print('  alcance',round(ov,4),'caminata pura desde el cuadro',int(np.argmax((p2>.999)&(f2['L']>.999))),'= Walk',round(float(tc[int(np.argmax((p2>.999)&(f2['L']>.999)))]),1))
        else:
            c=ST[nm];B=Clip(W_+c['z']+'.npz');Id=Clip(f'{sys.argv[1]}/Idle.npz');th=c['th'];X=np.arange(c['x'][0],c['x'][1]+1,1.);n=len(X);b=B.at(X);F0={s:Id.A[s][0] for s in full};t=np.arange(n)
            b=shift(b,np.r_[np.mean([F0[s]-b[s][0] for s in full],0)[:2],0]);r1=(np.mean([b[s][-1] for s in full],0)-Rz(th)@np.mean([F0[s] for s in full],0))*[1,1,0];F1={s:Rz(th)@F0[s]+r1 for s in full}
            for s in full:
                w=S5(X,*c['sw'][s])[:,None];d0,d1=F0[s]-b[s][0],F1[s]-b[s][-1];print('  ',nm,s,'ajuste inicial cm',(d0*100).round(1),'final',(d1*100).round(1),end=' ');b[s]=b[s]+d0*(1-w)+d1*w
                for i in LEGS[s]:
                    g=b['G'][:,i];D0=Id.G[0,i]@g[0].T;D1=Rz(th)@Id.G[0,i]@g[-1].T;print('grados',round(float(np.degrees(Ro.from_matrix(D0).magnitude())),1),round(float(np.degrees(Ro.from_matrix(D1).magnitude())),1),end=' ');b['G'][:,i]=slerp(np.tile(D0,(n,1,1)),np.tile(D1,(n,1,1)),w[:,0])@g
                print()
            a=dict(G=Id.G[np.mod(t,Id.L)],P=Id.P[np.mod(t,Id.L)],**{s:b[s] for s in full});k=np.mod(t-(n-1),Id.L);z=xf(dict(G=Id.G[k],P=Id.P[k]),th,r1);z.update({s:b[s] for s in full})
            for s in full:
                for i in LEGS[s]: a['G'][:,i]=b['G'][:,i];z['G'][:,i]=b['G'][:,i]
            wa=S5(t,0,46);wc=S5(t,n-1-60,n-1);o={s:wa for s in full};q=join(join(a,b,wa,o),z,wc,o);G,H,ov=solve(q['G'],q['P'],{s:q[s] for s in full});R,h=root2(q['P'],G,r1[:2],th,0,0);save2(nm,G,H,R,h,X=X,Ya=t.astype(float),Yc=k.astype(float),wa=1-wa,wc=wc);print('  alcance',round(ov,4))
