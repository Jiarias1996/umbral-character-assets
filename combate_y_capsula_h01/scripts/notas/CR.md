# CR: cápsula, resignada (Capsule_Sad_*) e inquieta (Capsule_Rest_*)
48 clips en cmp/, 120 Hz. eventos.json (qué es, captura, a mano, contactos, cara, sorteo), check.json (mediciones), ref/ (captura alineada de 9 clips), ver/ (láminas de trabajo).

## Medidas de la cápsula
Arriba de cr_lib.py: CAPR=1,00 m, CAPH=2,30 m, GLASS_Y=-0,48; en cr_sad.py RC=0,50 (círculo) y en PaceJ/TightJ/LineJ `lim` (cuánto se aleja la pelvis del centro). Con medidas reales: cambiar y regenerar. cap0 de cada clip = dónde está el Root al empezar.

## Cómo encadenar
- Sentada: Sit_Down (Idle -> Sit_Idle), variantes Sit_* salen y vuelven a Sit_Idle cuadro 0, Stand_Up (-> Idle). Sit_Down deja el Root 0,32 m más atrás y Stand_Up lo devuelve al mismo punto. *_Sad es lo mismo desde/hacia la postura vencida (Stand_Idle).
- Parada vencida: Stand_Enter / Stand_Idle / Stand_Exit; Pace_*_Start arranca en el centro y Pace_*_Stop vuelve al centro.
- giro_inicio / giro_fin (grados): la pose de Idle de ese extremo está girada eso respecto del Root, que no gira (igual que los giros que ya existían). Al encadenar se suma: giro nuevo = giro - giro_inicio + giro_fin.
- Pace_L y Pace_R: 4 zancadas (8 pasos) = 360° exactos, radio de la pelvis 0,54 m.
- Contra el vidrio: Lean_Glass y Tap_Glass desde (0; -0,48); Give_Up empieza con la espalda cerca del vidrio (ver cap0), Sit_Glass_Idle, Glass_Up.

## Sorteo para Godot (pesos en eventos.json, _sorteo)
Esperar en el bucle base un tiempo al azar (sentada 6-14 s, parada 4-9 s, inquieta 2-6 s), cortar al final del bucle o fundir 0,25 s; elegir por peso sin repetir las dos últimas; la que sale queda en peso 0 dos turnos y vuelve de a un tercio; velocidad 0,94-1,06; Startle máximo una vez por minuto; Wipe_Face con más peso después de Sob.

## Fuentes (CMU, libres para juegos)
114_16 sentarse; 140_09 levantarse; 82_05 persona sentada en el piso (deriva y miradas); 79_72 llanto; 79_71 triste; 111_28 parada quieta; 142_05 caminar deprimido; 143_29 pacing; 17_02 caminar con frustración; 137_28, 40_10, 40_11 esperar; 79_73 susto; 79_68 y 80_41 frío (abrazo y frotado de manos); 139_06 agacharse; 69_16 y 69_18 girar en el lugar.

## A mano
Pose sentada, brazos de casi todas las variantes (con apoyo resuelto sobre la malla), respiración y suspiros, dedos, miradas de Look_Up y Stand_Look_Out, golpes en el vidrio, talón nervioso, Give_Up entero y Glass_Up (Give_Up al revés con otro tiempo), frenadas.

## Flojo
- Give_Up y Glass_Up son los menos capturados. Glass_Up es Give_Up invertido.
- Los muslos del traje se rozan al caminar y girar (la actriz capturada es más angosta).
- Sit_Sob: antebrazos encimados, se hunden entre sí en parte.
- El talón de la bota se hunde unos 5 mm con las rodillas muy flexionadas: es el peso del hueso de la pierna en la malla.
- Vidrio: el codo lo pasa 1,7 cm un momento en Give_Up (3,4 s) y Glass_Up (3,7 s) y 1,1 cm en Lean_Glass (6,8 s). La coleta lo pasa hasta 2,5 cm en Sit_Glass_Idle.
- Pace_Tight_Enter (0,8 s) y Pace_Tight_Exit: el pie que viaja roza el piso; son los pasajes más flojos. Conviene entrar a Pace_Tight desde Idle con un fundido de 0,3 s si molesta.
- Manos agarrándose en Rest_Idle y Rest_Leg: por momentos se separan hasta 2-3 cm mientras se frota.
- desliza_mm_cuadro en check.json incluye el pie que pasa rozando el piso; el del pie apoyado es pie_apoyado_desliza_mm_cuadro (peor: Look_Up 5,9 en un paso; el resto hasta 2,3).
- Los lazos largos son la suma de clips de la lista: se ve la misma variante que suelta.
- Sin probar en Godot.

## Regenerar
/home/claude/work/CR/job.sh "sad SITpose" "sad Sit_Idle" "sad Stand_Idle" "rest Idle" primero (las demás salen de sus poses); después cualquier función de cr_sad.py / cr_rest.py con "sad Func" o "rest Func"; los recorridos antes que sus Start/Stop/Enter/Exit; al final "sad Loop_A" y "rest Rest_Loop_A", cr_final.py (uniones exactas), c.sh (mide), cr_eventos.py, cr_ref.py. Resumen: python3 sum.py [clips]. Láminas: v.sh out.png columnas vistas WxH x0,y0,x1,y1 clip[:a-b].
