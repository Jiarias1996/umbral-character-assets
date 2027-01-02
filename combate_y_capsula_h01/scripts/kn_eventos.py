"""times and contacts of the knife clips, measured on them -> KN/eventos.json"""
import sys;sys.path.insert(0,'/home/claude/scripts')
from kn_build import *;import json
g=np.load(OUT+'Knife_Idle.npz');GH=g['H'][0].astype(float);key=[I[b] for b in('Hips','Head','LeftHand','RightHand','LeftLowerArm','RightLowerArm','LeftFoot','RightFoot','LeftLowerLeg','RightLowerLeg')]
# que_es, apunta, fuerza 0-1, tipo, captura, a_mano, cara
HM=['dedos y agarre','orientación de la hoja (muñeca)','mirada','pies llevados a la huella de la guardia']
T=dict(
Knife_Enter=('mete la mano atrás de la cadera, saca el cuchillo y se pone en guardia',None,'CMU 56_06, 352 a 424',HM+['recorrido de la mano derecha hasta la cadera y de vuelta'],[(0,'neutra'),(.25,'tensa, cejas juntas'),(.9,'alerta, boca cerrada')]),
Knife_Idle=('espera en guardia, el cuchillo adelante y la izquierda cubriendo',None,'CMU 56_04, 226 a 356, tres vueltas de distinta velocidad y tamaño, más el vaivén de Idle (CMU 82_08)',['dedos y agarre','posición media de los brazos','respiración','dos miradas cortas al costado','pies fijos'],[(0,'alerta'),(1.9,'miedo leve, traga'),(3.4,'alerta')]),
Knife_Exit=('baja la guardia, guarda el cuchillo atrás de la cadera',None,'CMU 56_04, 3172 a 3266',HM+['recorrido de la mano derecha hasta la cadera'],[(0,'alerta'),(.5,'suelta el aire'),(1.0,'neutra')]),
Knife_Slash=('tajo de derecha a izquierda','pecho o cara',.7,'corte','CMU 56_08, 550 a 628 (golpe cruzado del actor)',HM+['la muñeca llevada más adelante en el contacto y en el seguimiento, hasta la vuelta'],[(0,'alerta'),(.2,'esfuerzo'),(.5,'esfuerzo que afloja')]),
Knife_Slash_Back=('revés, de izquierda a derecha','pecho o cuello',.55,'corte','CMU 56_08, 598 a 672 (el mismo actor, la vuelta del brazo)',HM+['la muñeca llevada más adelante en la carga y en el contacto'],[(0,'alerta'),(.25,'esfuerzo'),(.55,'alerta')]),
Knife_Stab=('puntazo recto','pecho',.8,'punta','CMU 86_06, 4424 a 4494 (directo de derecha)',HM+['altura del contacto'],[(0,'alerta'),(.2,'esfuerzo'),(.45,'alerta')]),
Knife_Stab_Up=('puntazo de abajo hacia arriba','panza',.9,'punta','CMU 14_02, 2182 a 2290 (gancho de abajo, boxeo)',HM+['la muñeca en el contacto; después sube menos que en la toma'],[(0,'alerta'),(.2,'dientes apretados'),(.55,'esfuerzo')]),
Knife_Overhead=('de arriba hacia abajo','cabeza, cuello u hombro',1.,'corte y punta','CMU 86_05, 6618 a 6740 (golpe de hacha con la derecha)',HM+['la mano más alta en la carga y más adelante en el contacto'],[(0,'alerta'),(.3,'boca abierta, grito'),(.55,'esfuerzo')]),
Knife_Lunge=('se tira adelante con un paso largo y clava','pecho o panza',1.,'punta','CMU 135_09, 236 a 370 (paso con puño de karate)',HM+['avance de la cadera y el segundo paso, con el pie izquierdo, para volver a la guardia','la muñeca en el contacto','inclinación del tronco'],[(0,'alerta'),(.3,'esfuerzo'),(.6,'miedo'),(1.0,'alerta')]),
Knife_Combo=('tajo, revés y puntazo, ritmo desparejo','pecho',.7,'corte, corte, punta','CMU 56_08, 550 a 756, toda seguida',HM+['el tercer golpe: en la toma baja el brazo, acá clava de frente (muñeca y giro de la espalda)','muñeca en los contactos'],[(0,'alerta'),(.2,'esfuerzo'),(.75,'respira, mira'),(.9,'esfuerzo'),(1.2,'alerta')]),
Knife_Desperate=('cuatro puñaladas desordenadas, en pánico; en el medio empuja con la izquierda','pecho, panza, cuello, panza',.6,'punta','CMU 79_08, 140 a 390, toda seguida (boxeo con mímica)',HM+['muñeca y altura de cada puñalada, distintas','inclinación y giro del tronco'],[(0,'miedo'),(.15,'pánico, boca abierta'),(1.0,'llanto o grito'),(1.3,'pánico'),(1.65,'miedo')]),
Knife_Stab_Grab=('agarra con la izquierda, tira y apuñala dos veces','hombro o cuello de la ropa con la izquierda; panza con el cuchillo',.9,'punta','CMU 86_06, 4396 a 4500 (directo de izquierda y de derecha); la segunda puñalada repite la primera hacia atrás y adelante',HM+['la izquierda fija donde agarra','la carga y el contacto de la derecha'],[(0,'alerta'),(.2,'esfuerzo'),(.45,'dientes apretados'),(.95,'miedo')]),
Knife_Step_Fwd=('paso adelante en guardia',None,'CMU 17_10, 2018 a 2086 (tronco); los pies van a marcas',HM+['largo y ritmo del paso'],[(0,'alerta')]),
Knife_Step_Back=('paso atrás en guardia',None,'CMU 14_01, 4700 a 4768 (tronco); los pies van a marcas',HM+['largo y ritmo del paso'],[(0,'alerta'),(.2,'miedo leve')]),
Knife_Down_Stab=('se agacha y clava hacia abajo, al rival caído','cuerpo en el piso, a unos 35 cm de alto',1.,'punta','CMU 86_06, 5952 a 6150 (golpe con los dos brazos hacia abajo)',HM+['la cadera baja 20 cm más y va adelante','el talón derecho levantado','los dos brazos en la carga y el contacto'],[(0,'miedo'),(.25,'esfuerzo'),(.6,'dientes apretados'),(1.0,'asco o angustia')]),
Knife_Threat=('agita el cuchillo de lado a lado y amaga, para mantener distancia','aire',.25,'corte leve','CMU 56_08, 604 a 770 (tronco, más lento y con ida y vuelta)',HM+['el recorrido de la mano derecha'],[(0,'miedo'),(.2,'amenaza, dientes'),(.8,'miedo'),(.95,'grito corto')]))
E={}
for k,v in T.items():
    z=np.load(OUT+k+'.npz');G,H=z['G'].astype(float),z['H'].astype(float);n=len(H);tv=z['TV'];a=v[1] is not None;q=v[0];cap,man,face=(v[4:7] if a else v[2:5]);ent,sal=('Idle','Knife_Idle') if k=='Knife_Enter' else('Knife_Idle','Idle') if k=='Knife_Exit' else('Knife_Idle',)*2
    o=dict(segundos=round((n-1)/120,3),cuadros_120=n-1,bucle=k=='Knife_Idle',avance_m=round(float(-tv[1]),3),lado_izq_m=round(float(tv[0]),3),entra=ent+' cuadro 0',sale=sal+' cuadro 0',que_es=q,captura=cap,a_mano=man,cara=[[s,e] for s,e in face])
    kn=z['knife'] if 'knife' in z.files else np.ones(n,bool)
    if not kn.all(): f=np.where(np.diff(kn.astype(int)))[0][0]+1;o['cuchillo_aparece_s' if not kn[0] else 'cuchillo_desaparece_s']=round(f/120,3)
    if k=='Knife_Stab_Grab': o['mano_izquierda']=dict(agarra_s=.24,suelta_s=.84,hueso='LeftHand',punto_m=[round(float(x),3) for x in H[30,I['LeftHand']]])
    if a:
        Tp=tip(G,H);ve=np.gradient(Tp,axis=0)*120;sp=np.linalg.norm(ve,axis=1);hip=GH[I['Hips']];C=[];hits=json.loads(str(z['hits']));ed=np.einsum('nij,j->ni',G[:,WS],ED_);bl=np.einsum('nij,j->ni',G[:,WS],BL_);dd=np.linalg.norm((H-H[:,:1]*[1,1,0])[:,key]-(GH-GH[:1]*[1,1,0])[key],axis=2).max(1)
        for s,_,f in hits:
            lo=f
            while lo>0 and f-lo<12 and np.linalg.norm(Tp[lo-1]-Tp[f])<.28: lo-=1
            hi=f
            while hi<n-1 and hi-f<10 and np.linalg.norm(Tp[hi+1]-Tp[f])<.22: hi+=1
            p=Tp[f];d=p-hip;fz=v[2];C.append(dict(segundo=round(f/120,3),cuadro=int(f),parte='punta del cuchillo' if 'punta'==v[3] or ('punta' in v[3] and f==hits[-1][2] and k=='Knife_Combo') else 'filo, último tercio',ventana_dano_s=[round(lo/120,3),round(hi/120,3)],punta_m=[round(float(x),3) for x in p],punta_en_la_ventana=[[round(float(x),3) for x in Tp[i]] for i in(lo,f,hi)],hoja_dir=[round(float(x),2) for x in bl[f]],filo_dir=[round(float(x),2) for x in ed[f]],movimiento_dir=[round(float(x),2) for x in unit(Tp[f]-Tp[max(0,f-7)])],alcance_desde_cadera_m=round(float(np.hypot(d[0],d[1])),2),altura_m=round(float(p[2]),2),velocidad_punta_max_m_s=round(float(sp[max(0,f-14):f+5].max()),1),fuerza_sugerida=fz,pausa_impacto_s=round(.03+.05*fz,3)))
        L=hits[-1][2];c=next((f for f in range(L+14,n) if dd[f]<.26),n-1);e=next((f for f in range(L+4,n) if dd[f:].max()<.07),n-1);o.update(apunta_a=v[1],contactos=C,encadena_otro_desde_s=round(c/120,3),vuelve_el_control_s=round(e/120,3))
        print(k,o['segundos'],[(x['segundo'],x['ventana_dano_s'],x['alcance_desde_cadera_m'],x['altura_m'],x['velocidad_punta_max_m_s'],x['hoja_dir'],x['filo_dir'],x['movimiento_dir']) for x in C],o['encadena_otro_desde_s'],o['vuelve_el_control_s'])
    E[k]=o
E['_ejes']='metros, ejes de Blender: mira a -Y, izquierda +X, arriba +Z, respecto del Root en el segundo 0. El filo y la hoja son direcciones unitarias en esos ejes.'
json.dump(E,open(KN+'eventos.json','w'),indent=1,ensure_ascii=False)
