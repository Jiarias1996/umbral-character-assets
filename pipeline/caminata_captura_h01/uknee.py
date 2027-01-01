"""knee, pelvis height and feet of adapted takes against the capture. uknee.py take:a:b ..."""
import sys;sys.path.insert(0,'/home/claude/scripts')
from src import *
for q in sys.argv[1:]:
    k,a,b=q.split(':');a,b=int(a),int(b);d=np.load(f'/home/claude/work/{k}.npz');N=[str(x) for x in d['names']];H=lambda n:d['H'][a:b,N.index(n)];s=lambda n:d['src_'+n][a:b];o=k
    for e,F in(('L','Left'),('R','Right')):
        x=ang(s(e+'sh')-s(e+'th'),s(e+'ft')-s(e+'sh'));y=ang(H(F+'LowerLeg')-H(F+'UpperLeg'),H(F+'Foot')-H(F+'LowerLeg'));o+=f' | {e} dif {np.abs(y-x).mean():.1f} sesgo {(y-x).mean():+.1f} max {np.abs(y-x).max():.0f}@{np.abs(y-x).argmax()+a} src {x.min():.0f}-{x.max():.0f} pers {y.min():.0f}-{y.max():.0f}'
    print(o,'| cadera z',H('Hips')[:,2].min().round(3),H('Hips')[:,2].max().round(3),'src',(s('hips')[:,2]*.9).min().round(3) if 0 else s('hips')[:,2].min().round(3),s('hips')[:,2].max().round(3))
