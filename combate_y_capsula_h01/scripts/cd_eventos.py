"""eventos.json de todas las piezas: contactos medidos + expresiones sugeridas"""
import json,glob,os
CD='/home/claude/work/CD/'
Q=dict(
 Idle=('bucle: apoyada en el vidrio, agitada, mira a los costados',['los dos apoyos que se mueven de lugar','mirada a los costados','respiración agitada'],[[0,'miedo, respira por la boca'],[1.0,'miedo, busca a la izquierda'],[2.3,'angustia'],[3.1,'miedo, busca a la derecha'],[4.6,'angustia, mira hacia arriba'],[5.6,'miedo']]),
 Enter=('del centro al vidrio',['pisadas','apoyo de la mano izquierda'],[[0,'inquietud'],[.7,'miedo'],[1.0,'miedo fuerte']]),
 Exit=('del vidrio al centro',['pisadas'],[[0,'miedo'],[.5,'angustia contenida'],[1.6,'inquietud']]),
 Fists_Both=('tres mazazos con los dos puños',['manos llevadas al punto del vidrio','freno y rebote'],[[0,'miedo'],[.3,'esfuerzo, dientes apretados'],[.68,'grito'],[1.0,'esfuerzo'],[1.38,'grito'],[1.95,'angustia'],[2.3,'miedo']]),
 Fists_Alt=('cinco puños alternados, ritmo desparejo',['tronco enderezado unos grados','freno y rebote'],[[0,'miedo'],[.35,'esfuerzo'],[.7,'grito sostenido'],[1.5,'angustia'],[1.9,'miedo']]),
 Palms=('tres palmadas dobles, los dedos llegan después',['retardo entre manos','dedos'],[[0,'miedo'],[.45,'grito: auxilio'],[1.1,'angustia'],[1.45,'grito'],[1.8,'miedo']]),
 Hammer_R=('dos mazazos con la derecha, la izquierda apoyada',['mano izquierda fija'],[[0,'miedo'],[.35,'esfuerzo'],[.62,'bronca'],[1.0,'angustia'],[1.35,'grito'],[1.7,'angustia']]),
 Hammer_L=('tres mazazos con la izquierda, la derecha cambia de apoyo',['apoyos de la mano derecha'],[[0,'miedo'],[.3,'esfuerzo'],[.55,'bronca'],[1.1,'grito'],[1.6,'angustia']]),
 Elbow=('codazo con la izquierda',['brazo plegado (direcciones a mano)','torsión extra del tronco'],[[0,'miedo'],[.35,'esfuerzo'],[.67,'grito corto'],[.95,'dolor'],[1.4,'miedo']]),
 Shoulder=('toma medio paso y carga con el hombro derecho',['brazo derecho plegado','pasos','torsión extra del tronco'],[[0,'miedo'],[.3,'decisión'],[.6,'esfuerzo'],[.87,'grito'],[1.05,'dolor'],[1.6,'angustia']]),
 Kick_Front=('patada con la planta derecha',['paso atrás previo','pie llevado al punto del vidrio'],[[0,'miedo'],[.35,'esfuerzo'],[.77,'grito'],[1.1,'angustia'],[1.7,'miedo']]),
 Kick_Side=('patada de costado con la izquierda',['paso de apoyo','pie llevado al punto del vidrio'],[[0,'miedo'],[.4,'esfuerzo'],[.83,'grito'],[1.2,'bronca'],[1.9,'miedo']]),
 Knee=('rodillazo derecho con las manos apoyadas',['manos fijas','paso previo'],[[0,'miedo'],[.35,'esfuerzo'],[.7,'grito corto'],[.95,'dolor'],[1.4,'miedo']]),
 Push=('empuja con las dos manos y todo el cuerpo, tres veces',['los tres empujes (balanceo de pelvis y tronco)','paso atrás'],[[0,'miedo'],[.6,'esfuerzo máximo'],[1.25,'toma aire'],[1.5,'esfuerzo máximo'],[2.05,'toma aire'],[2.3,'grito de esfuerzo'],[2.8,'angustia']]),
 Search=('recorre el vidrio con las dos manos buscando una junta y prueba dos veces',['recorrido de las manos','mirada'],[[0,'miedo'],[.5,'concentración ansiosa'],[3.3,'duda'],[3.5,'esperanza'],[3.85,'angustia']]),
 Surrender=('apoya la frente y las manos, se rinde, y vuelve',['frente llevada al vidrio','la mano izquierda baja resbalando'],[[0,'miedo'],[.6,'angustia'],[1.2,'llanto, ojos cerrados'],[3.3,'angustia'],[3.9,'miedo']]),
 Scream=('grita hacia afuera con las manos en el vidrio',['empujes del tronco en cada grito','apoyos'],[[0,'miedo'],[.45,'toma aire'],[.68,'grito largo'],[1.45,'toma aire'],[1.75,'grito más fuerte'],[2.6,'angustia'],[3.1,'miedo']]),
 Back=('se da vuelta, golpea el vidrio de atrás y vuelve',['pisadas y camino de la pelvis','apoyos'],[[0,'miedo'],[.3,'alarma'],[1.6,'miedo'],[2.0,'esfuerzo'],[2.2,'grito'],[2.75,'grito'],[3.1,'angustia, escucha'],[3.9,'miedo'],[5.5,'angustia']]),
 Retreat=('retrocede agarrándose la cabeza, se dobla y vuelve',['pisadas'],[[0,'miedo'],[.5,'angustia'],[1.1,'desesperación, ojos cerrados'],[2.2,'llanto'],[2.7,'miedo, busca'],[3.5,'angustia'],[4.0,'miedo']]))
