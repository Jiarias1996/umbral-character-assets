import sys;sys.path.insert(0,'/home/claude/scripts')
from src import *;from contacts import smooth
from multiprocessing import Pool
def go(i):
    S=Src(f'/home/claude/mocap/cmu/{i}.bvh',heading=np.array([0,-1,0.]));smooth(S,10);J=S.J;o=[];L=480
    v={k:np.linalg.norm(np.gradient(J[k],axis=0),axis=1)*120 for k in('Lft','Rft','Lhand','Rhand','hips')}
    for a in range(20,S.n-L,40):
        q=slice(a,a+L);l=unit(((J['Lth']-J['Rth'])[q].mean(0))*[1,1,0]);fw=np.array([l[1],-l[0],0]);st=(J['Lft']-J['Rft'])[q].mean(0);gh=min((J[s+'hand']-J['neck'])[q,2].mean() for s in'LR')
        if gh<-.25: continue
        o.append((v['Lft'][q].mean()+v['Rft'][q].mean()+.4*(v['Lhand'][q].max()+v['Rhand'][q].max()),f"{i} {a} pies v{v['Lft'][q].mean():.2f}/{v['Rft'][q].mean():.2f} manos max {v['Lhand'][q].max():.1f}/{v['Rhand'][q].max():.1f} cadera {v['hips'][q].mean():.2f} adelante {st@fw:.2f} lado {st@l:.2f} dist {np.linalg.norm(st[:2]):.2f} mano-cuello {gh:.2f}"))
    return sorted(o)[:3]
if __name__=='__main__':
    with Pool(2) as P:
        for o in P.imap(go,sys.argv[1:]): print('\n'.join(x for _,x in o))
