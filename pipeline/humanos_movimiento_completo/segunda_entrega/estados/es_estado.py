"""estados con entrada, bucle y salida: todo de la misma toma siempre que se puede, uniones exactas.  es_estado.py NOMBRE,..|todos  [NN,..]
Cada estado: clip=(Enter,Idle,Exit), variante -> enter: tramos, loop:(toma,a,b,x,rate), sale: cuadro del bucle donde se corta, exit: tramos"""
import sys,os,json;sys.path.insert(0,'/home/claude/work/V2/estados/scr');sys.path.insert(0,'/home/claude/scripts')
from es_todo import *
from es_gestos import une,NE
MI=('Scared_Enter','Scared_Idle','Scared_Exit');AL=('Idle_Alert_Enter','Idle_Alert','Idle_Alert_Exit');CW=('Cower_Enter','Cower_Idle','Cower_Exit')
S0=dict(lim=(.10,.06))
ES=dict(
 abrazo=dict(c=MI,t='79_68',ref=(0,90),k=dict(hz=12,lim=(.1,.06)),en=(84,271),lo=(271,900,45,1.),sa=300,ex=(996,1178),ct='Rt Lt',resp=(2.1,1.7),e=(45,60),nn=('03','09-','12')),
 mira=dict(c=MI,t='79_73',ref=(0,30),k=dict(hz=10,lim=(.1,.06)),en=(30,136),lo=(136,640,45,1.),sa=240,ex=(640,800),ct='Rt Lt',resp=(1.9,1.5),e=(40,60),nn=('01','05-','08','14-')),
 tapa=dict(c=MI,t='79_72',ref=(0,40),k=dict(hz=11,lim=(.1,.06)),en=(20,160),lo=(160,760,50,1.),sa=430,X=50,ex=(800,950),ct='Rc@12 Lc@12',sube=(.03,-.03,.085),resp=(1.8,1.7),e=(36,34),nn=('04','13-')),
 adelante=dict(c=MI,t='23_10',ref=(0,20),k=dict(hz=10,lim=(.08,.06)),en=(20,130),lo=(130,440,40,.68),sa=200,ex=(440,515),exr=.75,ct='',resp=(2.0,1.6),e=(36,60),nn=('02','07-','11')),
 firme=dict(c=MI,t='77_03',ref=(0,40),k=dict(hz=10,lim=(.08,.05)),en=(70,240),lo=(240,800,50,1.),sa=300,ex=('77_16x',),ct='',resp=(2.3,1.6),e=(40,70),nn=('06','10-')),
 guardia=dict(c=CW,ct='Rc@11 Lc@11',sube=(.02,0.,.02),nn=('04-','10')),
 ovillo=dict(c=CW,ct='Rp@12 Lp@12',sube=(0.,-.05,-.02),nn=('03','05-','07-','11','13-')),
 arrodillado=dict(c=CW,ct='Rc@12 Lc@12',sube=(.035,-.03,.10),nn=('02','06-','09','14-')),
 tensa=dict(c=AL,t='40_10',ref=(20,200),k=dict(lim=(.07,.04)),en=(120,205),lo=(205,555,45,.8),sa=0,ex=None,ct='',resp=(2.9,1.2),e=(50,60),nn=('01','04','06-','10','13-')),
 media=dict(c=AL,t='77_34',ref=(2,70),k=dict(lim=(.07,.05)),en=(90,385),er=1.6,lo=(385,670,40,.8),sa=0,ex=None,ct='',resp=(2.9,1.2),e=(40,66),nn=('02','07-','08','11','14-')),
 escucha=dict(c=AL,t='22_11',ref=(0,20),k=dict(lim=(.08,.05),gain=.85),en=(110,255),er=1.2,lo=(255,490,36,.62),sa=0,ex=None,ct='',resp=(3.1,1.2),e=(40,66),nn=('03','05-','09','12-')),
)
def encorva(a,p):
    for b,g in p.items(): a['G'][:,I[b]]=rvm(np.tile(np.radians([g,0,0]),(a['n'],1)))@a['G'][:,I[b]]
    return a
