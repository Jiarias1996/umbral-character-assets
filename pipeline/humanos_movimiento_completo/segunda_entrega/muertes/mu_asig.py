"""who dies how"""
L,R="Left","Right"
A={
'01':dict(Back=('atras_gira',dict(s=1)),Front=('frente_tropieza',dict(T0=(26,40))),Left=('lado_cruza',dict(s=1)),Collapse=('col_torcido',dict(s=1,lado='R')),Slow=('lenta_lado',dict(s=-1,esp=.8,pre_='Hit_Front',T0=(30,44)))),
'02':dict(Back=('atras_pasos',dict(T0=(60,74))),Front=('frente_tabla',dict()),Right=('lado_cae',dict(s=-1)),Collapse=('col_rodillas',dict(yaw=12,f=46,esp=.55,fl=26)),Slow=('lenta_frente',dict(man=('v','v'),esp=.55))),
'03':dict(Back=('atras_desplome',dict()),Front=('frente_manos',dict()),Left=('lado_brazo',dict(s=1)),Collapse=('col_adelante',dict(yaw=60)),Slow=('lenta_frente',dict(man=('v','p'),esp=1.1,yaw=-40,d2=.42))),
'04':dict(Back=('atras_tabla',dict()),Front=('frente_rodillas',dict(lado='R')),Right=('lado_cae',dict(s=-1,T0=(8,18))),Collapse=('col_sentado',dict(yaw=180)),Slow=('lenta_talones',dict(man=('v','a'),esp=1.))),
'05':dict(Back=('atras_pecho',dict()),Front=('frente_doblado',dict()),Left=('lado_cae',dict(s=1)),Collapse=('col_torcido',dict(s=-1,lado='L',fl=10)),Slow=('lenta_lado',dict(s=1,esp=1.1,pre_='Stagger_Back',T0=(58,74),man=('a','v')))),
'06':dict(Back=('atras_pasos',dict(T0=(120,140),lado='R')),Front=('frente_rodillas',dict()),Right=('lado_cruza',dict(s=-1)),Collapse=('col_rodillas',dict(yaw=-80,esp=.5)),Slow=('lenta_frente',dict(man=('v',None),esp=1.5,d2=.5,lado='R'))),
'07':dict(Back=('atras_gira',dict(s=-1)),Front=('frente_gira',dict(s=-1)),Left=('lado_cae',dict(s=1,T0=(30,54))),Collapse=('col_torcido',dict(s=-1,lado='L')),Slow=('lenta_talones',dict(man=(None,'a'),esp=.65))),
'08':dict(Back=('atras_volado',dict(f=85)),Front=('frente_tropieza',dict(T0=(70,90),lado='L')),Right=('lado_cruza',dict(s=-1,T0=(40,56))),Collapse=('col_adelante',dict(yaw=105,f=26,fl=18)),Slow=('lenta_lado',dict(s=-1,esp=.7,man=('a','p'),pre_='Hit_Back__b',T0=(52,70)))),
'09':dict(Back=('atras_desplome',dict(lado='R')),Front=('frente_doblado',dict(m=('Right',))),Left=('lado_cae',dict(s=1,T0=(44,60))),Collapse=('col_sentado',dict(yaw=140,lado='R')),Slow=('lenta_talones',dict(yaw=95,man=('v','v'),cae=None,esp=1.3,lado='R'))),
'10':dict(Back=('atras_tabla',dict()),Front=('frente_tabla',dict()),Right=('lado_brazo',dict(s=-1)),Collapse=('col_rodillas',dict(yaw=170,esp=.7,fl=2)),Slow=('lenta_frente',dict(man=(None,'v'),esp=1.1,inc=(2,8)))),
'11':dict(Back=('atras_pasos',dict(T0=(30,50),nm='Stagger_Back__B')),Front=('frente_gira',dict(s=1)),Left=('lado_brazo',dict(s=1,T0=(24,40))),Collapse=('col_torcido',dict(s=1,lado='L',fl=8)),Slow=('lenta_lado',dict(s=1,esp=.55,man=(None,'v'),pre_='Hit_Left',T0=(40,60)))),
'12':dict(Back=('atras_volado',dict(f=58)),Front=('frente_manos',dict(lado='L')),Right=('lado_cae',dict(s=-1)),Collapse=('col_rodillas',dict(yaw=-110,esp=.5,fl=24)),Slow=('lenta_talones',dict(yaw=-90,man=('a',None),cae=None,esp=.9,inc=(4,30)))),
'13':dict(Back=('atras_pecho',dict(m=('Right',),T0=(70,90))),Front=('frente_doblado',dict(m=('Left',))),Left=('lado_cruza',dict(s=1,T0=(34,48))),Collapse=('col_adelante',dict(yaw=-130,fl=24)),Slow=('lenta_frente',dict(man=('a','a'),esp=.45,yaw=30,inc=(20,44),fl=34))),
'14':dict(Back=('atras_pasos',dict(T0=(118,150),nm='Stagger_Back__B')),Front=('frente_tropieza',dict(T0=(44,58),lado='L')),Right=('lado_brazo',dict(s=-1,T0=(26,44))),Collapse=('col_adelante',dict(yaw=-45,f=34,fl=26,lado='R')),Slow=('lenta_lado',dict(s=-1,esp=1.2,man=('v',None),pre_='Stagger_Back__B',T0=(40,64),d2=.34))),
}
