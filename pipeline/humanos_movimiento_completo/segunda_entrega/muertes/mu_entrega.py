"""MUN=NN mu_entrega.py [tipo ...]  -> H/NN/cmp/Death_*.npz of the chosen seeds, exact first frame, measurements"""
from mu_hoja import *
O='/home/claude/work/V2/muertes/';E=json.load(open(O+'cand/eleccion.json'));os.makedirs(f'{O}H/{MUN}/cmp',exist_ok=True);IDb=clip('Idle')
def pin0(L,P,G0,P0,k=14):
    """exact first frame: what is missing fades in k frames"""
    w=smooth5(1-np.arange(len(L))/k);d=Ro.from_matrix(tr(L[0])@LOC(G0[None])[0]).as_rotvec();L=L@Ro.from_rotvec((w[:,None,None]*d[None]).reshape(-1,3)).as_matrix().reshape(L.shape);return L,P+w[:,None]*(P0-P[0])
def levanta(g,p,tol=.006):
    """what still goes through the floor on the real mesh: the whole body is lifted, smoothly"""
    fr,zz,ix=piso_(g,FK(g,p,p*0),2);z=np.maximum(-zz.min(1)-tol,0);l=np.interp(np.arange(len(g)),fr,z);l=gf(maximum_filter1d(l,7),3.);l[0]=0;q=p.copy();q[:,2]+=l*np.minimum(1,np.arange(len(g))/6);return q,l.max()
def guarda(nm,g,p,**x):
    o0=IDb[1][0,1]*[1,1,0]-IDb[1][0,0]*[1,1,0];root=rootp(p,o0,o0);g=g.copy();g[:,0]=RR[0];h=FK(g,p,root);np.savez(f'{O}H/{MUN}/cmp/{nm}.npz',names=N,G=g.astype(np.float32),H=h,fps=120.,travel=float(-(root[-1]-root[0])[1]),TV=root[-1]-root[0],**x);return h
if __name__=='__main__':
    R=json.load(open(O+f'cand/med_{MUN}.json')) if os.path.exists(O+f'cand/med_{MUN}.json') else {}
    for t in sys.argv[1:] or A[MUN]:
        if f'{MUN}_{t}' not in E: print('falta',MUN,t);continue
        g,p,sp,ts=rehacer(t,E[f'{MUN}_{t}']);g=fing(g,sp['T0']);L=LOC(g);L,p=pin0(L,p,IDb[0][0],IDb[1][0,1]);g=helpers(GLO(L),L);g,p,ap=apoya(g,p,ends=(1,0));p,lv=levanta(g,p);h=guarda('Death_'+t,g,p);m=medir(g,h);cad,cab=hito(h,sp['T0']);m.update(sube_mm=round(float(lv)*1000,1),apoya=ap,n=len(g),T0=int(sp['T0']),cadera=cad,cabeza=cab,quieto=int(ts),semilla=E[f'{MUN}_{t}'],estilo=A[MUN][t][0]);R[t]=m;print(MUN,t,m,flush=True)
    json.dump(R,open(O+f'cand/med_{MUN}.json','w'))
