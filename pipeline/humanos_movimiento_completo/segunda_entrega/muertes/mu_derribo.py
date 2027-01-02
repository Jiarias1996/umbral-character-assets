"""MUN=NN mu_derribo.py [Back Front] [n]: Knockdown_* of each person; several seeds, the one that lands closest to his own way of lying"""
from mu_caida import *
from mu_entrega import pin0,guarda,levanta
# start, hand-over frame, push N s (75 kg), direction, knees, arms look for the floor
K={'01':dict(B=('Hit_Front',(8,16),52,180),F=('Hit_Back',(12,22),42,0)),
'02':dict(B=('Hit_Front__C',(10,20),58,174),F=('Hit_Back__b',(34,44),16,0)),
'03':dict(B=('Hit_Front__b',(24,36),44,186),F=('Hit_Back',(20,30),38,-8)),
'04':dict(B=('Hit_Front',(20,30),46,176),F=('Hit_Back',(8,14),44,4)),
'05':dict(B=('Stagger_Back',(54,66),30,180),F=('Hit_Back',(22,32),36,0)),
'06':dict(B=('Stagger_Back',(98,112),34,184),F=('Hit_Back',(26,38),40,0)),
'07':dict(B=('Hit_Front__b',(14,22),56,180),F=('Hit_Back__b',(28,38),18,6)),
'08':dict(B=('Hit_Front',(4,8),82,180),F=('Hit_Back__b',(44,58),22,0)),
'09':dict(B=('Hit_Front__C',(24,34),40,184),F=('Hit_Back',(14,24),40,8)),
'10':dict(B=('Stagger_Back__B',(44,60),32,176),F=('Hit_Back',(6,12),50,0)),
'11':dict(B=('Stagger_Back__B',(22,34),44,188),F=('Hit_Back__b',(48,62),18,-6)),
'12':dict(B=('Hit_Front',(6,10),70,178),F=('Hit_Back',(16,26),38,0)),
'13':dict(B=('Hit_Front__C',(4,10),62,190),F=('Hit_Back__b',(24,34),20,0)),
'14':dict(B=('Stagger_Back',(30,42),44,172),F=('Hit_Back__b',(38,50),24,4))}
IDb_=clip('Idle')
def hacer(fr,n):
    nm,T,J,ya=K[MUN][fr[0]];best=[]
    from mu_valida import clava
    for sd in range(n*3):
        off=(0,-26,26)[sd//n];ya_=ya+off;g=np.random.default_rng(300+sd);T0=int(g.integers(*T))
        imp=(lambda q:[blow(q,J*U(q,.9,1.12),ya_,up=J*.12),blow(q,J*.3,ya_,'Hips')]) if fr=='Back' else (lambda q:[blow(q,J*U(q,.85,1.15),ya_)])
        r=caida(fr,nm,T0,imp,k=U(g,.07,.2),kd=U(g,.0,.14),fl=U(g,26,42) if fr=='Back' else U(g,2,14),giro=U(g,-14,14),sd=sd,wake=U(g,.8,.95) if fr=='Back' else U(g,.95,1.15),dur=2.4)
        if r is None: continue
        s=abs(r['yaw'])/15+r['res']/12+r['pm']/9+r['pose']/120;best.append((s,sd,r))
    best.sort(key=lambda x:x[0]);out=None
    for s,sd,r in best[:4]:
        L,p,n_=cierra(r,fr,tb=.55);L,p=pin0(L,p,IDb_[0][0],IDb_[1][0,1]);g=helpers(GLO(L),L);g,p,ap=apoya(g,p,rounds=3);fr_,zz,ix=piso_(g,FK(g,p,p*0),2);z=np.maximum(-zz.min(1)-.006,0);l=gf(maximum_filter1d(np.interp(np.arange(n_),fr_,z),7),3.);e=np.minimum(1,np.minimum(np.arange(n_)/6,np.arange(n_)[::-1]/10));p[:,2]+=l*e;hq=FK(g,p,p*0);cv=max([0]+[v for f in range(r['sp']['T0']+60,n_,22) for v in clava(g,hq,f).values()]);q=(max(ap.values())/25+l.max()*40+cv/20,s);
        if out is None or sum(q)<out[0]: out=(sum(q),sd,r,g,p,ap,l.max(),cv)
    _,sd,r,g,p,ap,lm,cv=out;o0=IDb_[1][0,1]*[1,1,0];o1=r['Hd'][1]*[1,1,0]-r['Hd'][0]*[1,1,0];root=rootp(p,o0,o1);L=LOC(g);L[-1]=LOC(r['Gd'][None])[0];g=GLO(L);g[:,0]=RR[0];p[-1]=root[-1]+r['Hd'][1]-r['Hd'][0];h=FK(g,p,root);np.savez(f'{O}H/{MUN}/cmp/Knockdown_{fr}.npz',names=N,G=g.astype(np.float32),H=h,fps=120.,travel=float(-(root[-1]-root[0])[1]),TV=root[-1]-root[0]);m=medir(g,h);c=hito(h,r['sp']['T0'])
    sal=np.linalg.norm(h[-1]-h[-2],axis=1).max()*1000
    print(MUN,fr,nm,'sd',sd,'n',len(g),'giro',round(float(r['yaw']),1),'pose',round(float(r['pm']),1),round(float(r['pose'])),'hunde',m['hunde'],m['donde'],'apoya',ap,'lift',round(float(lm*1000),1),'cadera/cabeza',c,'clava',cv,'ultimo paso mm',round(float(sal),2),flush=True)
if __name__=='__main__':
    for fr in(sys.argv[1].split(',') if len(sys.argv)>1 else('Back','Front')): hacer(fr,int(sys.argv[2]) if len(sys.argv)>2 else 10)
