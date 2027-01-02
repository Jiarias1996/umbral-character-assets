"""how each human moves. Differences against humano 01, in degrees, metres (width, crouch) and factors.
Where they come from: 100STYLE (one actor walking in many manners, measured against the actor's neutral walk by h_styles.py); each one takes a part of one or two manners,
plus what is known of women and men walking (women: more tilt of the pelvis, narrower steps, arms closer; men: more turn and sway of the shoulders) and the bulk of each body.
  lean, pelvis, neck, head: forward is +   sh_fw, sh_up: shoulders forward / up   hip_*, sway, tho_*, head_yaw, swing: amplitude factors
  elbow: more bent   abd: arms further from the body   toe: feet turned out   width: each foot further out (m)   stride: length of the step   tempo: speed of playback"""
INFO={
'02':('varón','joven, bajo y fuerte','enérgico: pisa rápido y mueve los hombros','SwingShoulders y Elated'),
'03':('mujer','contextura media','nerviosa: pasos cortos y rápidos, hombros altos, mira para todos lados','Followed y Rushed'),
'04':('mujer','mayor, robusta, con faja','fuerte y cansada: espalda dura por la faja, pisada abierta','Heavyset y Old'),
'05':('varón','mayor, pesado','lento, echa la panza adelante, brazos separados, pies para afuera','Heavyset y DuckFoot'),
'06':('varón','muy robusto','pesado y seguro: pecho abierto, hombros anchos que se balancean','Heavyset y Proud'),
'07':('mujer','delgada y alta de piernas','precisa: derecha, paso largo y angosto, cadera marcada','Proud y Strutting'),
'08':('varón','joven, delgado','tranquilo: paso largo y suelto','Neutral y Proud'),
'09':('mujer','robusta','apesadumbrada: cabeza baja, paso corto, cadera pesada','Heavyset y Depressed'),
'10':('mujer','mayor, firme','militar: erguida, poca cadera, brazos rectos y marcados','March y Stiff'),
'11':('varón','joven, contextura media','relajado: se echa un poco atrás y se hamaca','LeanBack y DuckFoot'),
'12':('varón','viejo, flaco','encorvado y lento: pasos cortos, rodillas flojas, brazos doblados','Old'),
'13':('varón','joven, desgarbado','tenso: hombros adelante, cabeza gacha, pies para adentro','Followed y Depressed'),
'14':('mujer','joven, atlética','decidida: paso largo y rápido, cadera y hombros activos','Strutting y Rushed')}
E={
'02':dict(lean=1.5,tho_yaw=1.45,tho_roll=1.3,hip_roll=.9,swing=1.3,elbow=8,abd=3,toe=4,width=.008,stride=1.02,sh_fw=2),
'03':dict(lean=4,neck=3,head=1,sh_up=5,sh_fw=5,head_yaw=1.6,hip_roll=1.35,hip_yaw=1.2,sway=1.1,swing=.85,elbow=15,abd=-2,toe=-3,width=-.006,stride=.92),
'04':dict(lean=6,pelvis=1,neck=2,tho_yaw=.65,tho_roll=.7,hip_roll=1.25,sway=1.2,swing=.85,elbow=7,abd=4,toe=5,width=.012,stride=.93),
'05':dict(lean=-3,pelvis=-3,neck=4,head=2,tho_yaw=1.4,hip_yaw=1.15,sway=1.35,swing=.8,elbow=13,abd=6,toe=11,width=.02,stride=.93),
'06':dict(lean=-2.5,sh_up=-1,sh_fw=-3,tho_yaw=1.5,tho_roll=1.5,sway=1.25,hip_roll=.85,swing=.85,elbow=10,abd=7,toe=8,width=.022,stride=.97),
'07':dict(lean=-3.5,pelvis=3,head=-3,sh_fw=-4,hip_roll=1.65,hip_yaw=1.3,sway=1.15,tho_yaw=.9,swing=.85,abd=-3,toe=-1,width=-.014,stride=1.05),
'08':dict(lean=-1,tho_roll=1.35,tho_yaw=1.2,hip_roll=.85,swing=1.15,toe=3,stride=1.06,elbow=2),
'09':dict(lean=6.5,neck=4,head=8,sh_fw=6,hip_roll=1.5,sway=1.45,tho_yaw=1.1,swing=.7,elbow=7,abd=4,toe=6,width=.014,stride=.91),
'10':dict(lean=-3.5,head=-2,sh_fw=-5,tho_yaw=.75,tho_roll=.5,hip_roll=.75,hip_yaw=.8,sway=.7,swing=1.3,elbow=-6,abd=-2,toe=0,width=-.008,stride=1.03),
'11':dict(lean=-4,pelvis=-2,neck=5,head=1,tho_roll=1.5,tho_yaw=1.25,sway=1.35,swing=1.25,elbow=4,abd=2,toe=9,width=.006,stride=1.04,sh_up=-2),
'12':dict(lean=15,pelvis=2,neck=9,head=3,sh_fw=9,tho_yaw=.6,tho_roll=.8,hip_yaw=.75,hip_roll=.8,sway=1.15,head_yaw=.8,swing=.55,elbow=20,abd=2,toe=7,width=.01,stride=.82,crouch=.022),
'13':dict(lean=6,neck=7,head=5,sh_up=5,sh_fw=9,head_yaw=1.5,tho_yaw=.85,hip_roll=.85,swing=.8,elbow=12,abd=0,toe=-6,width=-.006,stride=.94),
'14':dict(lean=1,hip_roll=1.45,hip_yaw=1.35,sway=1.1,tho_yaw=1.25,swing=1.25,elbow=6,abd=0,toe=2,width=-.004,stride=1.06)}
# playback speed of the character: everything except what gravity rules (falls keep at least 0.95)
TEMPO={'02':1.06,'03':1.10,'04':.94,'05':.92,'06':.92,'07':1.03,'08':.98,'09':.92,'10':1.0,'11':.95,'12':.84,'13':1.07,'14':1.05}
# the differences have to be seen from the distance of the game camera: more contrast between characters than what was measured between styles
for _n,_d in E.items():
    for _k,_v in list(_d.items()):
        if _k in('tho_yaw','tho_roll','hip_roll','hip_yaw','sway','swing','head_yaw'): _d[_k]=round(max(1+(_v-1)*1.6,.35),3)
        elif _k=='stride': _d[_k]=round(1+(_v-1)*1.25,3)
        elif _k in('lean','pelvis','neck','head','sh_up','sh_fw','elbow','toe'): _d[_k]=round(_v*(1.1 if _n=='12' else 1.3),2)
        elif _k=='abd' and _v>3: _d[_k]=round(3+(_v-3)*.5,2)
TEMPO={k:round(1+(v-1)*1.25,3) for k,v in TEMPO.items()};TEMPO['12']=.82
