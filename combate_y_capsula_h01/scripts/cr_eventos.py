"""CR/eventos.json: what every clip is, where it comes from, contacts, suggested face, and the draw of variants for Godot"""
import sys;sys.path.insert(0,'/home/claude/scripts')
from cr_lib import *
S,R='Capsule_Sad_','Capsule_Rest_'
T={
S+'Sit_Idle':('Sentada en el piso, rodillas arriba, antebrazos apoyados, cabeza caída; respira y suspira','82_05 (20-1500), deriva de tronco y cabeza',['pose sentada (pelvis y pies de 114_16 rehechos)','brazos sobre las rodillas','respiración','dedos'],[[0,'resignación vacía, mirada al piso'],[4.3,'angustia leve, traga'],[7.3,'suspiro, párpados pesados'],[9.5,'resignación vacía']]),
S+'Sit_Sob':('Cruza los antebrazos sobre las rodillas, esconde la cara y solloza; se recompone','79_72 (60-880), sacudidas de tronco, cuello y hombros',['brazos cruzados','inclinación del tronco','ritmo de la respiración'],[[0,'angustia, llanto contenido'],[1.2,'llanto (cara tapada)'],[6.6,'llanto que se corta, ojos húmedos'],[7.5,'resignación vacía']]),
S+'Sit_Hold_Head':('Se agarra la cabeza con las dos manos y se hamaca','79_72 (60-870), tronco y cabeza',['manos en la cabeza','vaivén lento'],[[0,'angustia'],[1.3,'angustia fuerte, ojos apretados, dientes juntos'],[5.0,'llanto contenido'],[7.2,'resignación vacía']]),
S+'Sit_Look_Out':('Levanta la vista hacia afuera, mira a un lado y al otro, la baja','82_05 (272-1960) entera: tronco, cuello y cabeza, acelerada 1,8 veces',['altura de la mirada','brazos'],[[0,'resignación vacía'],[0.8,'esperanza mínima, cejas arriba, mira afuera'],[3.2,'busca, angustia leve'],[6.0,'alivio que no llega: se apaga'],[7.2,'resignación vacía, mirada al piso']]),
S+'Sit_Sigh':('Cabeza atrás, aire, lo sostiene, suspira largo y se hunde','82_05 (1200-1680) al 50 %',['cabeza atrás y respiración'],[[0,'cansancio'],[1.5,'ojos cerrados, aire por la nariz'],[3.2,'boca entreabierta, suelta el aire'],[4.8,'resignación vacía']]),
S+'Sit_Wipe_Face':('Se seca una mejilla y la otra con la mano derecha, sorbe','79_71 (80-480) al 35 %, tronco y cabeza',['camino de la mano','sorbidas'],[[0,'llanto contenido, ojos húmedos'],[1.0,'ojos cerrados bajo la mano'],[3.9,'sorbe, labio inferior tenso'],[5.0,'resignación vacía']]),
S+'Sit_Shift_Legs':('Se le va la pierna izquierda hacia adelante, apoya la mano en el muslo; después la junta','114_16 (810-930), tiempo del pie; 82_05, tronco',['recorrido del pie','mano al muslo','pie derecho'],[[0,'resignación vacía'],[1.0,'molestia, cansancio'],[3.0,'suspiro, mirada perdida'],[5.2,'esfuerzo leve'],[6.5,'resignación vacía']]),
S+'Sit_Touch_Floor':('Baja la mano derecha al piso y arrastra la palma despacio, mirándola','82_05 (300-1100) al 30 %, tronco',['brazo derecho y arrastre (resbala a propósito entre 1,6 y 4,9 s)'],[[0,'resignación vacía'],[0.8,'mirada a la mano, ausente'],[4.0,'tristeza, cejas juntas'],[6.0,'resignación vacía']]),
S+'Sit_Down':('De parada (Idle) al piso: se agacha, apoya la mano izquierda atrás, se sienta, acomoda los pies','114_16 (335-830), cuerpo entero',['mano que apoya, puesta al alcance','pasos finales de los pies','brazos a las rodillas'],[[0,'cansancio'],[1.5,'esfuerzo'],[3.0,'suelta el aire'],[4.2,'resignación vacía']]),
S+'Stand_Up':('Del piso a parada (Idle): junta los pies, mano derecha al piso, se levanta pesada','140_09 (340-590), cuerpo entero',['mano que apoya, puesta al alcance','pies a las huellas de Idle','rodillas menos abiertas'],[[0,'resignación vacía'],[0.5,'esfuerzo, labios apretados'],[2.5,'suelta el aire, mareo leve'],[3.4,'cansancio']]),
S+'Stand_Idle':('Parada, vencida: hombros caídos, cabeza gacha, peso que cambia','111_28 (860-1905), cuerpo entero',['encorvado','respiración'],[[0,'resignación vacía, mirada al piso'],[4.5,'angustia leve'],[7.0,'resignación vacía']]),
S+'Stand_Enter':('De Idle a la postura vencida','142_05 (70-300), vaivén del tronco',['paso de una pose a la otra'],[[0,'neutra'],[0.6,'se apaga']]),
S+'Stand_Exit':('De la postura vencida a Idle','142_05 (70-250), vaivén del tronco',['paso de una pose a la otra'],[[0,'resignación vacía'],[0.6,'neutra, cansada']]),
S+'Stand_Look_Out':('Parada: levanta la vista, mira afuera a un lado y arriba, baja la cabeza con un suspiro','111_28 (580-1290), cuerpo',['mirada','respiración'],[[0,'resignación vacía'],[0.9,'esperanza mínima, mira afuera'],[3.0,'súplica, mirada arriba'],[4.3,'alivio que no llega, cierra los ojos'],[5.2,'resignación vacía']]),
S+'Lean_Glass':('Contra el vidrio: antebrazo izquierdo y frente apoyados, respira, se separa','111_28 (870-1880), vaivén del cuerpo',['inclinación, apoyo de la frente y del brazo'],[[0,'resignación vacía'],[1.5,'ojos cerrados contra el vidrio'],[3.5,'llanto contenido'],[6.0,'suspiro, abre los ojos'],[7.5,'resignación vacía']]),
S+'Give_Up':('De espaldas al vidrio: se apoya, las piernas ceden, se desliza hasta sentarse','111_28 (870-1510), vaivén; el resto a mano',['todo el descenso, pasos y palmas en el vidrio'],[[0,'angustia'],[1.2,'ojos cerrados, rendición'],[2.0,'llanto contenido'],[4.0,'resignación vacía']]),
S+'Sit_Glass_Idle':('Sentada con la espalda en el vidrio, respira y suspira','82_05 (700-2200), deriva de tronco y cabeza',['pose','respiración'],[[0,'resignación vacía'],[4.2,'suspiro largo, ojos cerrados'],[7.0,'mirada perdida']]),
S+'Glass_Up':('Se levanta empujando con las piernas y las palmas contra el vidrio','ninguna entera: es el recorrido de Give_Up al revés con otro tiempo',['todo'],[[0,'resignación vacía'],[0.8,'esfuerzo'],[3.5,'cansancio, angustia']]),
S+'Pace_L':('Arrastra los pies en círculo de 0,50 m hacia su izquierda; 4 zancadas (8 pasos) = una vuelta exacta','142_05 (caminar deprimido), cuatro zancadas seguidas y distintas',['camino curvado, tronco y cabeza adelantados al giro','2 cm más de separación de pies'],[[0,'resignación vacía, mirada al piso'],[4.5,'angustia'],[7.0,'resignación vacía']]),
S+'Pace_L_Start':('Desde el centro, primer paso dudoso y espiral hasta el círculo','142_05 (186 en adelante), su propio arranque',['camino en espiral'],[[0,'resignación vacía'],[2.0,'angustia leve']]),
S+'Pace_L_Stop':('Del círculo al centro; junta los pies','142_05, una zancada, frenada a mano',['frenada y junta de pies'],[[0,'resignación vacía'],[2.2,'suspiro']]),
S+'Pace_Line':('Ida y vuelta vencida dentro de la cápsula','143_29 (pacing) a dos tercios de velocidad, encorvada',['encorvado','escala del recorrido'],[[0,'resignación vacía'],[4.5,'angustia'],[7.5,'resignación vacía']]),
S+'Pace_Line_Start':('Del centro al recorrido de ida y vuelta','143_29, su propio arranque',['lugar y giro corregidos'],[[0,'resignación vacía']]),
S+'Pace_Line_Stop':('Del recorrido al centro, queda mirando al otro lado (180°)','143_29, final a mano',['frenada'],[[0,'resignación vacía'],[2.0,'suspiro']]),
S+'Loop_A':('Lazo listo: sentada se agarra la cabeza, se para, da una vuelta, mira afuera, vuelve a sentarse','suma de los clips de «secuencia»',['ver cada clip'],None),
R+'Idle':('Inquieta: cambia el peso, da pasitos, mira alrededor, se frota las manos','137_28 (1758-2850) cuerpo entero; frotado 80_41',['manos juntas adelante','respiración corta'],[[0,'ansiedad, mirada que salta'],[2.0,'ansiedad, labios apretados'],[4.5,'escucha algo, ojos abiertos'],[6.5,'ansiedad']]),
R+'Neck':('Se frota la nuca con la mano derecha, mira al piso','137_28 (232-700), cuerpo entero',['brazos'],[[0,'ansiedad'],[1.0,'ojos cerrados, tensión'],[3.3,'ansiedad']]),
R+'Mouth':('Nudillos en la boca, el otro brazo cruzado; mira a un lado y al otro','40_10 (70-700), cuerpo entero',['brazos'],[[0,'ansiedad'],[1.0,'preocupación, muerde los nudillos'],[3.5,'mira de golpe al otro lado, ojos abiertos'],[4.8,'ansiedad']]),
R+'Leg':('Pierna nerviosa: el talón derecho golpetea en dos tandas','40_10 (4580-5200), cuerpo',['golpeteo del talón','brazos'],[[0,'ansiedad'],[0.6,'impaciencia, mandíbula tensa'],[4.6,'ansiedad']]),
R+'Tap_Glass':('Contra el vidrio: palma izquierda apoyada, golpea con los nudillos en dos tandas, mira afuera','40_11 (10-640), cuerpo',['brazos y golpes'],[[0,'ansiedad'],[1.3,'súplica, «¿hay alguien?»'],[2.1,'espera, ojos abiertos'],[3.1,'desesperación contenida'],[4.3,'alivio que no llega'],[5.4,'ansiedad']]),
R+'Startle':('Se sobresalta, mira atrás, se queda dura, mira al otro lado, afloja','79_73 (48-470), cuerpo entero',['sacudida inicial de hombros y cabeza','manos adelante'],[[0,'sobresalto: ojos muy abiertos, boca abierta'],[0.4,'miedo, mira atrás'],[1.6,'miedo contenido, respiración corta'],[3.3,'ansiedad']]),
R+'Look_Up':('Busca una salida arriba, de un lado al otro, se rinde','40_11 (20-650), cuerpo',['mirada, brazos'],[[0,'ansiedad'],[0.8,'mira arriba, boca entreabierta, busca'],[3.9,'alivio que no llega'],[4.8,'ansiedad']]),
R+'Hug':('Se abraza, se frota los brazos, se encoge','79_68 (92-905), cuerpo',['brazos; frotado de 80_41'],[[0,'ansiedad'],[1.0,'miedo contenido, labios apretados'],[3.5,'llanto contenido'],[5.5,'ansiedad']]),
R+'Crouch':('Se agacha, mira la junta del piso con el vidrio, toca el piso, se para','139_06 (54-560), cuerpo entero',['más abajo que la captura','mano al piso'],[[0,'ansiedad'],[1.0,'concentrada, busca'],[2.5,'nada: frustración'],[4.0,'ansiedad']]),
R+'Turn_L':('Media vuelta nerviosa en el lugar hacia su izquierda (180°)','69_16 (120-640), cuerpo',['ajuste del ángulo, brazos'],[[0,'ansiedad, los ojos van primero a la izquierda']]),
R+'Turn_R':('Media vuelta nerviosa en el lugar hacia su derecha (180°)','69_18 (296-630), cuerpo',['ajuste del ángulo, brazos'],[[0,'ansiedad, los ojos van primero a la derecha']]),
R+'Pace':('Ida y vuelta nerviosa con una vuelta cerrada en el medio','143_29 (pacing, 217-961), cuerpo entero',['recorrido achicado a 0,69','cierre del lazo'],[[0,'ansiedad'],[2.2,'piensa, mirada al piso'],[4.0,'ansiedad, mira afuera'],[5.5,'impaciencia']]),
R+'Pace_Enter':('Desde el centro al primer cuadro de Pace','143_29 (6-217), su arranque',['lugar corregido'],[[0,'ansiedad']]),
R+'Pace_Exit':('De Pace al centro; queda mirando al otro lado (180°)','143_29 (217-365)',['frenada y junta de pies'],[[0,'ansiedad'],[1.6,'suelta el aire, no alcanza']]),
R+'Pace_Tight':('Vueltas cortas, amagos y cambios de idea en menos de un metro','17_02 (walk with anger, frustration, 2959-3643), cuerpo entero',['cierre del lazo'],[[0,'frustración'],[2.0,'angustia, mirada que salta'],[4.0,'frustración, dientes apretados']]),
R+'Pace_Tight_Enter':('Del centro a Pace_Tight','17_02, final de su propio lazo',['lugar y giro corregidos'],[[0,'ansiedad']]),
R+'Pace_Tight_Exit':('De Pace_Tight al centro; queda mirando a -75°','17_02, comienzo de su lazo, frenada a mano',['frenada'],[[0,'frustración'],[0.9,'ansiedad']]),
R+'Loop_A':('Lazo listo: nudillos en la boca, camina, busca arriba, se sobresalta, gira, se frota la nuca','suma de los clips de «secuencia»',['ver cada clip'],None)}
for a,b in(('Pace_R','Pace_L'),('Pace_R_Start','Pace_L_Start'),('Pace_R_Stop','Pace_L_Stop')): x=T[S+b];T[S+a]=(x[0].replace('izquierda','derecha'),x[1]+' (toma espejada)',x[2],x[3])
for a,b in(('Sit_Down_Sad','Sit_Down'),('Stand_Up_Sad','Stand_Up')): x=T[S+b];T[S+a]=(x[0].replace('(Idle)','vencida (Stand_Idle)'),x[1],x[2],x[3])
def st(k,e):
    s='Sit_Idle' if k.startswith(S+'Sit_') and 'Glass' not in k and 'Down' not in k else None
    if k.startswith(S):
        b=k[len(S):];E={'Sit_Down':('Idle','Sit_Idle'),'Sit_Down_Sad':('Stand_Idle','Sit_Idle'),'Stand_Up':('Sit_Idle','Idle'),'Stand_Up_Sad':('Sit_Idle','Stand_Idle'),'Stand_Enter':('Idle','Stand_Idle'),'Stand_Exit':('Stand_Idle','Idle'),'Give_Up':('Stand_Idle','Sit_Glass_Idle'),'Glass_Up':('Sit_Glass_Idle','Stand_Idle'),'Sit_Glass_Idle':('Sit_Glass_Idle',)*2,'Lean_Glass':('Stand_Idle',)*2,'Stand_Look_Out':('Stand_Idle',)*2,'Stand_Idle':('Stand_Idle',)*2,'Loop_A':('Sit_Idle',)*2}
        if b in E: r=E[b]
        elif b.endswith('_Start'): r=('Stand_Idle',b[:-6])
        elif b.endswith('_Stop'): r=(b[:-5],'Stand_Idle')
        elif b.startswith('Pace'): r=(b,b)
        else: r=('Sit_Idle','Sit_Idle')
        P_=S
    else:
        b=k[len(R):];P_=R;r=('Idle','Idle')
        if b.endswith('_Enter'): r=('Idle',b[:-6])
        elif b.endswith('_Exit'): r=(b[:-5],'Idle')
        elif b.startswith('Pace'): r=(b,b)
    x=r[e];return 'Idle' if x=='Idle' and P_==S else P_+x
