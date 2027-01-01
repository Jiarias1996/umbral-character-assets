"""turning sequences in world space, with the capture each part comes from. seq4.py cmpdir outdir"""
import sys;sys.path.insert(0,'/home/claude/scripts');from turns180 import *
D,out=sys.argv[1:3];src={k:np.load(W_+f'{k}.npz') for k in('c0702','id','u1l','u1r','v4l','v4r')};c={k:np.load(f'{D}/{k}.npz') for k in['Idle']+list(SU)+list(WU)};k_=.97
RK=[x for x in src['v4l'].files if x.startswith('ref_') and x not in('ref_travel','ref_TV')];RR_=[x for x in src['v4l'].files if x.startswith('refR_')];tv=lambda d,a='TV',b='travel':np.array(d[a]) if a in d else np.array([0,-float(d[b]),0])
def build(name,parts):
    G=[];H=[];J={x:[] for x in RK+RR_};lab=[];seg=[];o=np.zeros(3);acc=0.
    def ref(sn,ix,th):
        d=src[sn];L=len(d['G'])-1;q=np.floor(ix/L);i=np.clip(np.round(ix-q*L).astype(int),0,L);T=tv(d,'ref_TV','ref_travel');M=Rz(th)
        for x in RK: J[x].append((d[x][i]*k_+q[:,None]*T*k_)@M.T)
        for x in RR_: J[x].append(M@d[x][i])
        lab.extend([sn]*len(ix))
    for p in parts:
        M=Rz(acc)
        if p[0]=='loop':
            _,nm,d,sn,a,b=p;L=len(d['G'])-1;ix=np.arange(a,b);q=ix//L-a//L;off=d['H'][a%L,0]*(0 if sn=='id' else 1);h=d['H'][ix%L]+(q[:,None]*(tv(d) if sn!='id' else 0))[:,None]-off;G.append(M@d['G'][ix%L]);H.append(h@M.T+o)
            if sn!='id': o=o+M@(tv(d)*(b//L-a//L)+d['H'][b%L,0]-off)
            ref(sn,ix.astype(float),acc);seg.append((nm,len(ix)))
        else:
            _,nm,z,(s0,s1,s2)=p;n=len(z['G'])-1;th=float(z['turn']);G.append(M@z['G'][:n]);H.append(z['H'][:n]@M.T+o);wa=z['wa'][:n];wc=z['wc'][:n];m0=int(np.argmax(wa<.5));m1=int(np.argmax(wc>.5));ref(s0,z['Ya'][:m0],acc);ref(s1,z['X'][m0:m1],acc);ref(s2,z['Yc'][m1:n],acc+th);o=o+M@np.array(z['TV']);acc+=th;seg.append((nm,n))
    G=np.concatenate(G);H=np.concatenate(H);n=len(G);hip=H[:,I['Hips']];cam=np.c_[gf(hip[:,:2],16,axis=0,mode='nearest'),np.zeros(n)];R={x:np.concatenate(v) for x,v in J.items()};lb=np.array(lab);cut=[0]+[i for i in range(1,n) if lb[i]!=lb[i-1]]+[n];pa=np.zeros((n,3))
    for a,b in zip(cut,cut[1:]):
        d_=np.diff(R['ref_hips'][a:b,:2],axis=0);bad=np.linalg.norm(d_,axis=1)>.12;cf=np.zeros((b-a,2))
        if bad.any():
            g=np.where(~bad)[0];fx=np.stack([np.where(bad,np.interp(np.arange(len(d_)),g,d_[g,j])-d_[:,j],0) for j in(0,1)],1);cf=np.r_[np.zeros((1,2)),np.cumsum(fx,0)]
        for x in RK: R[x][a:b,:2]+=cf
        m=(a+b)//2;dx=hip[m,:2]-R['ref_hips'][m,:2]
        for x in RK: R[x][a:b,:2]+=dx
        pa[a:b,:2]=gf(R['ref_hips'][a:b,:2],16,axis=0,mode='nearest')
    np.savez(f'{out}/{name}.npz',names=N,G=G,H=H,fps=120.,travel=0.,TV=np.array([0,-1e-9,0]),ref_TV=np.array([0,-1e-9,0]),ref_travel=0.,cam=cam,camA=pa,lab=lb,**R);json.dump(dict(seg=seg,cut=cut,n=n),open(f'{out}/{name}.json','w'))
    ac=np.linalg.norm(np.diff(H[:,1:],2,axis=0),axis=2)*14400;rc=np.linalg.norm(np.diff(R['ref_hips'],axis=0),axis=1)*120;print(name,n,seg,list(zip(cut,[lab[i] for i in cut[:-1]])),'acel máx',ac.max().round(0),ac.max(1).argmax(),'cadera ref máx',max(rc[i] for i in range(n-1) if i+1 not in cut).round(1),'recorrido',hip[::100,:2].round(1).tolist())
w=src['c0702'];LW=len(w['G'])-1;id_=c['Idle'];LI=len(id_['G'])-1
build('ua',[('loop','quieto',id_,'id',LI-50,LI),('t','media vuelta a la izquierda',c['Turn_Left_180'],('id','u1l','id')),('t','media vuelta a la derecha',c['Turn_Right_180'],('id','u1r','id')),('loop','quieto',id_,'id',0,50)])
build('ub',[('loop','camina',w,'c0702',LW-100,LW),('t','media vuelta a la izquierda',c['Walk_Turn_Left_180'],('c0702','v4l','c0702')),('t','media vuelta a la derecha',c['Walk_Turn_Right_180'],('c0702','v4r','c0702'))])