UP=[i for i in range(2,61) if not any(q in N[i] for q in('Leg','Foot','Toes','Knee'))]
def arriba(a,b,w,gira=True):   # tronco y brazos de b sobre las piernas de a
    w=np.broadcast_to(w,(a['n'],)).astype(float);a=cut(a,0,a['n'])
    D=a['G'][:,I['Hips']]@G0[I['Hips']].T;y=np.unwrap(np.arctan2(D[:,1,0],D[:,0,0]));Z=Ro.from_euler('z',y[:,None]).as_matrix()   # el tronco mira para donde mira la cadera
    for i in UP: a['G'][:,i]=slerp(a['G'][:,i],Z@b['G'][:,i] if gira else b['G'][:,i],w)
    return a
_PL=None
def piso(a,snap=.07):
    """rodillas y cola sobre el piso, cuadro a cuadro"""
    global _PL
    C=cu('01')
    if _PL is None: q=np.concatenate([C.g['muslo'],C.g['tronco']]);_PL=q[(C.P[q,2]<1.0)][::3]
    G,H,_=finish(a);z=np.array([np.partition(C.skin(g,h,_PL)[0][:,2],6)[:6].mean() for g,h in zip(G,H)]);d=np.where(z<0,-z,-z*ss((snap-z)/(snap*.6)));a['P'][:,2]+=d;return a
def ovillo(esp):
    k=dict(mirror=esp,lim=None);R8=('82_08',10,300);K=dict(Spine=3,Chest=9,UpperChest=15,Neck=25,Head=33);x=42;L=loop(encorva(cap('82_05',1250-x*.62,1545,R8,rate=.62,hz=10,**k),K),x);L=dedos(breath(L,2.1,1.7,ir=.15),7,4);n=L['n']-1;sa=230;c8=lambda a,b,**z:cap('113_08',a,b,(0,50),hz=8,**k,**z)
    E=c8(70,385);E=mix(idle_state(E['n']),E,ss(np.arange(E['n'])/45));E=une([E,cut(L,n-70,n+1)],56);idx=(sa+np.arange(120))%n;X=une([dict(G=L['G'][idx][:100],P=L['P'][idx][:100],ft={s:tuple(q[idx][:100] for q in L['ft'][s]) for s in FU},n=100),c8(1382,1660)],60);X=mix(X,idle_state(X['n']),ss((np.arange(X['n'])-(X['n']-61))/60))
    return piso(E),piso(L),piso(X),sa