FZ=dict(floor=('apoyo',.5),glass=('apoyo',.4),head=('roce',.15),trunk=('roce',.15),armL=('roce',.1),armR=('roce',.1),legL=('apoyo',.3),legR=('apoyo',.3),legs=('apoyo',.3),arms=('apoyo',.2))
NM=dict(hand='mano',fore='antebrazo',both='antebrazo y mano',seat='cola',head='cara');SU=dict(floor='piso',glass='vidrio',head='cabeza',trunk='cuerpo',armL='brazo izquierdo',armR='brazo derecho',legL='pierna izquierda',legR='pierna derecha',legs='rodillas',arms='brazos')
out={'_capsula':dict(radio_m=CAPR,alto_m=CAPH,centro=[0,0],punto_vidrio=[0,GLASS_Y],nota='cap0 = (x, y, giro en grados) del Root dentro de la cápsula al empezar; ejes Blender, mira a -Y, izquierda = +X'),
'_sorteo':{'resignada_sentada':{'base':S+'Sit_Idle','espera_s':[6,14],'variantes':{S+'Sit_Look_Out':3,S+'Sit_Sigh':3,S+'Sit_Hold_Head':2,S+'Sit_Sob':2,S+'Sit_Wipe_Face':2,S+'Sit_Shift_Legs':2,S+'Sit_Touch_Floor':2}},'resignada_parada':{'base':S+'Stand_Idle','espera_s':[4,9],'variantes':{S+'Stand_Look_Out':2,S+'Pace_L':2,S+'Pace_R':2,S+'Pace_Line':1,S+'Sit_Down_Sad':2}},'inquieta':{'base':R+'Idle','espera_s':[2,6],'variantes':{R+k:w for k,w in dict(Neck=2,Mouth=3,Leg=2,Look_Up=2,Hug=2,Startle=1,Crouch=1,Turn_L=1,Turn_R=1,Pace=3,Pace_Tight=3).items()}},'regla':'no repetir ninguna de las dos últimas; a cada una que sale, peso 0 dos turnos y después vuelve de a un tercio; velocidad al azar 0,94 a 1,06; Startle como mucho una vez por minuto; Wipe_Face con peso 6 justo después de Sob'}}
for k,(q,c,h,cara) in T.items():
    f=OUT+k+'.npz'
    if not os.path.exists(f): print('FALTA',k);continue
    d=np.load(f);G,H=d['G'].astype(float),d['H'].astype(float);n=len(G);P=H[:,1]-H[:,0]*0;c0=d['cap0'];ct=[]
    for a,b,part,su in json.loads(str(d['contactos'])):
        a=max(0,min(a,n-1));tipo,fz=FZ[su]
        if part in('hand','fore','both') or part[:-1] in('hand','fore','both'):
            F=full[part[-1]];_,_,p=sdepth(G,P,F,a,su,part[:-1],c0);nom=NM[part[:-1]]+(' izquierda' if part[-1]=='L' else ' derecha') if part[:-1]=='hand' else NM[part[:-1]]+(' izquierdo' if part[-1]=='L' else ' derecho')
        else: p=H[a,1]*[1,1,0] if part=='seat' else H[a,I['Head']];nom=NM[part]
        golpe=b-a==1;ct.append(dict(segundo=round(a/120,2),hasta=None if golpe else round(min(b,n-1)/120,2),parte=nom,sobre=SU[su],punto_m=[round(float(x),3) for x in p],tipo='golpe' if golpe else tipo,fuerza_sugerida=.35 if golpe else fz))
    o=dict(segundos=round((n-1)/120,3),bucle=k.endswith('Idle') or k in(S+'Loop_A',R+'Loop_A',S+'Pace_L',S+'Pace_R',S+'Pace_Line',R+'Pace',R+'Pace_Tight'),entra=st(k,0),sale=st(k,1),que_es=q,captura=c,a_mano=h,cap0=[round(float(x),3) for x in c0],avance_m=[round(float(x),3) for x in (H[-1,0]-H[0,0])[:2]],giro_inicio=round(float(d['giro_inicio']),1) if 'giro_inicio' in d else 0.,giro_fin=round(float(d['giro_fin']),1) if 'giro_fin' in d else 0.,contactos=ct,cara=cara,encadena_otro_desde_s=None)
    # from here the last pose is close enough to start another clip
    L=LOC(G);e=np.degrees(np.linalg.norm(Ro.from_matrix((tr(L[-1])[None]@L[max(0,n-120):]).reshape(-1,3,3)).as_rotvec().reshape(-1,len(N),3),axis=2)).max(1);z=np.where(e>4)[0]
    if not o['bucle']: o['encadena_otro_desde_s']=round((max(0,n-120)+(z[-1]+1 if len(z) else 0))/120,2)
    if 'secuencia' in d:
        sq=json.loads(str(d['secuencia']));o['secuencia']=sq;fa=[]
        for t,c_ in sq: fa+=[[round(t+x,2),y] for x,y in T[c_][3]]
        o['cara']=fa;o['contactos']='los de cada clip de «secuencia», sumando su segundo'
    out[k]=o
json.dump(out,open(CR+'eventos.json','w'),indent=1,ensure_ascii=False);print('clips',len(out)-2,'segundos',round(sum(v['segundos'] for k,v in out.items() if k[0]!='_'),1))