PISA=dict(Kick_Front=1.70,Kick_Side=1.87,Knee=1.40,Shoulder=1.68,Elbow=1.36,Push=3.15,Surrender=4.07,Retreat=4.34,Back=5.55)
E={}
for f in sorted(glob.glob(CD+'ev/*.json')):
    k=os.path.basename(f)[:-5];d=json.load(open(f));s=k[13:]
    if s.startswith('Loop'):
        ca=[]
        for j,(nm,T,v) in enumerate(d['plan']):
            fin=d['plan'][j+1][1]/120 if j+1<len(d['plan']) else d['segundos'];pr=Q[nm[13:]][2]
            ca+=[[round(T/120+t/v,2),x] for t,x in pr if T/120+t/v<fin-.15 and not(j and t==0)]
        q=('bucle largo: '+', '.join(p[0][13:] for p in d['plan']),['todo lo a mano de cada pieza','cansancio (altura de pelvis, tronco vencido, respiración)','mezclas entre piezas'],ca)
    else: q=Q[s]
    lp=s=='Idle' or s.startswith('Loop');o=dict(segundos=d['segundos'],bucle=lp,entra='Idle (centro)' if s=='Enter' else 'Capsule_Desp_Idle cuadro 0',sale='Idle (centro)' if s=='Exit' else 'Capsule_Desp_Idle cuadro 0',que_es=q[0],captura=d.get('captura'),a_mano=q[1],contactos=d['contactos'],cara=q[2])
    if 'nota' in d: o['nota']=d['nota']
    if not lp and s not in('Enter','Exit'):
        h=[c['s'] for c in d['contactos'] if c['fuerza']>.4] or [c['s'] for c in d['contactos']];o['encadena_otro_desde_s']=round(max(PISA.get(s,0),min(max(h)+.35,d['segundos']-.25)),2)      # nunca con un pie en el aire
    E[k]=o
json.dump(E,open(CD+'eventos.json','w'),ensure_ascii=False,indent=1);print(len(E),'clips',sum(len(v['contactos']) for v in E.values()),'contactos')