def arrodillado(esp):
    r=(1600,1730);kk=dict(mirror=esp,lim=None,gira=0,libre='mundo',aref=('113_08',0,50),hz=7);fin=1420;c4=lambda ts:cap('114_02',0,1,r,times=np.asarray(ts,float),**kk)
    def suelo(ts):   # cada pie corrige la diferencia con la pisada de Idle mientras esta en el aire
        a=c4(ts);e=c4([fin-1,fin]);ts=np.asarray(ts,float);pz=lambda p,q:1-ss((ts-p)/(q-p));v={('L' if not esp else 'R'):(1036,1072),('R' if not esp else 'L'):(1185,1285)}
        for s,F in FU.items():
            ball,Rf,pl=a['ft'][s];d=(H0[I[F+'Toes']]-e['ft'][s][0][-1])*[1,1,0];w=1-pz(*v[s]);ball=ball+d*w[:,None];ball[:,2]=np.maximum(ball[:,2],H0[I[F+'Toes'],2]-.004);a['ft'][s]=(ball,Rf,pl)
        w=1-pz(1185,1290);a['P']=a['P']+((P0-e['P'][-1])*[1,1,0])*w[:,None];return a
    k0=1004.;S=dict(mirror=esp,lim=(.05,.03),hz=11);x=50;up=encorva(cap('79_72',150-x,752,(0,40),**S),dict(UpperChest=5,Neck=7,Head=10));n=up['n']-1-x;b=suelo(np.full(n+1+x,k0));m=arriba(b,up,1.);m['P']=b['P']+(up['P']-up['P'].mean(0))*[.5,.4,.25];L=loop(m,x);L=dedos(breath(L,1.9,1.6,ir=.15),9,4);sa=300
    # baja: la misma toma al reves (arrodillarse con cuidado es casi lo inverso de pararse), 1.35 veces mas rapida
    q=np.arange(0,int((fin-k0)/1.35)+1);ts=fin-q*1.35;ts=np.where(ts<k0,k0,ts);ts=np.r_[ts,np.full(40,k0)];E=suelo(ts);ne=E['n'];u=cap('79_72',0,1,(0,40),times=np.linspace(150-ne*.62,150,ne),**S);u=encorva(u,dict(UpperChest=5,Neck=7,Head=10));E=arriba(E,u,ss((np.arange(ne)-20)/90));E=mix(idle_state(ne),E,ss(np.arange(ne)/45))
    E=une([E,cut(L,n-44,n+1)],40)
    idx=(sa+np.arange(140))%n;c0=dict(G=L['G'][idx],P=L['P'][idx],ft={s:tuple(z[idx] for z in L['ft'][s]) for s in FU},n=140);ts=np.r_[np.full(70,k0),k0+np.cumsum(ss(np.arange(40)/40)),];ts=np.r_[ts,np.arange(ts[-1]+1,fin+1)];X=suelo(ts);nx=X['n'];u=dict(c0);pad=lambda z:np.concatenate([z,np.repeat(z[-1:],max(nx-140,0),0)])[:nx];u=dict(G=pad(c0['G']),P=pad(c0['P']),ft={s:tuple(pad(z) for z in c0['ft'][s]) for s in FU},n=nx);X=arriba(X,u,1-ss((np.arange(nx)-45)/85),False);w=ss(np.arange(nx)/60);X=mix(u,X,w);X=mix(X,idle_state(nx),ss((np.arange(nx)-(nx-66))/65))
    return piso(E),piso(L),piso(X),sa
def asentar(nn,g,h,G1,H1):
    """cuando baja al piso, lo mas bajo de su malla queda a la altura de lo mas bajo de la 01 (cada cuerpo tiene otro grosor)"""
    f=lambda C,a,b:(lambda q:np.array([np.partition(C.skin(x,y,q)[0][:,2],5)[:5].mean() for x,y in zip(a,b)]))(np.concatenate([C.g['muslo'],C.g['tronco'],C.g['pie']])[::3])
    w=ss((.90-h[:,1,2]/np.load(f'/home/claude/work/H/{nn}/cmp/Idle.npz')['H'][0,1,2])/.18)
    if w.max()<=0: return h
    d=(f(cu('01'),G1,H1)*(cu(nn).RH[1,2]/B.RH[1,2])-f(cu(nn),g,h))*w;h=h.copy();h[:,1:,2]+=d[:,None];print('   asienta mm',nn,round(float(d.min()*1000)),round(float(d.max()*1000)));return h
def guardia(esp):
    k=dict(mirror=esp,lim=(.07,.06),hz=9);c=lambda ts:cap('76_04',0,1,(2,38),times=np.asarray(ts,float),**k);n=500;t0=312.;q=np.arange(n+1);L=c(t0+13*np.sin(2*np.pi*q/n));L['P']+=ss((q-n+80)/80)[:,None]*(L['P'][0]-L['P'][n]);x=45
    V=loop(cap('77_03',330-x,830,(330,830),mirror=esp,hz=8,lim=(.05,.03)),x);dv=lambda b:rvm(lg(V['G'][:,I[b]]@G0[I[b]].T)*.8);du,dh=dv('UpperChest'),dv('Head')   # lo que se mueve una persona en guardia (77_03) sobre la pose quieta
    for i in UP: L['G'][:,i]=(dh if N[i]=='Head' else slerp(du,dh,np.full(n+1,.5)) if N[i]=='Neck' else du)@L['G'][:,i]
    L=dedos(breath(L,2.2,1.5,ir=.15),3,3);r=np.cumsum(1-ss(np.arange(330)/329)*.84);ts=35+(t0-35)*np.r_[0,r]/r[-1];E=c(ts);E=mix(idle_state(E['n']),E,ss(np.arange(E['n'])/40));E=une([E,cut(L,n-40,n+1)],38)
    sa=250;idx=(sa+np.arange(60))%n;c0=dict(G=L['G'][idx],P=L['P'][idx],ft={s:tuple(z[idx] for z in L['ft'][s]) for s in FU},n=60);b=np.cumsum(ss(np.arange(260)/70)*1.5);b=b[b<t0-45];X=une([c0,c(np.r_[np.full(40,t0),t0-b])],44);X=mix(X,idle_state(X['n']),ss((np.arange(X['n'])-(X['n']-66))/65));return E,L,X,sa
