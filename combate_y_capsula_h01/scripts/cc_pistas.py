"""face tracks of every capsule clip -> EXC/clips_capsula.json (all Face_* clips + one entry per body clip)"""
import sys;sys.path.insert(0,'/home/claude/scripts')
from cc_mapa import *
base=lambda s:next((b for b in sorted(BASE,key=len,reverse=True) if s.startswith(b) ),None)
def main():
    O=dict(C);r={}
    for d in('CD','CR'):
        e=json.load(open(f'/home/claude/work/{d}/eventos.json'))
        for k,v in e.items():
            if k[0]=='_': continue
            a,b=base(v['entra']),base(v['sale']);lp=bool(v.get('bucle'));L=len(np.load(f'/home/claude/work/K2/cap/{k}.npz')['G'])-1;dur=L/120
            W,E=track(dur,v['cara'],a,b,lp);bd=round(L/2)/60.;m=round(L/2)+1;x=np.linspace(0,len(W)-1,m);i=np.minimum(x.astype(int),len(W)-2);u=(x-i)[:,None];W=W[i]*(1-u)+W[i+1]*u;E=E[i]*(1-u[...,None])+E[i+1]*u[...,None];t=np.round(np.arange(m)/60.,5)   # same keys as the body, also when the clip has an odd number of frames
           
            O[k]=dict(dur=round(bd,4),loop=lp,nota='cara de '+k,tiempos_s=t.tolist(),formas={n:np.round(W[:,i],4).tolist() for i,n in enumerate(FN) if W[:,i].max()>1e-4},ojos={s:np.round(E[:,q],3).tolist() for q,s in enumerate('LR')});r[k]=(a,b,round(float(np.abs(np.diff(W,axis=0)).max()),3))
    json.dump(dict(fps=60,formas=FN,clips=O),open('/home/claude/work/EXC/clips_capsula.json','w'),separators=(',',':'));print(len(r),'pistas; salto maximo por cuadro',sorted(((v[2],k) for k,v in r.items()),reverse=True)[:4],[k for k,v in r.items() if not v[0] or not v[1]])
main()
