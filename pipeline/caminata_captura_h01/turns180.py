"""Turn_Left_180 / Turn_Right_180 (on the spot) and Walk_Turn_Left_180 / Walk_Turn_Right_180, made only of captured half turns (see turns.py).
The walking half turn needs two steps more than the 90 degree one, so the capture hands over to the walk one stride later.
turns180.py outdir [clips]"""
import sys;sys.path.insert(0,'/home/claude/scripts');from turns import *
WU={'Walk_Turn_Left_180':dict(z='v4l',th=180.,R1=86,Lo=89,L1=142,Ro=145,R2=186,L2=250,Ro2=253,R3=325,Lo3=328,L3=389,ho=(3.,22),wide=.055,w2=(270,345)),
    'Walk_Turn_Right_180':dict(z='v4r',th=-180.,R1=115,Lo=118,L1=162,Ro=165,R2=226,L2=307,Ro2=310,R3=374,Lo3=377,L3=440,ho=(7.,5),w2=(322,395))}
SU={'Turn_Left_180':dict(z='u1l',th=180.,x=(56,250),sw={'L':((158,205),),'R':((104,147),)}),'Turn_Right_180':dict(z='u1r',th=-180.,x=(54,250),sw={'R':((94,126),(182,222)),'L':((126,171),)},mid=('R','L',.04))}
def air(G,H,sg=3.):
    """hand correction: a foot in the air turns smoothly (the contact solver leaves a one-frame kink just after toe-off); planted feet and ends untouched"""
    n=len(G);e=smoothstep(np.arange(n)/12)*smoothstep((n-1-np.arange(n))/12)
    for s,F in full.items():
        f,t=I[F+'Foot'],I[F+'Toes'];z=H[:,t,2];w=smoothstep((z-z.min()-.01)/.02)*e
        for j in(f,t):
            q=Ro.from_matrix(G[:,j]).as_quat();q*=np.cumprod(np.r_[1,np.where((q[1:]*q[:-1]).sum(1)<0,-1,1)])[:,None];g=gf(q,sg,axis=0,mode='nearest');G[:,j]=slerp(G[:,j],Ro.from_quat(unit(g)).as_matrix(),w[:,None] if 0 else w)
        H[:,t]=H[:,f]+np.einsum('nij,kj,k->ni',G[:,f],RR[f],RH[t]-RH[f])
    return G,H