CUST=dict(guardia=guardia,ovillo=ovillo,arrodillado=arrodillado)
def construir(v,esp):
    if v in CUST: return CUST[v](esp)
    d=ES[v];a,b,x,r=d['lo'];k=dict(d['k']);k['mirror']=esp;C=lambda p,q,rate=1.,**z:cap(d['t'],p,q,d['ref'],rate=rate,**{**k,**z})
    full_=C(a-x*r,b,r);L=loop(full_,x);n=L['n']-1;L=dedos(breath(L,d['resp'][0],d['resp'][1],ir=.16),sem=11+len(v),amp=5);sa=d['sa']
    # entrada: la toma hasta el cuadro donde empieza el bucle; los ultimos cuadros pasan a los que anteceden al bucle (mismo cuadro, misma velocidad)
    er=d.get('er',1.);p0=d['en'][0];m=int(round((a-p0)/er));y=32;sp=np.r_[0,np.cumsum(er+(r-er)*ss((np.arange(m)-(m-y))/y))];sp=p0+sp*(a-p0)/sp[-1];E=C(p0,a,times=sp);E=mix(idle_state(E['n']),E,ss(np.arange(E['n'])/d['e'][0]));E=dedos(E,sem=5,amp=4)
    w=ss((np.arange(E['n'])-(E['n']-1-20))/20);f0=cut(L,0,1);ff=dict(G=np.tile(f0['G'],(E['n'],1,1,1)),P=np.tile(f0['P'],(E['n'],1)),ft={s:tuple(np.repeat(q,E['n'],0) for q in f0['ft'][s]) for s in FU},n=E['n'])
    # only the tiny rest (fingers) is carried to the exact frame
    for z in('G','P'):
        if z=='P': E['P']+=w[:,None]*(L['P'][0]-E['P'][-1])
        else: D=E['G'][-1].transpose(0,2,1)@L['G'][0];vv=lg(D);E['G']=(E['G'].reshape(-1,61,3,3)@rvm((w[:,None,None]*vv[None]).reshape(-1,3)).reshape(-1,61,3,3))
    # salida: el bucle desde el cuadro sa, que se funde con el tramo de salida de la toma
    X=d.get('X',32);e0=d['e'][1]
    idx=(sa+np.arange(0,400))%n;cont=dict(G=L['G'][idx],P=L['P'][idx],ft={s:tuple(q[idx] for q in L['ft'][s]) for s in FU},n=400)
    if d['ex'] and not isinstance(d['ex'][0],str): Y=C(d['ex'][0],d['ex'][1],d.get('exr',1.));o=une([cut(cont,0,X+14),Y],X);o=mix(o,idle_state(o['n']),ss((np.arange(o['n'])-(o['n']-1-e0))/e0))
    else:   # sin salida propia en la toma: la entrada recorrida hacia atras no sirve; se afloja desde el bucle
        m=int(e0*1.9);o=mix(cut(cont,0,m),idle_state(m),ss((np.arange(m)-6)/(m-7)))
    return E,L,o,sa
