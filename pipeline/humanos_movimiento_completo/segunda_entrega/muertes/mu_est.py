"""styles of each kind of death"""
from mu_rec import *
def st(nm,T0): G,H=pre(nm);return G,H,min(T0,len(G)-3)
ST={}
def reg(f): ST[f.__name__]=f;return f
L_,R_='Left','Right'
# ---------- backwards
@reg
def atras_desplome(g,lado='L',**k):        # pushed half a step, the knees give way, sits and rolls back
    G,H,T0=st('Hit_Front',int(U(g,12,24)));return G,H,fin(dict(T0=T0,tone=tone(U(g,.10,.2),U(g,.04,.12),U(g,.2,.32),U(g,.35,.55),U(g,.3,.5),U(g,.2,.35),lado=lado),imp=[blow(g,U(g,12,26),180)],goal=[(.3,flexa(16,0,0))]),g,**k)
@reg
def atras_volado(g,f=75,**k):        # a strong blow: both feet leave, lands on the back
    G,H,T0=st('Hit_Front',int(U(g,4,10)));return G,H,fin(dict(T0=T0,tone=tone(U(g,.30,.42),.05,U(g,.3,.45),U(g,.4,.55),U(g,.3,.45),U(g,.35,.5)),imp=[blow(g,f*U(g,.9,1.15),180,up=f*.25),blow(g,f*.35,180,'Hips',up=f*.2)],goal=[(.14,bend(flexa(26),**leg(L_,38,40),**leg(R_,26,28)))]),g,**k)
@reg
def atras_pasos(g,T0=(86,104),nm='Stagger_Back',lado='L',**k):   # staggers back, one leg fails at the step
    G,H,T0=st(nm,int(U(g,*T0)));return G,H,fin(dict(T0=T0,tone=tone(U(g,.06,.18),U(g,.10,.22),U(g,.2,.35),U(g,.35,.6),U(g,.35,.6),U(g,.25,.45),lado=lado),imp=[blow(g,U(g,6,16),180)]),g,**k)
@reg
def atras_pecho(g,T0=(34,56),nm='Stagger_Back',m=('Left','Right'),**k):   # hands to the chest or the belly, then down on the back
    G,H,T0=st(nm,int(U(g,*T0)));go={}
    for s in m: go.update(pecho(s) if s=='Right' or len(m)==1 else vientre(s))
    return G,H,fin(dict(T0=T0,tone=dict(tone(U(g,.22,.36),U(g,.04,.14),U(g,.3,.45),U(g,.5,.7),U(g,.8,1.1),U(g,.5,.7)),el=[(0,1.3),(1.,1.),(1.5,.08)],ar=[(0,1.3),(.9,1.),(1.5,.08)]),imp=[blow(g,U(g,8,18),180)],goal=[(.26,bend(flexa(20),**go))]),g,**k)
@reg
def atras_gira(g,s=1,T0=(8,20),**k):     # hit on one shoulder: spins as it falls and lands on the other side. s=1 turned to its left
    G,H,T0=st('Hit_Front',int(U(g,*T0)));b='RightUpperArm' if s<0 else 'LeftUpperArm';f=U(g,38,58)
    return G,H,fin(dict(T0=T0,tone=tone(U(g,.2,.34),U(g,.05,.12),U(g,.25,.4),U(g,.4,.6),U(g,.3,.5),U(g,.3,.5),lado='L' if s>0 else 'R'),imp=[blow(g,f,180,b),blow(g,f*.35,0,'RightUpperArm' if s>0 else 'LeftUpperArm')],goal=[(.25,flexa(8,40*s,0))]),g,**k)
@reg
def atras_tabla(g,**k):          # goes stiff and topples like a board, bends only at the end
    G,H,T0=st('Hit_Front',int(U(g,8,14)));return G,H,fin(dict(T0=T0,dur=2.6,tone=tone(U(g,.5,.75),.05,U(g,.55,.7),U(g,.6,.75),U(g,.4,.6),U(g,.4,.6)),imp=[blow(g,U(g,44,60),180)],goal=[(.25,flexa(-10))]),g,**k)
# ---------- forwards
@reg
def frente_rodillas(g,lado='L',**k):    # knees first, then the face
    G,H,T0=st('Hit_Back',int(U(g,8,20)));return G,H,fin(dict(T0=T0,dur=2.5,tone=tone(U(g,.08,.16),U(g,.02,.10),U(g,.45,.7),U(g,.5,.8),U(g,.4,.7),U(g,.3,.6),lado=lado),imp=[blow(g,U(g,10,22),0)],goal=[(.35,flexa(18,U(g,-10,10)))]),g,**k)
