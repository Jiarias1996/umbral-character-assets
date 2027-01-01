"""arma.py with the backward clips added (Walk_Back, Walk_Back_Start, Walk_Back_Stop).   bk_arma.py outdir [clip,clip]"""
import sys,os;os.environ.setdefault('W_','/home/claude/work/P/');sys.path.insert(0,'/home/claude/scripts')
import arma;from arma import *
BKC='/home/claude/work/BK/cmp/';NEW=['Walk_Back','Walk_Back_Start','Walk_Back_Stop'];arma.CY.add('Walk_Back');arma.ENDS.update(Walk_Back_Start=('Idle','Walk_Back'),Walk_Back_Stop=('Walk_Back','Idle'))
_l=arma.load;arma.load=lambda n:np.load(f'{BKC}{n}.npz') if n in NEW else _l(n)
arma.cfg.update(json.load(open('/home/claude/work/BK/armas_extra.json')) if os.path.exists('/home/claude/work/BK/armas_extra.json') else {})
if __name__=='__main__':
    out=sys.argv[1];flt=sys.argv[2].split(',') if len(sys.argv)>2 else None;os.makedirs(out,exist_ok=True)
    for w in('Pistol_Low','Pistol_Aim','Shotgun_Low','Shotgun_Aim'):
        for n in NEW:
            k=f'{w}_{n}'
            if flt and k not in flt: continue
            b,G,H,i=variant(n,w);save(f'{out}/{k}.npz',b,G,H);print(k,b.L-1,{a:(round(v,2) if isinstance(v,float) else v) for a,v in i.items()},flush=True)
