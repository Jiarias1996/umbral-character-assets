"""joins between armed clips and smoothness of each one against its unarmed source. armjoin.py"""
import sys;sys.path.insert(0,'/home/claude/scripts');from arma import *;from arma_actions import ACT
import os;D=os.environ.get('ARMD','/home/claude/work/arm/');L={};ang=lambda A,B:np.degrees(Ro.from_matrix((tr(A)@B).reshape(-1,3,3)).magnitude())
def g(k):
    if k not in L: d=np.load(D+k+'.npz');L[k]=(d['G'],d['H'],float(d['yaw'][-1]-d['yaw'][0]) if 'yaw' in d.files else 0.,np.asarray(d['TV']) if 'TV' in d.files else 0)
    return L[k]
def end(k): G,H,y,_=g(k);Z=E('z',-y);h=H[-1]-H[-1,0];return Z@G[-1],(h@Z.T)+[0,0,0]
def beg(k): G,H,*_=g(k);return G[0],H[0]-H[0,0]
W=[];sk=[i for i,n in enumerate(N) if n!='Root']
def j(a,b): (A,p),(B,q)=end(a),beg(b);W.append((float(np.abs(p-q).max()*1000),float(ang(A[sk],B[sk]).max()),a,b))
for w in('Pistol_Low','Pistol_Aim','Shotgun_Low','Shotgun_Aim'):
    for n in ALL:
        if w.endswith('Aim') and n in NOAIM: continue
        if n in CY: j(f'{w}_{n}',f'{w}_{n}')
        else: a,b=ENDS[n];j(f'{w}_{a}',f'{w}_{n}');j(f'{w}_{n}',f'{w}_{b}')
for k in ACT:
    w=k.split('_')[0];lo,ai=w+'_Low_Idle',w+'_Aim_Idle';a,b=(lo,ai) if 'Raise' in k else (ai,lo) if 'Lower' in k else (ai,ai);j(a,k);j(k,b)
print(len(W),'empalmes; peor posicion y giro:',*sorted(W,reverse=True)[:3],max(W,key=lambda x:x[1]),sep='\n')
def acc(k,names): G=g(k)[0];d=ang(G[:-1],G[1:]).reshape(len(G)-1,-1);a=np.abs(np.diff(d,axis=0))*120*120;q=[I[x] for x in names];i=np.unravel_index(a[:,q].argmax(),(len(a),len(q)));v=d[:,q]*120;return a[:,q].max(),i[0],names[i[1]],v.max()
B=['UpperChest','Head','LeftUpperArm','LeftLowerArm','LeftHand','RightUpperArm','RightLowerArm','RightHand']
for k in sorted(f[:-4] for f in os.listdir(D)):
    a,f,n,v=acc(k,B);b='_'.join(k.split('_')[2:]);r=ang(*(lambda G:(G[:-1],G[1:]))(load(b)['G'])).reshape(-1,len(N)) if b in ALL else None;ab=0 if r is None else (np.abs(np.diff(r,axis=0))*14400)[:,[I[x] for x in B]].max();print(f'{k:36s} acel {a:8.0f} gr/s2 en {f:3d} {n:14s} vel max {v:5.0f} gr/s  fuente sin arma {ab:.0f}') if a>max(6000,1.15*ab) or k in ACT else 0