@reg
def frente_manos(g,lado='R',**k):    # puts the hands out, the arms do not hold
    G,H,T0=st('Hit_Back',int(U(g,16,34)));return G,H,fin(dict(T0=T0,tone=dict(tone(U(g,.10,.2),U(g,.08,.2),U(g,.35,.5),U(g,.55,.7),U(g,.6,.75),U(g,.6,.8),lado=lado),mu=[(0,1),(.9,.06)]),imp=[blow(g,U(g,16,30),0)],goal=[(.3,bend(flexa(8),**piso(L_),**piso(R_)))]),g,**k)
@reg
def frente_tropieza(g,T0=(44,64),lado='R',nm='Hit_Back__b',**k):  # stumbles forward (142_02) and goes down long
    G,H,T0=st(nm,int(U(g,*T0)));return G,H,fin(dict(T0=T0,tone=tone(U(g,.06,.18),U(g,.05,.2),U(g,.25,.4),U(g,.3,.5),U(g,.3,.5),U(g,.3,.5),lado=lado),imp=[blow(g,U(g,8,24),0)]),g,**k)
@reg
def frente_doblado(g,m=('Left','Right'),**k):    # folds over the belly and goes down on the forehead, then the side
    G,H,T0=st('Hit_Back',int(U(g,10,20)));go={};[go.update(vientre(s)) for s in m]
    return G,H,fin(dict(T0=T0,dur=2.6,tone=dict(tone(U(g,.16,.3),U(g,.05,.18),U(g,.34,.55),U(g,.7,.9),U(g,.9,1.2),U(g,.5,.7)),el=[(0,1.3),(1.1,1.),(1.6,.08)]),imp=[blow(g,U(g,10,18),180,'Spine'),(.14,180,'UpperChest',(U(g,-12,12),-U(g,48,70),0),(0,0,0)),(.14,180,'Hips',(0,-U(g,14,24),0),(0,0,0))],goal=[(.24,bend(flexa(62,U(g,-12,12)),**go))]),g,**k)
@reg
def frente_gira(g,s=1,**k):        # falls forward turning on a shoulder, ends on the side
    G,H,T0=st('Hit_Back',int(U(g,10,26)));f=U(g,30,46);return G,H,fin(dict(T0=T0,tone=tone(U(g,.14,.26),U(g,.08,.2),U(g,.3,.45),U(g,.4,.6),U(g,.3,.5),U(g,.3,.5),lado='L' if s>0 else 'R'),imp=[blow(g,f,0,'RightUpperArm' if s>0 else 'LeftUpperArm'),blow(g,f*.3,180,'LeftUpperArm' if s>0 else 'RightUpperArm')],goal=[(.3,flexa(14,35*s))]),g,**k)
@reg
def frente_tabla(g,**k):
    G,H,T0=st('Hit_Back',int(U(g,6,12)));return G,H,fin(dict(T0=T0,tone=tone(U(g,.42,.6),.06,U(g,.5,.65),U(g,.5,.7),U(g,.3,.5),U(g,.4,.6)),imp=[blow(g,U(g,42,58),0)],goal=[(.25,flexa(6))]),g,**k)
# ---------- to one side. s=1: falls to its left
@reg
def lado_cae(g,s=1,nm=None,T0=(20,46),**k):
    G,H,T0=st(nm or('Hit_Right' if s>0 else 'Hit_Left'),int(U(g,*T0)));return G,H,fin(dict(T0=T0,tone=tone(U(g,.1,.22),U(g,.08,.2),U(g,.22,.4),U(g,.4,.6),U(g,.3,.55),U(g,.3,.5),lado='L' if s>0 else 'R'),imp=[blow(g,U(g,16,34),90*s+U(g,-25,25))],goal=[(.3,flexa(10,0,-14*s))]),g,**k)
@reg
def lado_cruza(g,s=1,T0=(38,54),**k):
    G,H,sp=lado_cae(g,s,'Hit_Right__B' if s>0 else 'Hit_Left__B',T0,**k);sp['imp']=[blow(g,U(g,34,50),90*s+U(g,-35,35))];sp['tone'].update(tone(U(g,.02,.09),U(g,.06,.2),U(g,.14,.3),U(g,.35,.55),U(g,.3,.55),U(g,.3,.5),lado='L' if s>0 else 'R'));return G,H,sp
