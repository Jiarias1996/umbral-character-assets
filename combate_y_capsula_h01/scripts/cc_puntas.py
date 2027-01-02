"""exact ends of every new clip against the clip it comes from and goes to (up to the place and heading of the Root), and capsule limits. cc_puntas.py"""
import sys,json,glob,os,numpy as np
from scipy.spatial.transform import Rotation as Ro
W='/home/claude/work/K2/';EV={};[EV.update({k:v for k,v in json.load(open(f'/home/claude/work/{d}/eventos.json')).items() if k[0]!='_'}) for d in('P2','KN','CD','CR')]
fn=lambda k:next(p for p in(W+f'loco/{k}.npz',W+f'cap/{k}.npz') if os.path.exists(p));C={}
def end(k,e):
    if (k,e) not in C: z=np.load(fn(k));C[k,e]=(z['G'][e].astype(float),z['H'][e].astype(float))
    return C[k,e]
names=sorted({os.path.basename(f)[:-4] for f in glob.glob(W+'*/*.npz')},key=len,reverse=True);base=lambda s:next((n for n in names if s.startswith(n)),None);R=[]
def cmp(a,b):
    (g,h),(G,H)=a,b;f=lambda g:np.arctan2(g[1][1,0],g[1][0,0]);Z=Ro.from_euler('z',f(g)-f(G)).as_matrix();H=(H-H[1]*[1,1,0])@Z.T;h=h-h[1]*[1,1,0];G=Z@G;return np.linalg.norm((h-H)[1:],axis=1).max()*1000,np.degrees(Ro.from_matrix(np.swapaxes(g[1:],1,2)@G[1:]).magnitude()).max()
for k,v in EV.items():
    lp=v.get('bucle')
    for side,e in(('entra',0),('sale',-1)):
        b=base(v[side])
        if b is None: print('sin base',k,v[side]);continue
        o=(-1 if side=='entra' else 0) if EV.get(b,{}).get('bucle') or b=='Idle' else 0;m,d=cmp(end(k,e),end(b,o));R.append((round(m,3),round(d,3),k,side,b))
R.sort(reverse=True);print(len(R),'uniones; peores',R[:5]);json.dump(R,open(W+'dat/uniones.json','w'))
