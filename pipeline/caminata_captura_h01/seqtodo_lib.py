"""library: chains of clips for the videos (from seqtodo.py), walking back, acting while moving and the fast exits. seqtodo.py outdir"""
import sys;sys.path.insert(0,'/home/claude/scripts');_o='';import seqarm as Q;from arma import *
D='/home/claude/work/N/'
def setup(o): global _o;_o=o;Q._o=o;os.makedirs(o,exist_ok=True)
def chain(parts):
    G=[];H=[];S=[];lab=[];ob=[];oR=[];oP=[];o=np.zeros(3);acc=0.
    for p in parts:
        nm,tx=p[:2];f='/home/claude/work/M/cmp/'+nm+'.npz';f=f if os.path.exists(f) else D+'arm/'+nm+'.npz';d=np.load(f);g,h=d['G'],d['H'];n=len(g)-1;a,b=p[2] if len(p)>2 else(0,n);M=E('z',acc);r=h[a,0]*[1,1,0]
        G.append(M@g[a:b]);H.append((h[a:b]-r)@M.T+o);S.append(d['slide'][a:b] if 'slide' in d.files else np.zeros(b-a));lab+=[tx]*(b-a)
        if 'objV' in d.files: ob+=[str(d['obj']) if v else '' for v in d['objV'][a:b]];oR.append(M@d['objR'][a:b]);oP.append((d['objP'][a:b]-r)@M.T+o)
        else: ob+=['']*(b-a);oR.append(np.tile(np.eye(3),(b-a,1,1)));oP.append(np.zeros((b-a,3)))
        o=o+M@((h[b,0]-h[a,0])*[1,1,0])
        if b==n and 'yaw' in d.files: acc+=float(d['yaw'][-1]-d['yaw'][0])
    return np.concatenate(G),np.concatenate(H),np.concatenate(S),lab,dict(obj=np.array(ob),objR=np.concatenate(oR),objP=np.concatenate(oP))
def w(nm,parts,ref=None):
    G,H,s,l,x=chain(parts);Q.write(nm,G,H,s,l,ref);d=dict(np.load(f'{_o}/{nm}.npz'));d.update(x);np.savez(f'{_o}/{nm}.npz',**d);v=np.linalg.norm(np.diff(H[:,I['Hips']],axis=0),axis=1);print('  salto max mm',round(v.max()*1000,1),'en',int(v.argmax()))