@reg
def lado_brazo(g,s=1,T0=(14,30),**k):    # puts the arm out on that side
    G,H,sp=lado_cae(g,s,None,T0,**k);S=L_ if s>0 else R_;sp['goal']=[(.28,bend(flexa(6,0,-10*s),**piso(S)))];sp['tone'].update({('ar'+('L' if s>0 else 'R')):[(0,1.),(.55,1),(.8,.06)],('el'+('L' if s>0 else 'R')):[(0,1.),(.55,1),(.8,.06)]});return G,H,sp
# ---------- collapse on the spot
def crouch(hip,knee,foot=22,ab=8,d=0): return {**leg(L_,hip+d,knee,foot,ab,8),**leg(R_,hip-d,knee,foot,ab,8)}
@reg
def col_adelante(g,lado='L',yaw=0,f=14,fl=38,giro=0,go={},**k):     # folds up: hips down, trunk over the knees, then goes the way it leaned
    G,H=pre('Idle');r=np.radians(yaw);t1=U(g,.02,.08);return G,H,fin(dict(T0=0,dur=2.7,tone=dict(tone(U(g,.10,.18),U(g,.0,.09),U(g,.45,.62),U(g,.5,.7),U(g,.12,.3),U(g,.08,.25),lado=lado,resto=.02),**{'ro'+x:[(0,1),(.12,.55),(.28,.10),(.5,.02)] for x in(lado,)}),imp=[(t1,280,'UpperChest',(np.sin(r)*f,-np.cos(r)*f,0),(0,0,0))],goal=[(.34,{**flexa(fl,giro),**crouch(72,80),**go})]),g,**k)
@reg
def col_sentado(g,lado='L',yaw=180,f=6,fl=20,**k):     # the legs fold and sits down, then the back goes
    G,H=pre('Idle');r=np.radians(yaw);return G,H,fin(dict(T0=0,dur=2.7,tone=tone(U(g,.08,.14),U(g,.0,.07),U(g,.34,.5),U(g,.45,.7),U(g,.1,.3),U(g,.1,.25),lado=lado,resto=.015),imp=[(.05,250,'Hips',(0,U(g,16,26),0),(0,0,0)),(.34,250,'UpperChest',(np.sin(r)*f*2,-np.cos(r)*f*2,0),(0,0,0))],goal=[(.32,{**flexa(fl),**crouch(80,70,10)})]),g,**k)
@reg
def col_rodillas(g,lado='L',yaw=0,f=12,fl=14,esp=.75,go={},**k):   # drops on the knees, the trunk holds an instant and then falls
    G,H=pre('Idle');r=np.radians(yaw);h=esp+U(g,-.06,.08);return G,H,fin(dict(T0=0,dur=3.1,tone=tone(U(g,.10,.16),U(g,.0,.08),h+.15,h+.25,U(g,.3,.6),U(g,.3,.6),lado=lado),imp=[(.0,240,'Hips',(0,-U(g,26,34),0),(0,0,0)),(.0,240,'UpperChest',(0,-U(g,18,24),0),(0,0,0)),(h,300,'UpperChest',(np.sin(r)*f,-np.cos(r)*f,0),(0,0,0))],goal=[(.38,{**flexa(fl),**leg(L_,14,100,-40),**leg(R_,14,100,-40),**go})]),g,**k)
@reg
def col_torcido(g,lado='R',s=1,fl=26,**k):   # one leg gives way first and turns him over it
    G,H=pre('Idle');return G,H,fin(dict(T0=0,dur=2.7,tone=tone(U(g,.08,.14),U(g,.16,.3),U(g,.4,.55),U(g,.45,.7),U(g,.25,.5),U(g,.1,.4),lado=lado,resto=.02),imp=[(.05,260,'UpperChest',(-s*U(g,10,18),-U(g,4,12),0),(0,0,0))],goal=[(.35,{**flexa(fl,30*s,10*s),**crouch(50,60)})]),g,**k)
# ---------- slow: wounded, goes down on the knees, holds, and falls
def vaiven(g,amp=5.,hz=1.):
    """slow unsteadiness: filtered noise, degrees"""
    x=gf(g.normal(size=(1200,2)),120/hz/5.5,axis=0);x=x/x.std(0)*amp;return lambda t:x[min(int(t*120)+300,1199)]
