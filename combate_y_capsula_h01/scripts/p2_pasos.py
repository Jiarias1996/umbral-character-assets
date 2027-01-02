"""steps with the guard up: p2_pasos.py take...  windows where the hips start and stop still, travel 20 to 70 cm, hands up"""
import sys;sys.path.insert(0,'/home/claude/scripts')
from src import *;from contacts import smooth
from multiprocessing import Pool
def go(i):
    S=Src(f'/home/claude/mocap/cmu/{i}.bvh',heading=np.array([0,-1,0.]));smooth(S,8);J=S.J;o=[];hp=J['hips'];v=np.linalg.norm(np.gradient(hp,axis=0)[:,:2],axis=1)*120
    for a in range(5,S.n-100,6):
        if v[a]>.18: continue
        for L in range(36,110,6):
            b=a+L
            if b>=S.n or v[b]>.2 : continue
            l=unit(((J['Lth']-J['Rth'])[a])*[1,1,0]);fw=np.array([l[1],-l[0],0]);l1=unit(((J['Lth']-J['Rth'])[b])*[1,1,0]);tu=np.degrees(np.arctan2(l[0]*l1[1]-l[1]*l1[0],l@l1));d=hp[b]-hp[a];x,y=d@l,d@fw;D=np.hypot(x,y)
            if not .2<D<.75 or abs(tu)>22: continue
            s0=(J['Lft']-J['Rft'])[a];s1=(J['Lft']-J['Rft'])[b];ds=np.hypot((s1-s0)@fw,(s1-s0)@l)
            gh=min((J[s+'hand']-J['neck'])[a:b,2].max() for s in'LR');gl=min((J[s+'hand']-J['neck'])[a:b,2].min() for s in'LR')
            if gl<-.45 or hp[a:b,2].min()<.6: continue
            th=np.degrees(np.arctan2(x,y));mf=max(J['Lft'][a:b,2].max()-J['Lft'][a,2],J['Rft'][a:b,2].max()-J['Rft'][a,2]);ex=max((np.linalg.norm(J[s+'hand']-J[s+'ua'],axis=1)[a:b]).max() for s in'LR')
            o.append((ds*1.5+abs(tu)/60+max(0,ex-.45)*2+max(0,-.2-gl),f"{i} {a}-{b} rumbo {th:.0f} (izq+) dist {D:.2f} gira {tu:.0f} pies cambian {ds:.2f} adelante {s0@fw:.2f}>{s1@fw:.2f} ancho {s0@l:.2f} mano-cuello min {gl:.2f} brazo max {ex:.2f} pie alto {mf:.2f} vmax {v[a:b].max():.1f}",round(th/90)%4))
    r=[];cnt={}
    for s,t,q in sorted(o): 
        if cnt.get(q,0)<4: r.append((s,q,t));cnt[q]=cnt.get(q,0)+1
    return r
if __name__=='__main__':
    R=[]
    with Pool(2) as P:
        for o in P.imap(go,sys.argv[1:]): R+=o
    for q,n in enumerate(('adelante','izquierda','atras','derecha')): print('##',n);[print(round(s,2),t) for s,k,t in sorted(R) if k==q][:0];print('\n'.join(f'{s:.2f} {t}' for s,k,t in sorted(R) if k==q)[:3600])
