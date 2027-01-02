"""the manner of each human in this batch (gait layer)"""
G={
'02':dict(walk=[('SwingShoulders',.75)],run=[('SwingShoulders',.6),('Rushed',.3)],lift=1.0,rlift=1.05,relb=8),
'03':dict(walk=[('Followed',.55),('Rushed',.3)],run=[('Followed',.8)],hd_d=.8,lift=.95,rlift=.85,relb=10),
'04':dict(walk=[('Heavyset',.7)],run=[('Heavyset',.9)],lift=.8,rlift=.7),
'05':dict(walk=[('DuckFoot',.6),('Heavyset',.3)],run=[('DuckFoot',.9)],lift=.75,rlift=.62,rout=6),
'06':dict(walk=[('Proud',.5),('Heavyset',.35)],run=[('Heavyset',.6),('Proud',.3)],lift=.85,rlift=.66,rout=5),
'07':dict(walk=[('Strutting',.55),('WiggleHips',.3)],run=[('Proud',.5),('Strutting',.4)],lift=1.05,rlift=1.1),
'08':dict(walk=[('LeanBack',.45)],run=[('BentForward',.4)],lift=1.0,rlift=1.0,elb=-4,relb=-10),
'09':dict(walk=[('Depressed',.8)],run=[('Depressed',.9)],lift=.72,rlift=.62),
'10':dict(walk=[('Stiff',.45),('March',.35)],run=[('March',.7)],lift=1.1,rlift=1.1),
'11':dict(walk=[('LeanBack',.9)],run=[('LeanBack',.9)],lift=.9,rlift=.85,relb=-14),
'12':dict(walk=[('Old',.8)],run=[('Old',.9)],lift=.6,rlift=.5),
'13':dict(walk=[('BentForward',.6),('Followed',.3)],run=[('BentForward',.9)],hd_d=.8,lift=.9,rlift=.8),
'14':dict(walk=[('Elated',.45),('Strutting',.4)],run=[('Rushed',.8)],lift=1.1,rlift=1.15)}
GIRA={'02':(6,1.1),'03':(15,1.2),'04':(-2,.5),'05':(0,.5),'06':(0,.6),'07':(7,1.),'08':(2,1.),'09':(-5,.55),'10':(11,1.1),'11':(4,1.1),'12':(-4,.4),'13':(13,1.15),'14':(9,1.1)}   # frames the head goes ahead of the shoulders, and how much of its turn is its own
for _k,_v in GIRA.items(): G[_k]['gira']=_v
# ---- weapons. carry: one hand, the arms of the walk; otherwise both hands.  gun: yaw (+ her left), pitch (+ up), roll;  at: weapon from the middle of the shoulders (+x left, -y front, z up)
def two(at,gun,**k): return dict(carry=0,at=at,gun=gun,lean=k.pop('lean',4),blade=k.pop('blade',-8),f=1.,fp=.5,ky=.9,kp=.9,kr=.7,kh=[1,1,.6],head=k.pop('head',[0,4,0]),pR=k.pop('pR',[-.75,.25,-.6]),pL=k.pop('pL',[.75,.2,-.6]),clL=k.pop('clL',[0,-6]),clR=k.pop('clR',[0,6]),br=.85,bf=.5,**k)
RUN1=dict(carry=1,swing=.75,abd=7,flex=8,pron=14,wflex=0,wdev=0,abdL=4)   # running: the pistol in one hand, both arms working
def ft(out,fwd,toeR,toeL=4,low=.012,yaw=0,roll=0): return {'L':(out,fwd,toeL),'R':(out*.0,0.,toeR),'P':(out*.35,fwd*.42,low,yaw)}
W={
'02':dict(PL=dict(carry=1,swing=.75,abd=10,flex=34,pron=10,wflex=0,wdev=0,abdL=8),PA=dict(lean=13,blade=-3,at=[0,-.555,.12],pR=[-.9,.1,-.42],pL=[.88,.1,-.45],head=[0,4,0],neck=14),
  SL=dict(gun=[48,24,0],butt=[-.155,-.13,-.20],lean=1,blade=-16),SR=dict(gun=[54,28,0],at=[-.13,-.27,-.20]),SA=dict(lean=16,blade=-30,pR=[-.95,.1,-.1]),fP=ft(.05,.05,8,low=.02),fS=ft(.05,.12,20,low=.02,yaw=-6),mP=(-.01,.125),mS=(None,None)),
'03':dict(PL=two([.005,-.335,-.15],[8,-46,0],lean=5,blade=-4,clL=[0,-12],clR=[0,12]),PA=dict(lean=0,blade=-9,at=[0,-.585,.13],pR=[-.55,.1,-.84],pL=[.5,.1,-.86],clL=[-4,-20],clR=[4,19],head=[0,2,0],neck=8),
  SL=dict(gun=[56,38,0],butt=[-.13,-.15,-.20],lean=5,blade=-14,clL=[0,-18],clR=[0,12]),SR=dict(gun=[60,36,0],at=[-.10,-.24,-.19]),SA=dict(lean=5,blade=-30,clL=[0,-20],clR=[-4,15]),fP=ft(.0,-.03,6,low=.004),fS=ft(.02,.06,16,low=.006,yaw=-4),mP=(-.005,.135),mS=(None,None)),
'04':dict(PL=dict(carry=1,swing=.45,abd=7,flex=46,pron=16,wflex=0,wdev=0,abdL=6),PA=dict(lean=3,blade=-22,at=[0,-.45,.125],pR=[-.45,.2,-.87],pL=[.4,.1,-.9],neck=14),
  SL=dict(gun=[14,-10,0],butt=[-.19,-.10,-.27],lean=2,blade=-18),SR=dict(gun=[36,2,0],at=[-.15,-.24,-.27]),SA=dict(lean=8,blade=-36,pR=[-.7,.15,-.7]),fP=ft(.045,.08,16,low=.01,yaw=-5),fS=ft(.05,.10,24,low=.012,yaw=-8),mP=(-.02,.115),mS=(None,None)),
'05':dict(PL=dict(carry=1,swing=.6,abd=9,flex=24,pron=14,wflex=0,wdev=0,abdL=8),PA=dict(lean=-2,blade=-24,at=[0,-.475,.12],pR=[-.6,.2,-.78],pL=[.5,.1,-.86],neck=18,head=[0,8,-3]),
  SL=dict(gun=[10,-4,0],butt=[-.20,-.05,-.31],lean=-1,blade=-20),SR=dict(gun=[40,6,0],at=[-.16,-.25,-.29]),SA=dict(lean=5,blade=-40,pR=[-.75,.15,-.64]),fP=ft(.05,.07,22,8,low=.004,yaw=-6),fS=ft(.055,.09,30,8,low=.006,yaw=-9),mP=(-.02,.12),mS=(None,None)),
'06':dict(PL=dict(carry=1,swing=.55,abd=8,flex=10,pron=20,wflex=0,wdev=0,abdL=8),PA=dict(lean=5,blade=-5,at=[0,-.535,.12],pR=[-.95,.1,-.3],pL=[.92,.1,-.38],neck=14,head=[0,5,0]),
  SL=dict(gun=[6,-16,0],butt=[-.20,-.06,-.30],lean=-1,blade=-22),SR=dict(gun=[34,-2,0],at=[-.17,-.26,-.28]),SA=dict(lean=10,blade=-32,pR=[-.95,.1,-.2]),fP=ft(.07,.04,12,8,low=.015),fS=ft(.07,.10,24,8,low=.018,yaw=-6),mP=(-.02,.115),mS=(None,None)),
'07':dict(PL=two([-.03,-.36,-.28],[6,-50,0],lean=1,blade=-10,pR=[-.75,.3,-.6],pL=[.85,.15,-.5]),PA=dict(lean=2,blade=-32,at=[0,-.525,.12],pR=[-.75,.1,-.65],pL=[.42,.05,-.9],neck=10,head=[0,3,-4]),
  SL=dict(gun=[12,-44,0],butt=[-.145,-.16,-.03],lean=1,blade=-28),SR=dict(gun=[46,-20,0],at=[-.13,-.27,-.19]),SA=dict(lean=7,blade=-46,pR=[-.9,.1,-.4],pL=[.3,.0,-.95]),fP=ft(.02,.12,30,2,low=.01,yaw=-12),fS=ft(.02,.14,36,2,low=.012,yaw=-14),mP=(-.03,.100),mS=(-.055,.130)),
'08':dict(PL=dict(carry=1,swing=.95,abd=3,flex=3,pron=10,wflex=0,wdev=0,abdL=4),PA=dict(lean=5,blade=-17,at=[0,-.53,.12],pR=[-.65,.12,-.75],pL=[.5,.1,-.86],neck=14),
  SL=dict(gun=[20,-52,0],butt=[-.15,-.14,-.10],lean=1,blade=-22),SR=dict(gun=[50,8,0],at=[-.13,-.28,-.25]),SA=dict(lean=10,blade=-38),fP=ft(.03,.07,16,low=.01,yaw=-4),fS=ft(.03,.11,24,low=.012,yaw=-8),mP=(-.02,.115),mS=(None,None)),
'09':dict(PL=dict(carry=1,swing=.4,abd=6,flex=5,pron=26,wflex=0,wdev=0,abdL=4),PA=dict(lean=13,blade=-16,at=[0,-.465,.11],pR=[-.55,.15,-.82],pL=[.5,.1,-.86],neck=20,head=[0,8,-5]),
  SL=dict(gun=[18,-52,0],butt=[-.155,-.20,-.15],lean=7,blade=-18),SR=dict(gun=[40,-16,0],at=[-.13,-.25,-.27]),SA=dict(lean=16,blade=-34,pR=[-.65,.2,-.73]),fP=ft(.03,.04,12,low=.02),fS=ft(.035,.08,20,low=.022,yaw=-5),mP=(-.02,.125),mS=(None,None)),
'10':dict(PL=two([.0,-.40,-.27],[0,-46,0],lean=0,blade=0,pR=[-.7,.3,-.65],pL=[.7,.3,-.65],head=[0,0,0]),PA=dict(lean=3,blade=-1,at=[0,-.575,.12],pR=[-.7,.05,-.7],pL=[.7,.05,-.7],neck=8,head=[0,1,0]),
  SL=dict(gun=[6,-46,0],butt=[-.135,-.17,-.0],lean=0,blade=-18,head=[0,0,0]),SR=dict(gun=[50,32,0],at=[-.12,-.28,-.17]),SA=dict(lean=8,blade=-28,pR=[-1,.05,.05]),fP=ft(.05,.02,6,4,low=.006),fS=ft(.035,.12,26,2,low=.01,yaw=-8),mP=(-.005,.100),mS=(-.055,.130)),
'11':dict(PL=dict(carry=1,swing=1.05,abd=5,flex=14,pron=-4,wflex=0,wdev=0,abdL=6),PA=dict(lean=-4,blade=-26,at=[0,-.515,.12],gun=[0,0,13],pR=[-.9,.1,-.4],pL=[.45,.08,-.88],neck=18,head=[0,8,-7]),
  SL=dict(gun=[52,40,0],butt=[-.17,-.09,-.29],lean=-3,blade=-14),SR=dict(gun=[44,30,0],at=[-.15,-.26,-.25]),SA=dict(lean=4,blade=-42,pR=[-.8,.15,-.55]),fP=ft(.05,.09,26,8,low=.004,yaw=-8),fS=ft(.05,.11,32,8,low=.006,yaw=-10),mP=(-.02,.12),mS=(None,None)),
'12':dict(PL=two([-.02,-.315,-.33],[10,-64,0],lean=5,blade=-4,pR=[-.8,.4,-.45],pL=[.8,.35,-.5]),PA=dict(lean=9,blade=-13,at=[0,-.43,.105],pR=[-.5,.2,-.84],pL=[.45,.1,-.88],neck=22,head=[0,7,-3]),
  SL=dict(gun=[18,-58,0],butt=[-.15,-.185,-.17],lean=6,blade=-16),SR=dict(gun=[36,-10,0],at=[-.12,-.24,-.27]),SA=dict(lean=15,blade=-30,pR=[-.6,.2,-.77]),fP=ft(.03,.05,16,6,low=.02),fS=ft(.04,.09,24,6,low=.022,yaw=-5),mP=(-.03,.102),mS=(None,None)),
'13':dict(PL=two([-.01,-.37,-.215],[14,-34,0],lean=7,blade=-10,clL=[0,-12],clR=[0,12],head=[0,6,0]),PA=dict(lean=16,blade=-11,at=[0,-.55,.10],pR=[-.7,.1,-.7],pL=[.6,.1,-.8],clL=[-4,-22],clR=[4,20],neck=22,head=[0,6,0]),
  SL=dict(gun=[30,-20,0],butt=[-.14,-.16,-.06],lean=7,blade=-22,clL=[0,-18],clR=[0,11]),SR=dict(gun=[52,16,0],at=[-.11,-.25,-.21]),SA=dict(lean=18,blade=-34,clL=[0,-20],clR=[-4,15]),fP=ft(.02,.10,10,-2,low=.022,yaw=-4),fS=ft(.03,.12,18,-2,low=.024,yaw=-6),mP=(-.01,.125),mS=(None,None)),
'14':dict(PL=two([-.02,-.37,-.22],[4,-38,0],lean=7,blade=-8),PA=dict(lean=14,blade=-12,at=[0,-.56,.12],pR=[-.8,.1,-.58],pL=[.7,.1,-.7],neck=18,head=[0,7,-2]),
  SL=dict(gun=[14,-30,0],butt=[-.15,-.16,-.04],lean=7,blade=-28),SR=dict(gun=[56,18,0],at=[-.13,-.28,-.22]),SA=dict(lean=17,blade=-38,pR=[-.95,.1,-.2]),fP=ft(.04,.11,16,2,low=.022,yaw=-4),fS=ft(.04,.15,24,2,low=.026,yaw=-8),mP=(-.02,.108),mS=(-.06,.135))}