def lenta(g,pre_='Hit_Back',T0=(18,30),man=('v','a'),esp=1.2,yaw=0,f=18,cae=None,inc=(9,24),lad=0,ang=(36,112),lado='L',d2=.18,fl=20,giro=0,kh=.4,**k):
    """man: what each hand does (left,right): v belly, a chest, p floor, None hangs.  esp: seconds on the knees.  inc: pitch of pelvis and chest. cae: trunk goal when it falls"""
    G,H,T0=st(pre_,int(U(g,*T0)));go={};td=U(g,.55,.7);h=td+.35+esp*U(g,.9,1.1);r=np.radians(yaw)
    ca_={}
    for m,s in zip(man,(L_,R_)):
        if m=='p': ca_.update(piso(s))
        elif m: go.update(dict(v=vientre,a=pecho,p=piso,c=cubre)[m](s))
    a1=[(0,1.25),(h+.15,1.),(h+.6,.06)];o='R' if lado=='L' else 'L'
    tn={'ro'+lado:[(0,1),(.10,.5),(.32,.10),(td,.12),(td+.25,kh),(h-.1,kh),(h+.2,.02)],'ro'+o:[(0,1),(.10+d2,.55),(.34+d2,.12),(td+.1,.12),(td+.35,kh),(h-.1,kh),(h+.2,.02)],'ca':[(0,1),(h-.05,.9),(h+.25,.05)],'to':[(0,1),(.3,.35),(h,.1),(h+.2,.04)],'tr':[(0,1),(h,.9),(h+.3,.35),(h+.8,.05)],'ne':[(0,.8),(h-.35,.55),(h-.05,.12),(h+.2,.04)],'ar':a1,'el':a1,'mu':[(0,1),(h,.5),(h+.5,.06)]}
    c,s_=np.cos(r),np.sin(r)
    sp=dict(T0=T0,dur=h+2.1,tone=tn,zeta=1.6,postura={'Hips':([(0,3),(td,inc[0]),(h,inc[0])],[(0,0),(td+.3,0),(h,lad*.6)]),'UpperChest':([(0,6),(.3,inc[1]),(td,inc[1]*.8),(h-.3,inc[1]),(h,inc[1]+8)],[(0,0),(td+.3,0),(h,lad)])},
        root=[(0,.5),(td,1.),(h-.1,1.),(h+.12,0)],_vaiven=vaiven(g),imp=[(.02,260,'Hips',(0,-U(g,16,24),0),(0,0,0)),(h-.02,320,'UpperChest',(s_*f,-c*f,0),(0,0,0))],
        goal=[((0,.36),{**flexa(fl),**go,**leg(L_,ang[0]+8,ang[1],-38),**leg(R_,ang[0],ang[1],-38)}),((h-.15,h+.3),{**(cae or flexa(fl+14,giro)),**go,**ca_,**leg(L_,30,80,-30),**leg(R_,22,70,-30)})])
    return G,H,fin(sp,g,**k)
@reg
def lenta_frente(g,**k): return lenta(g,**{**dict(yaw=0,f=20),**k})
@reg
def lenta_lado(g,s=1,**k): return lenta(g,**{**dict(yaw=90*s,f=26,lad=-10*s,man=('p','v') if s>0 else ('v','p'),giro=-15*s),**k})
@reg
def lenta_talones(g,**k): return lenta(g,**{**dict(yaw=180,f=22,inc=(-4,10),ang=(48,138),kh=.12,fl=8,cae=flexa(-4)),**k})
if __name__=='__main__':      # mu_est.py out.jpg n estilo[:kw=..] ...      candidates of some styles, n seeds each
    import mu_viz;out,n=sys.argv[1],int(sys.argv[2]);sk=mu_viz.Skin(MUN);rows=[]
    for a in sys.argv[3:]:
        nm,*kw=a.split(':');kw=eval('dict('+','.join(kw)+')')
        for sd in range(n):
            G,H,sp=ST[nm](np.random.default_rng(sd),**kw);r=run(G,H,sp)
            if r is None: print(nm,sd,'explota');continue
            GG,PP=r;HH=FK(GG,PP,np.zeros((len(PP),3)));t0=sp['T0'];ix=np.r_[t0//2,t0,t0+np.arange(1,11)*12,len(GG)-1] if 'lenta' not in nm else np.r_[t0,t0+np.arange(1,18)*18,len(GG)-1];rows.append((f'{MUN} {nm}:{sd}',sk,GG,HH,list(ix),'s' if sd%2==0 or 'lado' not in nm else 'f'));
            rows[-1]=rows[-1]
    import mu_viz as mv
    mv.strip(out,rows,sz=(150,118),zc=.52,scale=2.2)
