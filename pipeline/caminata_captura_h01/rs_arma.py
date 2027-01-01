"""armed versions of the fast exits, same method and settings as arma.py (armas.json); the loops are entered and left at any step.
W_ must hold rig.npz, armas.json, the loop sources and cmp/ with every clip.   rs_arma.py outdir [filter]"""
import sys,os,json;_v=sys.argv[1:];sys.argv=['x'];sys.path.insert(0,'/home/claude/scripts');import arma;from arma import *
_load=arma.load
class Roll(dict):
    files=property(lambda s:list(s))
def load(n):
    if '@' not in n: return _load(n)
    b,f=n.split('@');f=int(f);d=_load(b);L=len(d['G'])-1;TV=np.array(d['TV']) if 'TV' in d.files else np.array([0,-float(d['travel']),0]);k=np.arange(f,f+L+1);return Roll(G=d['G'][k%L],H=d['H'][k%L]+(k//L)[:,None,None]*TV-TV*f/L,TV=TV,travel=d['travel'],fps=d['fps'])
arma.load=load;W={'L1':60,'R2':126,'L2':192};w_=lambda f:f'Walk@{f}' if f else 'Walk';ru=lambda f:f'Run@{f}' if f else 'Run';NEW=[]
for a in(w_(60),w_(126),w_(192),ru(46)): CY.add(a)
def add(n,a,b): ENDS[n]=(a,b);NEW.append(n)
for t,f in W.items():
    for s in('Left','Right'):
        for g in('90','180'): add(f'Walk_Turn_{s}_{g}_{t}',w_(f),w_(f))
    add('Walk_To_Run_'+t,w_(f),ru(46 if t[0]=='L' else 0));RUNW['Walk_To_Run_'+t]=RUNW['Walk_To_Run']
for t,f in{**W,'R1':0}.items(): add('Walk_Stop_Quick_'+t,w_(f),'Idle')
add('Walk_Start_Quick','Idle',w_(192));add('Run_To_Walk_L1',ru(46),w_(60));RUNW['Run_To_Walk_L1']=RUNW['Run_To_Walk'];add('Run_Stop_L1',ru(46),'Idle');RUNW['Run_Stop_L1']=RUNW['Run_Stop'];add('Run_Start','Idle','Run');RUNW['Run_Start']=RUNW['Walk_To_Run']
for t,f in(('R1',0),('L1',46)): add('Run_Stop_Quick_'+t,ru(f),'Idle');RUNW['Run_Stop_Quick_'+t]=RUNW['Run_Stop']
if __name__=='__main__':
    out=_v[0];flt=_v[1].split(',') if len(_v)>1 else None;os.makedirs(out,exist_ok=True)
    for w in('Pistol_Low','Pistol_Aim','Shotgun_Low','Shotgun_Aim'):
        for n in NEW:
            k=f'{w}_{n}'
            if (w.endswith('Aim') and n in RUNW) or (flt and k not in flt): continue
            b,G,H,i=variant(n,w);save(f'{out}/{k}.npz',b,G,H);print(k,b.L-1,{a:(round(v,2) if isinstance(v,float) else v) for a,v in i.items()},flush=True)