def cfgs(n):
    w=W[n];o=dict(Pistol_Low=w['PL'],Pistol_Aim=w['PA'],Shotgun_Low=w['SL'],Shotgun_Low_Run=w['SR'],Shotgun_Aim=w['SA'])
    o['Pistol_Low_Run']={**RUN1,**({k:w['PL'][k] for k in('pron','swing') if k in w['PL']} if w['PL']['carry'] else {})};return o,{'Pistol':w['fP'],'Shotgun':w['fS']}
# ---- recoil and reload.  j: small differences (gun height cm, distance cm, tilt, look)
A={
'02':dict(rec=.85,lento=.9,cuerpo=1.2,mano='apurada',j=(3,-1,4,-3),bomba=1.5,baja=0,arco=1.3),
'03':dict(rec=1.45,lento=1.45,cuerpo=4.2,mano='apurada',j=(1,2,-4,3),bomba=.9,baja=.5,arco=.7),
'04':dict(rec=.8,lento=1.1,cuerpo=1.6,mano='lenta',j=(2,1,3,-5),bomba=1.0,baja=.4,arco=.7),
'05':dict(rec=.75,lento=1.15,cuerpo=1.5,mano='lenta',j=(-2,2,-3,2),bomba=.9,baja=.6,arco=.8),
'06':dict(rec=.38,lento=.85,cuerpo=.4,mano='prolija',j=(-5,0,5,4),bomba=1.2,baja=0,arco=.9),
'07':dict(rec=.95,lento=.95,cuerpo=1.5,mano='prolija',j=(1,1,-3,-2),bomba=1.0,baja=0,arco=1.),
'08':dict(rec=.95,lento=1.1,cuerpo=1.8,mano='prolija',j=(-3,2,2,5),bomba=.9,baja=.25,arco=1.),
'09':dict(rec=1.05,lento=1.35,cuerpo=2.6,mano='lenta',j=(-3,0,5,4),bomba=.8,baja=.9,arco=.8),
'10':dict(rec=.7,lento=.8,cuerpo=.8,mano='prolija',j=(3,-1,0,-4),bomba=1.6,baja=0,arco=1.1),
'11':dict(rec=1.1,lento=1.1,cuerpo=2.4,mano='apurada',j=(-4,1,8,-2),bomba=1.2,baja=.3,arco=1.3),
'12':dict(rec=1.55,lento=1.5,cuerpo=4.8,mano='lenta',j=(3,-1,-4,3),bomba=.7,baja=1.,arco=.6),
'13':dict(rec=1.2,lento=1.25,cuerpo=2.8,mano='apurada',j=(-1,0,-7,6),bomba=1.1,baja=.2,arco=.9),
'14':dict(rec=.9,lento=.9,cuerpo=1.5,mano='prolija',j=(4,2,-6,0),bomba=1.4,baja=0,arco=1.2)}
