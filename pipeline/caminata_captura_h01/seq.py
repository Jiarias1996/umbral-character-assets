"""idle + start + walk + stop + idle in world space, with the capture each part comes from. seq.py cmpdir out.npz"""
import sys;sys.path.insert(0,'/home/claude/scripts');from compose import *
D,out=sys.argv[1:3];c={k:np.load(f'{D}/{k}.npz') for k in('Idle','Walk_Start','Walk_Stop')};src={k:np.load(W_+f'{k}.npz') for k in('ss','c0702','id')}
nI=c['Idle']['G'].shape[0]-1;K=180;E=120;parts=[];o=np.zeros(3);k=.97
RK=[x for x in src['ss'].files if x.startswith('ref_') and x not in('ref_travel','ref_TV')];RRk=[x for x in src['ss'].files if x.startswith('refR_')]
G=[];H=[];J={x:[] for x in RK+RRk};lab=[];seg=[]
def add(name,g,h,sname,ix):
    global o
    """ix: frame index in the source clip for every frame (array, fractional allowed)"""
    d=src[sname];n=len(g);G.append(g);H.append(h);L=len(d['G'])-1;TVr=(np.array(d['ref_TV']) if 'ref_TV' in d else np.array([0,-float(d['ref_travel']),0]))
    q=np.floor(ix/L);i=np.clip(np.round(ix-q*L).astype(int),0,L)
    for x in RK: J[x].append(d[x][i]*k+(q[:,None]*TVr)*k)
    for x in RRk: J[x].append(d[x][i])
    lab.extend([sname]*n);seg.append((name,n))
add('quieto',c['Idle']['G'][nI-K:nI],c['Idle']['H'][nI-K:nI],'id',np.arange(nI-K,nI,1.))
o=np.zeros(3)
def two(name,z,inv):   # start / stop: which capture leads
    global o
    w=z['w'];n=len(z['G'])-1;lead=w>.5;h=z['H']+o
    if name=='arranque': m=int(np.argmax(lead));add(name,z['G'][:m],h[:m],'ss',z['X'][:m]);add(name,z['G'][m:n],h[m:n],'c0702',z['Y'][m:n])
    else: m=int(np.argmax(~lead));add(name,z['G'][:m],h[:m],'c0702',z['Y'][:m]+2*(len(src['c0702']['G'])-1));add(name,z['G'][m:n],h[m:n],'ss',z['X'][m:n])
    o=o+np.array(z['TV'])
two('arranque',c['Walk_Start'],0)
w=np.load(W_+'c0702.npz');wT=np.array([0,-float(w['travel']),0]);add('caminata',w['G'][:-1],w['H'][:-1]+o,'c0702',np.arange(len(w['G'])-1.)+len(w['G'])-1);o=o+wT
two('frenada',c['Walk_Stop'],0)
add('quieto',c['Idle']['G'][:E+1],c['Idle']['H'][:E+1]+o,'id',np.arange(E+1.))
G=np.concatenate(G);H=np.concatenate(H);n=len(G);hip=H[:,I['Hips']];cam=np.c_[np.zeros(n),gf(hip[:,1],20,mode='nearest'),np.zeros(n)]
R={x:np.concatenate(v) for x,v in J.items()}
# place every capture block so that its pelvis sits where the character's is at the middle of the block
lab=np.array(lab);cut=[0]+[i for i in range(1,n) if lab[i]!=lab[i-1]]+[n];pa=np.zeros((n,3))
for a,b in zip(cut,cut[1:]):
    m=(a+b)//2;dx=hip[m,1]-R['ref_hips'][m,1];q=-R['ref_hips'][a:b,0].mean()
    for x in RK: R[x][a:b]+=[q,dx,0]
    pa[a:b,1]=gf(R['ref_hips'][a:b,1],20,mode='nearest')
np.savez(out,names=N,G=G,H=H,fps=120.,travel=0.,TV=np.array([0,-1e-9,0]),ref_TV=np.array([0,-1e-9,0]),ref_travel=0.,cam=cam,camA=pa,lab=lab,**R)
json.dump(dict(seg=seg,cut=cut,n=n),open(out.replace('.npz','.json'),'w'));print(seg,cut,n,abs(np.diff(H,2,axis=0)).max()*1000)
