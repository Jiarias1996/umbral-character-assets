# CD · cápsula, desesperada (humano 01)
21 clips: Idle, Enter, Exit, 17 piezas sueltas y Loop_A / Loop_B. Piezas: empiezan y terminan exactas en Capsule_Desp_Idle cuadro 0 (salvo Enter desde Idle del centro y Exit hacia él).

## Cápsula supuesta
RAD=1,00 m, DIST=0,48 m (Root en VIDRIO), SKIN=1,5 mm de luz en los contactos. Arriba de `cd_lib.py`. Con las medidas reales: cambiar, regenerar Idle y después el resto. Los puntos de golpe se dan como x lateral y altura z, así que se acomodan solos a otro radio; con DIST muy distinto hay que mirar las láminas otra vez.

## Ejes
Root del clip en (0,0,0) al empezar. En las piezas, el centro de la cápsula está en (0, +DIST) del clip; `cap0`=(x,y,giro) dice dónde está ese Root en la cápsula y `cen` dónde queda el centro en ejes del clip. Solo Enter y Exit mueven el Root; en Back y Retreat se mueve el cuerpo y el Root se queda (sale y vuelve al mismo lugar).

## Método
`cd_lib.py` vidrio curvo, formas de mano, IK de brazo, camino de mano/pie (captura lejos del vidrio, exacto en el contacto, frena a velocidad completa, queda 3 a 5 cuadros, rebota unos 2 cm) · `cd_build.py` encadena tramos de captura, pies clavados, sacudón que vuelve al tronco y a la cabeza, resuelve contactos de codo/hombro/rodilla/frente moviendo pelvis y tronco, límites de muñeca y antebrazo · `cd_moves.py` las piezas · `cd_check.py` mide · `cd_eventos.py` junta eventos · `cd_ver.py` láminas rápidas sin Blender.
Regenerar: `/home/claude/bpyenv/bin/python -I cd_moves.py Idle`, después cada pieza por nombre (`Fists_Both`, `Loop_A`, ...), `cd_check.py`, `cd_eventos.py`. Un bucle tarda de 3 a 6 minutos.
ref/: la misma captura con el mismo tiempo y lugar (no en Idle, Back ni los bucles).

## Fuentes (todas CMU, uso libre en juegos)
Idle 82_16 · Enter 82_17 · Exit 82_16 · Fists_Both, Palms 80_71 (hachar leña) · Fists_Alt 80_49 y 56_08 · Hammer_R 56_08 (golpear la pared) · Hammer_L 56_02 y 56_03 espejados, 80_49 · Elbow 14_01 · Shoulder 14_03 · Kick_Front, Knee 86_06 · Kick_Side 143_24 · Push 81_11 espejada · Search 80_50 · Surrender 80_45 · Scream 80_48 · Retreat 79_74 · Back clips de giro y caminata ya hechos + 56_08 y 80_71.

## Sorteo de piezas en Godot
Variable `cansancio` 0 a 1. Cada golpe suma 0,10 (patada, hombro y empujar 0,15); Idle, Search, Surrender y Retreat restan 0,25.
1. Candidatas: todas menos las últimas tres usadas, y nunca dos de la misma familia seguidas (puños: Fists_Both, Fists_Alt, Hammer_R, Hammer_L, Palms · cuerpo: Elbow, Shoulder, Push · piernas: Kick_Front, Kick_Side, Knee · pausa: Idle, Search, Surrender, Scream, Retreat, Back).
2. Peso base: Fists_Both 3, Fists_Alt 3, Hammer_R 3, Hammer_L 3, Palms 3, Kick_Front 2, Kick_Side 1,5, Knee 1,5, Elbow 1,5, Shoulder 1,5, Push 2, Scream 2, Search 1,5, Back 0,7, Retreat 0,7, Surrender 0,5, Idle 1.
3. Golpes: peso × (1,2 − cansancio). Pausas: peso × (0,4 + 1,6 × cansancio). Surrender solo con cansancio > 0,7; después de Surrender, cansancio = 0,1 y la próxima es un golpe fuerte.
4. Velocidad de reproducción al azar 0,94 a 1,07, menos 0,08 × cansancio. Volumen y vibración = fuerza del contacto × (1,1 − 0,4 × cansancio).
5. Para no pasar por la pose quieta: desde `encadena_otro_desde_s` arrancar la pieza siguiente con mezcla de 0,20 a 0,30 s. En esa mezcla las manos pueden separarse unos centímetros del vidrio; si se ve, esperar al final de la pieza, que empalma exacto.

## A mano
Puntos de golpe, apoyos de la mano libre, formas de la mano, pasos de acomodo, pisadas de Back/Retreat/Enter/Exit, brazo plegado del codazo y del hombrazo, torsión extra del tronco, balanceo de Push, camino de las manos en Search, mirada, sacudón del impacto, respiración y cansancio de los bucles.

## Bucles
Loop_A 25,0 s: Fists_Both, Hammer_R, Kick_Front, Search, Fists_Alt, Scream, Shoulder, Palms, Surrender, Knee. Loop_B 27,2 s: Hammer_L, Palms, Push, Kick_Side, Elbow, Back, Fists_Alt, Retreat, Hammer_R, Fists_Both. Cada pieza con otro ritmo, otro lugar del golpe y otros apoyos; cansancio que sube y se corta. Los dos pasan por la pose de Idle solo en la costura.

## Medido (check.json; malla 1 de cada 2 vértices en todos los cuadros, roces 1 de cada 4 cuadros)
Puntas exactas (0,00 grados y 0,001 mm). Lo que más pasa el vidrio: 5,7 mm, la planta en Kick_Front y Loop_A. Luz piel-vidrio en los apoyos: hasta 3,9 mm (Hammer_L, palma derecha). Resbalón de una palma: hasta 2,6 mm en un cuadro (Hammer_L), 2,1 Loop_B, 1,7 Loop_A; el resto menos de 1. Pies: sin patinar, suela 1 mm sobre el piso; Back flota 12 mm un instante al cambiar de pie.

## Flojo
- Roces que quedan: brazo contra cabeza/pelo al cargar los dos puños (17 mm en Fists_Both, 43 mm en Loop_A a los 0,4 s); piernas al girar en Back (24 mm) y Loop_B (41 mm a los 11 s).
- Muñeca hasta 93 grados y antebrazo hasta 112 en Loop_B, en momentos sueltos con la palma fija. Codo casi recto en las poses estiradas (171 de flexión máxima medida en Loop_A al plegar el brazo).
- Retreat: las manos quedan al lado de la cabeza, no la aprietan. El giro de Back usa pisadas a mano.
- Codazo y hombrazo: no hay captura de eso contra una pared; tronco y piernas son de un gancho y un directo.
- Scream y Search son las de menos cuerpo capturado: tronco empujado a mano.
- Loop_A usa dos veces la misma toma (56_08, cuadro 703) en Hammer_R y Fists_Alt, y Loop_B la 56_08, cuadro 580, en Back y Hammer_R: otro lugar, ritmo y rumbo, pero la misma base.
- La cola de pelo va rígida con la cabeza. Sin probar en Godot.
- ref/ no cubre Idle, Back ni los bucles.