def resolver3(nn,P3,ct,sa,ref=None):
    """bucle primero (periodico), despues entrada y salida clavadas a sus cuadros"""
    B_=cu(nn);rl=lambda i:None if ref is None else (cu('01'),)+ref[i];cE,cL,cX=ct;(gE,hE),(gL,hL),(gX,hX)=P3;n=len(gL)-1
    if not(cE or cL or cX): return P3,{}
    al=sorted({c['s'] for c in cE+cL+cX});fill=lambda c,n_:c+[dict(s=s,on='tronco',a=0,b=n_,w=0.) for s in al if all(z['s']!=s for z in c)]
    gl,hl,XL,i1=M.resolver(B_,gL,hL,fill(cL,n),ref=rl(1),loop=True);z8=np.zeros(8);at=lambda f:{s:XL[s+'f'][f] if s+'f' in XL else z8 for s in'LR'}
    ge,he,_,i0=M.resolver(B_,gE,hE,fill(cE,len(gE)),ref=rl(0),pin={0:None,len(gE)-1:at(0)});gx,hx,_,i2=M.resolver(B_,gX,hX,fill(cX,len(gX)),ref=rl(2),pin={0:at(sa),len(gX)-1:None});return [(ge,he),(gl,hl),(gx,hx)],[i0,i1,i2]
def hacer3(v,nns=None):
    d=ES[v]
    for esp in(False,True):
        L=[q.rstrip('-') for q in d['nn'] if q.endswith('-')==esp];L=[q for q in L if nns is None or q in nns]
        if not L: continue
        E,Lo,Xx,sa=construir(v,esp);P3=[finish(z)[:2] for z in(E,Lo,Xx)];var=v+('_esp' if esp else '');ct=[[],[],[]]
        if d['ct']:
            cE,cL,cX=(contactos(g,h,d['ct'],esp) for g,h in P3);nl=len(P3[1][0])-1
            for s in {c['s'] for c in cL}|({c['s'] for c in cE}&{c['s'] for c in cX}):
                on=NOM[d['ct'].split()[0][1]];ct[1].append(dict(s=s,on=on,a=-999,b=9999));e=[c for c in cE if c['s']==s];x=[c for c in cX if c['s']==s]
                ct[0].append(dict(s=s,on=on,a=max(e[-1]['a'],26) if e else len(P3[0][0])-16,b=9999,ea=26));ct[2].append(dict(s=s,on=on,a=-999,b=x[0]['b'] if x else 14,eb=26))
        if 'sube' in d:
            for L_ in ct:
                for c in L_: u=d['sube'];c['dx']=[u[0]*(1 if c['s']=='L' else -1),u[1],u[2]]
        P3,i=resolver3('01',P3,ct,sa);ks=[(),(sa,) if sa else (),()];print('01',var,[len(g)-1 for g,h in P3],'sale de',sa,i,flush=True)
        for c,(g,h),cc in zip(d['c'],P3,ct): save(f'{O}src/{c}__{var}.npz',g,h,**(dict(sale_de=sa) if 'Exit' in c else {}));json.dump(cc,open(f'{O}src/{c}__{var}.json','w'))
        for nn in L:
            if nn=='01': Q=P3
            else: T=target(nn);Q=[retarget(dict(G=g,H=h,keys=k),T,h_estilos.E[nn])[:2] for (g,h),k in zip(P3,ks)];Q=[(g,asentar(nn,g,h,*p)) for (g,h),p in zip(Q,P3)] if d['c']==CW else Q;Q,i=resolver3(nn,Q,ct,sa,P3);print(nn,var,i,flush=True)
            os.makedirs(f'{O}H/{nn}/cmp',exist_ok=True)
            for c,(g,h) in zip(d['c'],Q): np.savez(f'{O}H/{nn}/cmp/{c}.npz',names=N,G=g.astype(np.float32),H=h,TV=np.zeros(3),travel=0.,fps=120.,**(dict(sale_de=sa) if 'Exit' in c else {}))
if __name__=='__main__':
    for v in (ES if sys.argv[1]=='todos' else sys.argv[1].split(',')): hacer3(v,sys.argv[2].split(',') if len(sys.argv)>2 else None)