if __name__=='__main__':
    Wk=Clip(W_+'c0702.npz');vw=-Wk.TV[1]/Wk.L*120;which=sys.argv[2].split(',') if len(sys.argv)>2 else list(SU)+list(WU)
    for nm in which:
        if nm in WU:
            c=WU[nm];B=Clip(W_+c['z']+'.npz');th=c['th'];s1=60/(c['L1']-c['R1']);x0=c['R1']-10/s1
            ya=tmap([(c['R1']-60/s1,-50),(c['R1'],10),(c['L1'],70),(c['R2'],136)]);yaf={'R':tmap([(x0,0),(c['R1'],10),(c['Ro'],82),(c['R2'],136)]),'L':tmap([(x0,0),(c['Lo'],18),(c['L1'],70)])}
            yc=tmap([(c['L2'],70),(c['R3'],136),(c['L3'],202)],1.);ycf={'L':tmap([(c['L2'],70),(c['Lo3'],149),(c['L3'],202)],1.),'R':tmap([(c['Ro2'],82),(c['R3'],136),(c['L3'],202)],1.)}
            w1=lambda x:S5(x,x0,c['L1']+2);w2=lambda x:S5(x,*c['w2']);rate=lambda x:(1-w1(x))/dt(ya,x)+w1(x)*((1-w2(x))+w2(x)/dt(yc,x));off=lambda f,g,q:f(q)+(g(q)-f(q))*(1-S5(q,x0,x0+12))
            X=march(x0,lambda x:float(yc(x))>=Wk.L,rate);tc=yc(X);tc=tc-(tc[-1]-Wk.L)*S5(np.arange(len(X)),len(X)-40,len(X)-1);e=S5(X,c['L3']+1,c['L3']+18);Xb=np.minimum(X,B.L//2-1)
            a=samp(Wk,ya(np.minimum(X,c['R2'])),{s:off(yaf[s],ya,np.minimum(X,c['R2'])) for s in full});b=samp(B,Xb,{s:Xb for s in full});cc=xf(samp(Wk,tc,{s:ycf[s](X)*(1-e)+tc*e for s in full}),th);p1,p2=w1(X),w2(X);p2[-1]=1
            CB,yab=vj2(a['P'],b['P'],p1);b=shift(b,CB);CC,yy=vj2(yab,cc['P'],p2);cc=shift(cc,CC);f1={'L':S5(X,c['Lo']+2,c['L1']-4),'R':S5(X,c['Ro']+1,c['R2']-c['ho'][1])};f2={'R':S5(X,c['Ro2']+6,c['R3']-3),'L':S5(X,c['Lo3']+2,c['L3']-3)}
            # the walk goes straight on while the person already turns: from lift-off each foot follows the captured swing and only its starting offset fades
            for s,k0 in (('L',c['Lo']+2),('R',c['Ro']+1)):
                i0=int(np.argmax(X>=k0));g=c['ho'][0]*(1-np.exp(-np.arange(len(X)-i0)/c['ho'][0]));dv=lambda x:(x[i0]-x[i0-1]);o=a[s][i0]-b[s][i0];v=dv(a[s])-dv(b[s]);a[s]=a[s].copy();a[s][i0:]=b[s][i0:]+o+g[:,None]*v;print('  ',s,'desfase al despegar cm',(o*100).round(1))
                for j in LEGS[s]:
                    D=lambda i:a['G'][i,j]@b['G'][i,j].T;D0=D(i0);rv=Ro.from_matrix(D0@D(i0-1).T).as_rotvec();a['G'][i0:,j]=Ro.from_rotvec(rv*g[:,None]).as_matrix()@D0@b['G'][i0:,j]
            q=join(join(a,b,p1,f1),cc,p2,f2);q['P'][:,:2]=yy
            if c.get('wide'):   # hand correction: the first captured step lands a little wider, so the other boot passes clear of it
                i=int(np.argmax(X>=c['L1']));o=unit((q['L'][i]-q['R'][i])*[1,1,0]);ax=Rz(heading(q['G'])[i])@np.array([1.,0,0]);q['L']=q['L']+(ax*np.sign(o@ax)*c['wide'])*(f1['L']*(1-S5(X,c['R2']+6,c['L2']-5)))[:,None]
            G,H,ov=solve(q['G'],q['P'],{s:q[s] for s in full});r1=(Rz(th)@np.array([0,Wk.TV[1],0])+CC)[:2];G,H=air(G,H)
            R,h=root2(q['P'],G,r1,th,vw,vw);save2(nm,G,H,R,h,X=X,Ya=ya(X),Yc=tc,wa=1-p1,wc=p2);k=int(np.argmax((p2>.999)&(f2['L']>.999)));print('  alcance',round(ov,4),'caminata pura desde el cuadro',k,'= Walk',round(float(tc[k]),1))
        else:
            c=SU[nm];B=Clip(W_+c['z']+'.npz');Id=Clip(f'{sys.argv[1]}/Idle.npz');th=c['th'];X=np.arange(c['x'][0],c['x'][1]+1,1.);n=len(X);b=B.at(X);F0={s:Id.A[s][0] for s in full};t=np.arange(n)
            b=shift(b,np.r_[np.mean([F0[s]-b[s][0] for s in full],0)[:2],0]);r1=(np.mean([b[s][-1] for s in full],0)-Rz(th)@np.mean([F0[s] for s in full],0))*[1,1,0];F1={s:Rz(th)@F0[s]+r1 for s in full}
            for s in full:   # the offset to the idle stance leaves in the first swing of each foot and comes back in the last one
                u0=1-S5(X,*c['sw'][s][0]);u1=S5(X,*c['sw'][s][-1]);d0,d1=F0[s]-b[s][0],F1[s]-b[s][-1];print('  ',nm,s,'ajuste inicial cm',(d0*100).round(1),'final',(d1*100).round(1),end=' ');b[s]=b[s]+d0*u0[:,None]+d1*u1[:,None]
                if c.get('mid') and c['mid'][0]==s:   # hand correction: the step in between lands a little farther from the other boot
                    i=int(c['sw'][s][0][1]-c['x'][0]);o=unit((b[s][i]-b[c['mid'][1]][i])*[1,1,0])*c['mid'][2];b[s]=b[s]+o*((1-u0)*(1-u1))[:,None]
                for i in LEGS[s]:
                    g=b['G'][:,i];v=[Ro.from_matrix(Id.G[0,i]@g[0].T).as_rotvec(),Ro.from_matrix(Rz(th)@Id.G[0,i]@g[-1].T).as_rotvec()];print('grados',*[round(float(np.degrees(np.linalg.norm(x))),1) for x in v],end=' ');b['G'][:,i]=Ro.from_rotvec(v[0]*u0[:,None]).as_matrix()@Ro.from_rotvec(v[1]*u1[:,None]).as_matrix()@g
                print()
            a=dict(G=Id.G[np.mod(t,Id.L)],P=Id.P[np.mod(t,Id.L)],**{s:b[s] for s in full});k=np.mod(t-(n-1),Id.L);z=xf(dict(G=Id.G[k],P=Id.P[k]),th,r1);z.update({s:b[s] for s in full})
            for s in full:
                for i in LEGS[s]: a['G'][:,i]=b['G'][:,i];z['G'][:,i]=b['G'][:,i]
            wa=S5(t,0,46);wc=S5(t,n-1-60,n-1);o={s:wa for s in full};q=join(join(a,b,wa,o),z,wc,o);G,H,ov=solve(q['G'],q['P'],{s:q[s] for s in full});G,H=air(G,H);R,h=root2(q['P'],G,r1[:2],th,0,0);save2(nm,G,H,R,h,X=X,Ya=t.astype(float),Yc=k.astype(float),wa=1-wa,wc=wc);print('  alcance',round(ov,4))
