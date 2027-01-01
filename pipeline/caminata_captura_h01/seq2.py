"""walk, speed up, run, slow down, walk  /  run, brake, stand: world-space sequences with the capture each part comes from. seq2.py cmpdir outdir"""
import sys;sys.path.insert(0,'/home/claude/scripts');from compose import *
D,out=sys.argv[1:3];src={k:np.load(W_+f'{k}.npz') for k in('c0702','r0907','j55','j57','id')};c={k:np.load(f'{D}/{k}.npz') for k in('Idle','Walk_To_Run','Run_To_Walk','Run_Stop')};k_=.97
RK=[x for x in src['j55'].files if x.startswith('ref_') and x not in('ref_travel','ref_TV')];RR_=[x for x in src['j55'].files if x.startswith('refR_')];tv=lambda d,a='TV',b='travel':np.array(d[a]) if a in d else np.array([0,-float(d[b]),0])
def build(name,parts):
    G=[];H=[];J={x:[] for x in RK+RR_};lab=[];seg=[];o=np.zeros(3)
    def ref(sn,ix):
        d=src[sn];L=len(d['G'])-1;q=np.floor(ix/L);i=np.clip(np.round(ix-q*L).astype(int),0,L);T=tv(d,'ref_TV','ref_travel')
        for x in RK: J[x].append(d[x][i]*k_+q[:,None]*T*k_)
        for x in RR_: J[x].append(d[x][i])
        lab.extend([sn]*len(ix))
    for p in parts:
        if p[0]=='loop':
            _,nm,d,sn,a,b=p;L=len(d['G'])-1;ix=np.arange(a,b);q=ix//L;G.append(d['G'][ix%L]);H.append(d['H'][ix%L]+((q-a//L)[:,None]*tv(d)+o)[:,None]-[0,d['H'][a%L,0,1] if d is not c['Idle'] else 0,0]);o=o+tv(d)*((b//L)-(a//L))+[0,d['H'][b%L,0,1]-d['H'][a%L,0,1],0] if nm!='quieto' else o;ref(sn,ix.astype(float));seg.append((nm,len(ix)))
        else:
            _,nm,z,(s0,s1,s2)=p;n=len(z['G'])-1;G.append(z['G'][:n]);H.append(z['H'][:n]+o);o=o+np.array(z['TV']);wa=z['wa'][:n];wc=(z['wc'] if 'wc' in z else z['wi'])[:n];ic=z['Yc'][:n] if 'Yc' in z else np.mod(np.arange(n)-n,len(c['Idle']['G'])-1).astype(float);m0=int(np.argmax(wa<.5));m1=int(np.argmax(wc>.5))
            ref(s0,z['Ya'][:m0]+10*(len(src[s0]['G'])-1));ref(s1,z['X'][m0:m1]);ref(s2,ic[m1:]);seg.append((nm,n))
    G=np.concatenate(G);H=np.concatenate(H);n=len(G);hip=H[:,I['Hips']];cam=np.c_[np.zeros(n),gf(hip[:,1],16,mode='nearest'),np.zeros(n)];R={x:np.concatenate(v) for x,v in J.items()};lb=np.array(lab);cut=[0]+[i for i in range(1,n) if lb[i]!=lb[i-1]]+[n];pa=np.zeros((n,3))
    for a,b in zip(cut,cut[1:]):
        dy=np.diff(R['ref_hips'][a:b,1]);bad=np.abs(dy)>.15;fx=np.where(bad,np.interp(np.arange(len(dy)),np.where(~bad)[0],dy[~bad])-dy,0);cf=np.r_[0,np.cumsum(fx)]
        for x in RK: R[x][a:b,1]+=cf
        # a looped capture jumps only by whole strides: keep it continuous inside the block
        m=(a+b)//2;dx=hip[m,1]-R['ref_hips'][m,1];q=-R['ref_hips'][a:b,0].mean()
        for x in RK: R[x][a:b]+=[q,dx,0]
        pa[a:b,1]=gf(R['ref_hips'][a:b,1],16,mode='nearest')
    np.savez(f'{out}/{name}.npz',names=N,G=G,H=H,fps=120.,travel=0.,TV=np.array([0,-1e-9,0]),ref_TV=np.array([0,-1e-9,0]),ref_travel=0.,cam=cam,camA=pa,lab=lb,**R);json.dump(dict(seg=seg,cut=cut,n=n),open(f'{out}/{name}.json','w'))
    ac=np.linalg.norm(np.diff(H,2,axis=0),axis=2)*14400;rc=np.linalg.norm(np.diff(R['ref_hips'],axis=0),axis=1)*120;print(name,n,seg,list(zip(cut,[lab[i] for i in cut[:-1]])),'acel máx',ac.max().round(0),ac.max(1).argmax(),'vel cadera de referencia máx fuera de los cambios',max(rc[i] for i in range(n-1) if i+1 not in cut).round(1))
w,r=src['c0702'],src['r0907'];LW,LR=len(w['G'])-1,len(r['G'])-1
build('sa',[('loop','caminata',w,'c0702',131,LW),('t','pasa a correr',c['Walk_To_Run'],('c0702','j55','r0907')),('loop','carrera',r,'r0907',0,2*LR),('t','baja a caminar',c['Run_To_Walk'],('r0907','j57','c0702')),('loop','caminata',w,'c0702',0,131)])
build('sb',[('loop','carrera',r,'r0907',0,2*LR),('t','frena',c['Run_Stop'],('r0907','j57','id')),('loop','quieto',c['Idle'],'id',0,121)])
