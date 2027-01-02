"""who is hurt where, and how each one carries it.   trunk targets: angle round the body (0 front, + her left, degrees) and height (0 hip joint .. 1 base of the neck)"""
T=lambda a,z,**k:dict(on='trunk',a=a,z=z,**k)
A=lambda s,b,t,**k:dict(on='arm',s=s,b=b,t=t,**k)
L=lambda s,t,**k:dict(on='thigh',s=s,t=t,**k)
# post: fwd lean added, side lean (+ to the left), head down, head turned (+ left), yaw kept of the capture while standing
HD=lambda a,e,**k:dict(on='head',a=a,e=e,**k)
P={
'01':dict(falla=('77_20',1222,1335,.75,.9),herida='costado izquierdo, lo aprieta cruzando la mano derecha; la izquierda equilibra',press={'R':T(50,.30)},post=dict(fwd=7,side=5,head=8),
  idle=('LimpRight_ID',470,5.0,0,2.2),heel=9,br=(3,3.2),wince=(.45,5,4,10,8),enter=('77_24',30,150,1.05),exit=('77_22',1310,1425,1.15)),
'02':dict(falla=('77_22',538,622,1.,.9),herida='brazo izquierdo, se lo aprieta arriba del codo con la derecha; el brazo cuelga pegado',press={'R':A('L','UpperArm',.62,dir=(.5,-1.,0))},post=dict(fwd=5,side=6,head=6),
  idle=('Zombie_ID',640,4.4,0,1.1),heel=0,br=(3,3.0),wince=(.3,4,5,8,20),enter=('77_22',20,110,.8),exit=('77_24',600,668,.95)),
'03':dict(falla=('77_20',395,470,.9,.8),herida='abdomen, las dos manos',press={'R':T(-4,.27),'L':T(30,.17)},post=dict(fwd=-4,side=0,head=4),
  idle=('Depressed_ID',935,5.6,0,1.1),heel=4,br=(4,3.4),wince=(.55,7,0,9,-6),enter=('77_23',100,215,.95),exit=('77_20',1355,1466,1.1)),
'04':dict(falla=('77_22',538,622,1.1,1.),herida='costado derecho, mano derecha del mismo lado',press={'R':T(-50,.33)},post=dict(fwd=3,side=-4,head=6),
  idle=('DragLeftLeg_ID',620,5.8,0,2.2),heel=6,br=(3,3.0),wince=(.6,4,-5,9,-14),enter=('77_20',10,210,1.35),exit=('77_22',1310,1425,1.45)),
'05':dict(ritmo={'Injured_Walk':1.15,'Limp_Walk':1.1},falla=('77_20',1222,1335,.6,.7),herida='bajo vientre, mano izquierda; la derecha abierta',press={'L':T(18,.14)},post=dict(fwd=6,side=2,head=3),
  idle=('Old_ID',690,6.4,0,1.8),heel=0,br=(4,4.0),wince=(.5,5,2,8,6),enter=('137_33',20,330,1.5),exit=('77_24',600,668,1.5)),
'06':dict(falla=('77_20',1222,1335,.7,.8),herida='costado izquierdo con la mano del mismo lado (no llega a cruzarse)',press={'L':T(64,.26)},post=dict(fwd=5,side=7,head=6),
  idle=('LimpLeft_ID',650,5.4,1,2.4),heel=7,br=(3,4.0),wince=(.35,5,6,10,16),enter=('77_24',30,150,1.3),exit=('77_20',1355,1466,1.3)),
'07':dict(falla=('77_22',538,622,1.2,1.1),herida='costillas izquierdas altas, brazo izquierdo pegado y mano derecha encima',press={'R':T(44,.50)},post=dict(fwd=5,side=5,head=3),
  idle=('LimpLeft_ID',1000,5.0,0,2.3),heel=10,br=(3,3.4),wince=(.7,4,6,7,12),enter=('77_22',20,110,.9),exit=('77_22',1310,1425,1.0)),
'08':dict(falla=('77_20',1222,1335,.65,1.),herida='hombro derecho, lo agarra con la izquierda; el brazo derecho cuelga muerto',press={'L':A('R','UpperArm',.16)},post=dict(fwd=5,side=-7,head=4,abreR=8),
  idle=('Depressed_ID',1330,5.2,1,1.2),heel=0,br=(3,3.2),wince=(.4,4,-5,8,-20),enter=('77_23',100,215,1.0),exit=('77_24',600,668,1.1)),
'09':dict(ritmo={'Injured_Walk':1.12},falla=('77_20',395,470,.7,.6),herida='muy malherida y agotada: vencida hacia adelante, mano derecha en el vientre, el otro brazo cuelga',press={'R':T(-26,.22)},post=dict(fwd=-6,side=-3,head=12),
  idle=('Drunk_ID',840,5.4,0,.38),heel=3,br=(4,5.0),wince=(.65,7,-3,6,0),enter=('137_33',20,330,1.7),exit=('77_20',1355,1466,1.7)),
'10':dict(falla=('77_22',538,622,.9,.9),herida='cabeza y cuello del lado derecho, los tapa con la mano; camina derecha igual',press={'R':HD(-80,-48,fd=(0,.6,.8),fw=.6)},post=dict(fwd=4,side=-5,head=7,abreL=17),
  idle=('DragRightLeg_ID',800,4.6,0,2.0),heel=0,br=(3,2.8),wince=(.5,3,-3,6,0),enter=('77_24',30,150,.95),exit=('77_22',1310,1425,.95)),
'11':dict(falla=('77_20',1222,1335,.85,.9),herida='muslo derecho, la mano lo aprieta también al andar',press={'R':L('R',.34)},post=dict(fwd=8,side=-7,head=6),
  idle=('LimpRight_ID',790,5.2,0,2.4),heel=12,br=(3,3.0),wince=(.5,5,-4,9,-10),enter=('77_20',10,210,1.15),exit=('77_24',600,668,1.1)),
'12':dict(ritmo={'Injured_Walk':1.5,'Limp_Walk':1.2},falla=('77_22',538,622,.8,.7),herida='agotado y golpeado: mano izquierda en el vientre, pasos mínimos',press={'L':T(8,.22)},post=dict(fwd=-3,side=3,head=5,abreR=12),
  idle=('Old_ID',1300,6.8,1,2.0),heel=3,br=(4,4.2),wince=(.35,5,3,8,5),enter=('137_33',20,330,1.9),exit=('77_22',1310,1425,1.9)),
'13':dict(falla=('77_20',395,470,.9,.8),herida='abdomen, doblado, se abraza la panza',press={'R':T(40,.28),'L':T(-30,.15)},post=dict(fwd=-4,side=0,head=5),
  idle=('137_32',3090,4.8,1,.5),heel=8,br=(3,4.0),wince=(.5,8,0,10,10),enter=('77_22',20,110,1.0),exit=('77_23',230,100,1.0)),
'14':dict(falla=('77_22',538,622,1.1,1.),herida='costado derecho, lo aprieta cruzando la izquierda; aprieta el otro puño y sigue',press={'L':T(-40,.27)},post=dict(fwd=3,side=-5,head=-3),fist='R',
  idle=('Zombie_ID',1050,4.4,1,1.1),heel=5,br=(3,3.2),wince=(.3,4,-5,10,-12),enter=('77_24',30,150,.8),exit=('77_22',1310,1425,.85)),
}
# extra for the bad leg clips: hand that helps the leg
LIMP_PRESS={'05':{'R':L('R',.2)},'12':{'L':L('L',.24)}}
LIMP_POST={n:{} for n in P};LIMP_POST.update({'07':dict(fwd=5,side=5,head=5),'09':dict(fwd=8,side=4,head=6),'10':dict(fwd=4,side=4),'01':dict(fwd=6,side=4,head=6),'04':dict(fwd=6,side=-4,head=5),'05':dict(fwd=8,side=-3,head=4)})
RUN_POST={n:dict(fwd=4) for n in P};RUN_POST.update({'01':dict(fwd=6,side=3,head=3),'09':dict(fwd=8,side=3,head=6),'12':dict(fwd=5,side=-3,head=3),'07':dict(fwd=5,side=4)})
