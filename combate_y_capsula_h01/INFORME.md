# UMBRAL, humano 01: golpes afinados, cuchillo y cápsula

Fecha: 02/01/2027. Rama: `punos-patadas-h01`. Solo humano 01.

Dos archivos:

- `glb/humano_01_locomocion_captura.glb` **reemplaza al del mismo nombre** de `punos_patadas_h01`. Trae todo lo anterior, los golpes afinados y el cuchillo.
- `glb/humano_01_capsula.glb` es nuevo: `Idle` y los 69 movimientos de la cápsula, **con la cara ya puesta en cada uno**.

Son 31 movimientos de pelea (14 rehechos y 17 nuevos), 16 de cuchillo y 69 de cápsula. Las flechas ↻ marcan los bucles.

## 1. Golpes afinados

Qué cambió contra la versión que viste:

| | Antes | Ahora |
|---|---|---|
| Gancho, ángulo del codo | 130° | 100° |
| Gancho, giro de cadera | 25° | 45° |
| De abajo hacia arriba, giro de cadera | 58° | 74° |
| Primer golpe de los tres seguidos, alcance | 0,54 m | 0,65 m |
| Rodillazo, velocidad máxima | 3,1 m/s | 4,4 m/s |
| Directo de derecha, giro del pie de atrás | 10° | 27° |

- La guardia es menos prolija y los hombros están más tensos.
- **Cada golpe tiene una versión `_Impact`**, que frena contra un cuerpo y rebota. Es idéntica a la común hasta el contacto: si acierta, cambiás a esa en el mismo cuadro; si falla, seguís con la común.
- Nuevos: pasos en guardia en las cuatro direcciones, cubrirse y esquivar hacia atrás.

| Movimiento | Qué hace | Dura | CMU |
|---|---|---|---|
| `Fight_Block` | se cubre con los dos antebrazos, aguanta el golpe y vuelve | 0,77 s | 14_03 |
| `Fight_Dodge_Back` | se echa atrás con las manos en la cara, sin mover los pies de lugar | 0,80 s | 13_18 |
| `Fight_Enter` | se pone en guardia | 0,70 s | 56_06 |
| `Fight_Exit` | baja la guardia | 0,87 s | 56_04 |
| `Fight_Idle` ↻ | espera en guardia, asustada | 2,77 s | 56_04 |
| `Fight_Step_Back` | paso atrás en guardia | 0,47 s | 14_01 |
| `Fight_Step_Fwd` | paso adelante en guardia | 0,45 s | 14_02 |
| `Fight_Step_Left` | paso a su izquierda | 0,47 s | 14_03 |
| `Fight_Step_Right` | paso a su derecha | 0,47 s | 14_03 |
| `Kick_Front` | patada de frente a la panza | 0,95 s | 86_06 |
| `Kick_Low` | patada baja, a la rodilla o la canilla | 0,87 s | 143_24 |
| `Kick_Round` | patada de costado | 1,03 s | 86_08 |
| `Kick_Shove` | empuja con el pie para sacárselo de encima | 1,07 s | 143_24 |
| `Knee_Strike` | agarra, tira hacia abajo y da un rodillazo | 0,83 s | 86_06 |
| `Punch_Combo` | derecha, izquierda, derecha | 0,95 s | 14_01 |
| `Punch_Cross` | directo de derecha, con el cuerpo | 0,75 s | 14_03 |
| `Punch_Desperate` | se tira encima sin guardia | 1,03 s | 76_02 |
| `Punch_Hook` | gancho de izquierda a la cara | 0,78 s | 14_01 |
| `Punch_Jab` | directo de izquierda, corto y rápido | 0,55 s | 14_03 |
| `Punch_Uppercut` | de abajo hacia arriba | 0,85 s | 14_03 |

Además, 11 versiones `_Impact`, de igual duración.

**Cambió el primer cuadro de `Fight_Idle`.** Los golpes de esta entrega no se mezclan con los de la anterior.

## 2. Cuchillo

| Movimiento | Qué hace | Dura | CMU |
|---|---|---|---|
| `Knife_Enter` | mete la mano atrás de la cadera, saca el cuchillo y se pone en guardia | 0,93 s | 56_06 |
| `Knife_Idle` ↻ | espera en guardia, el cuchillo adelante y la izquierda cubriendo | 5,20 s | 56_04, 82_08 |
| `Knife_Exit` | baja la guardia, guarda el cuchillo atrás de la cadera | 1,10 s | 56_04 |
| `Knife_Slash` | tajo de derecha a izquierda | 0,73 s | 56_08 |
| `Knife_Slash_Back` | revés, de izquierda a derecha | 0,78 s | 56_08 |
| `Knife_Stab` | puntazo recto | 0,73 s | 86_06 |
| `Knife_Stab_Up` | puntazo de abajo hacia arriba | 0,82 s | 14_02 |
| `Knife_Overhead` | de arriba hacia abajo | 0,83 s | 86_05 |
| `Knife_Lunge` | se tira adelante con un paso largo y clava | 1,22 s | 135_09 |
| `Knife_Combo` | tajo, revés y puntazo, ritmo desparejo | 1,40 s | 56_08 |
| `Knife_Desperate` | cuatro puñaladas desordenadas, en pánico | 1,93 s | 79_08 |
| `Knife_Stab_Grab` | agarra con la izquierda, tira y apuñala dos veces | 1,27 s | 86_06 |
| `Knife_Step_Fwd` | paso adelante en guardia | 0,77 s | 17_10 |
| `Knife_Step_Back` | paso atrás en guardia | 0,80 s | 14_01 |
| `Knife_Down_Stab` | se agacha y clava hacia abajo, al rival caído | 1,53 s | 86_06 |
| `Knife_Threat` | agita el cuchillo de lado a lado y amaga, para mantener distancia | 1,63 s | 56_08 |

El cuchillo es un modelo de prueba, en `glb/cuchillo_de_prueba.glb`. Se cuelga de `WeaponSocket_R` sin ajustar nada.

## 3. Cápsula

**No tengo las medidas de tu cápsula.** Supuse un cilindro de 2 m de diámetro por dentro y 2,3 m de alto. Si la tuya es otra, pasame las medidas y lo regenero: los golpes tienen que llegar justo al vidrio.

### Desesperada

Diecinueve piezas que salen y vuelven a la misma pose, para que el juego las sortee, y dos bucles largos ya armados. Dentro de cada bucle ningún golpe se repite igual.

| Movimiento | Qué hace | Dura | CMU |
|---|---|---|---|
| `Capsule_Desp_Back` | se da vuelta, golpea el vidrio de atrás y vuelve | 6,66 s | 56_08, 80_71 |
| `Capsule_Desp_Elbow` | codazo con la izquierda | 1,77 s | 14_01 |
| `Capsule_Desp_Enter` | del centro al vidrio | 2,08 s | 82_17 |
| `Capsule_Desp_Exit` | del vidrio al centro | 2,16 s | 82_16 |
| `Capsule_Desp_Fists_Alt` | cinco puños alternados, ritmo desparejo | 2,36 s | 80_49, 56_08 |
| `Capsule_Desp_Fists_Both` | tres mazazos con los dos puños | 2,62 s | 80_71 |
| `Capsule_Desp_Hammer_L` | tres mazazos con la izquierda, la derecha cambia de apoyo | 2,04 s | 56_02, 56_03, 80_49 |
| `Capsule_Desp_Hammer_R` | dos mazazos con la derecha, la izquierda apoyada | 2,17 s | 56_08 |
| `Capsule_Desp_Idle` ↻ | bucle: apoyada en el vidrio, agitada, mira a los costados | 6,21 s | 82_16 |
| `Capsule_Desp_Kick_Front` | patada con la planta derecha | 2,17 s | 86_06 |
| `Capsule_Desp_Kick_Side` | patada de costado con la izquierda | 2,33 s | 143_24 |
| `Capsule_Desp_Knee` | rodillazo derecho con las manos apoyadas | 1,88 s | 86_06 |
| `Capsule_Desp_Loop_A` ↻ | bucle largo: Fists_Both, Hammer_R, Kick_Front, Search, Fists_Alt, Scream, Shoulder, Palms, Surrender, Knee | 25,00 s | 80_71, 56_08, 86_06, 80_50, 80_49, 80_48, 14_03, 80_45 |
| `Capsule_Desp_Loop_B` ↻ | bucle largo: Hammer_L, Palms, Push, Kick_Side, Elbow, Back, Fists_Alt, Retreat, Hammer_R, Fists_Both | 27,18 s | 56_02, 56_03, 80_49, 80_71, 81_11, 143_24, 14_01, 56_08, 79_74 |
| `Capsule_Desp_Palms` | tres palmadas dobles, los dedos llegan después | 2,17 s | 80_71 |
| `Capsule_Desp_Push` | empuja con las dos manos y todo el cuerpo, tres veces | 3,49 s | 81_11 |
| `Capsule_Desp_Retreat` | retrocede agarrándose la cabeza, se dobla y vuelve | 4,66 s | 79_74 |
| `Capsule_Desp_Scream` | grita hacia afuera con las manos en el vidrio | 3,49 s | 80_48 |
| `Capsule_Desp_Search` | recorre el vidrio con las dos manos buscando una junta y prueba dos veces | 5,16 s | 80_50 |
| `Capsule_Desp_Shoulder` | toma medio paso y carga con el hombro derecho | 2,08 s | 14_03 |
| `Capsule_Desp_Surrender` | apoya la frente y las manos, se rinde, y vuelve | 4,66 s | 80_45 |

### Resignada

| Movimiento | Qué hace | Dura | CMU |
|---|---|---|---|
| `Capsule_Sad_Sit_Idle` ↻ | sentada en el piso, rodillas arriba, antebrazos apoyados, cabeza caída | 11,00 s | 82_05 |
| `Capsule_Sad_Sit_Sob` | cruza los antebrazos sobre las rodillas, esconde la cara y solloza | 8,16 s | 79_72 |
| `Capsule_Sad_Sit_Hold_Head` | se agarra la cabeza con las dos manos y se hamaca | 8,49 s | 79_72 |
| `Capsule_Sad_Sit_Look_Out` | levanta la vista hacia afuera, mira a un lado y al otro, la baja | 7,83 s | 82_05 |
| `Capsule_Sad_Sit_Sigh` | cabeza atrás, aire, lo sostiene, suspira largo y se hunde | 6,33 s | 82_05 |
| `Capsule_Sad_Sit_Wipe_Face` | se seca una mejilla y la otra con la mano derecha, sorbe | 5,99 s | 79_71 |
| `Capsule_Sad_Sit_Shift_Legs` | se le va la pierna izquierda hacia adelante, apoya la mano en el muslo | 7,49 s | 114_16, 82_05 |
| `Capsule_Sad_Sit_Touch_Floor` | baja la mano derecha al piso y arrastra la palma despacio, mirándola | 7,33 s | 82_05 |
| `Capsule_Sad_Sit_Down` | de parada (Idle) al piso: se agacha, apoya la mano izquierda atrás, se sienta, acomoda los pies | 5,17 s | 114_16 |
| `Capsule_Sad_Stand_Up` | del piso a parada (Idle): junta los pies, mano derecha al piso, se levanta pesada | 3,92 s | 140_09 |
| `Capsule_Sad_Stand_Idle` ↻ | parada, vencida: hombros caídos, cabeza gacha, peso que cambia | 8,33 s | 111_28 |
| `Capsule_Sad_Stand_Enter` | de Idle a la postura vencida | 1,57 s | 142_05 |
| `Capsule_Sad_Stand_Exit` | de la postura vencida a Idle | 1,24 s | 142_05 |
| `Capsule_Sad_Stand_Look_Out` | parada: levanta la vista, mira afuera a un lado y arriba, baja la cabeza con un suspiro | 5,99 s | 111_28 |
| `Capsule_Sad_Lean_Glass` | contra el vidrio: antebrazo izquierdo y frente apoyados, respira, se separa | 8,49 s | 111_28 |
| `Capsule_Sad_Give_Up` | de espaldas al vidrio: se apoya, las piernas ceden, se desliza hasta sentarse | 5,33 s | 111_28 |
| `Capsule_Sad_Sit_Glass_Idle` ↻ | sentada con la espalda en el vidrio, respira y suspira | 10,00 s | 82_05 |
| `Capsule_Sad_Glass_Up` | se levanta empujando con las piernas y las palmas contra el vidrio | 4,60 s | los de cada pieza |
| `Capsule_Sad_Pace_L` ↻ | arrastra los pies en círculo de 0,50 m hacia su izquierda | 9,00 s | 142_05 |
| `Capsule_Sad_Pace_L_Start` | desde el centro, primer paso dudoso y espiral hasta el círculo | 4,54 s | 142_05 |
| `Capsule_Sad_Pace_L_Stop` | del círculo al centro | 2,99 s | 142_05 |
| `Capsule_Sad_Pace_Line` ↻ | ida y vuelta vencida dentro de la cápsula | 9,33 s | 143_29 |
| `Capsule_Sad_Pace_Line_Start` | del centro al recorrido de ida y vuelta | 2,35 s | 143_29 |
| `Capsule_Sad_Pace_Line_Stop` | del recorrido al centro, queda mirando al otro lado (180°) | 3,23 s | 143_29 |
| `Capsule_Sad_Loop_A` ↻ | lazo listo: sentada se agarra la cabeza, se para, da una vuelta, mira afuera, vuelve a sentarse | 40,10 s | los de cada pieza |
| `Capsule_Sad_Pace_R` ↻ | arrastra los pies en círculo de 0,50 m hacia su derecha | 9,00 s | 142_05 |
| `Capsule_Sad_Pace_R_Start` | desde el centro, primer paso dudoso y espiral hasta el círculo | 4,54 s | 142_05 |
| `Capsule_Sad_Pace_R_Stop` | del círculo al centro | 2,99 s | 142_05 |
| `Capsule_Sad_Sit_Down_Sad` | de parada vencida (Stand_Idle) al piso: se agacha, apoya la mano izquierda atrás, se sienta, acomoda los pies | 5,17 s | 114_16 |
| `Capsule_Sad_Stand_Up_Sad` | del piso a parada vencida (Stand_Idle): junta los pies, mano derecha al piso, se levanta pesada | 3,92 s | 140_09 |

### Inquieta

| Movimiento | Qué hace | Dura | CMU |
|---|---|---|---|
| `Capsule_Rest_Idle` ↻ | inquieta: cambia el peso, da pasitos, mira alrededor, se frota las manos | 8,67 s | 137_28, 80_41 |
| `Capsule_Rest_Neck` | se frota la nuca con la mano derecha, mira al piso | 4,58 s | 137_28 |
| `Capsule_Rest_Mouth` | nudillos en la boca, el otro brazo cruzado | 5,83 s | 40_10 |
| `Capsule_Rest_Leg` | pierna nerviosa: el talón derecho golpetea en dos tandas | 5,17 s | 40_10 |
| `Capsule_Rest_Tap_Glass` | contra el vidrio: palma izquierda apoyada, golpea con los nudillos en dos tandas, mira afuera | 6,33 s | 40_11 |
| `Capsule_Rest_Startle` | se sobresalta, mira atrás, se queda dura, mira al otro lado, afloja | 4,33 s | 79_73 |
| `Capsule_Rest_Look_Up` | busca una salida arriba, de un lado al otro, se rinde | 5,50 s | 40_11 |
| `Capsule_Rest_Hug` | se abraza, se frota los brazos, se encoge | 6,83 s | 79_68 |
| `Capsule_Rest_Crouch` | se agacha, mira la junta del piso con el vidrio, toca el piso, se para | 4,91 s | 139_06 |
| `Capsule_Rest_Turn_L` | media vuelta nerviosa en el lugar hacia su izquierda (180°) | 2,50 s | 69_16 |
| `Capsule_Rest_Turn_R` | media vuelta nerviosa en el lugar hacia su derecha (180°) | 2,18 s | 69_18 |
| `Capsule_Rest_Pace` ↻ | ida y vuelta nerviosa con una vuelta cerrada en el medio | 6,50 s | 143_29 |
| `Capsule_Rest_Pace_Enter` | desde el centro al primer cuadro de Pace | 1,82 s | 143_29 |
| `Capsule_Rest_Pace_Exit` | de Pace al centro | 2,28 s | 143_29 |
| `Capsule_Rest_Pace_Tight` ↻ | vueltas cortas, amagos y cambios de idea en menos de un metro | 6,00 s | 17_02 |
| `Capsule_Rest_Pace_Tight_Enter` | del centro a Pace_Tight | 0,83 s | 17_02 |
| `Capsule_Rest_Pace_Tight_Exit` | de Pace_Tight al centro | 1,49 s | 17_02 |
| `Capsule_Rest_Loop_A` ↻ | lazo listo: nudillos en la boca, camina, busca arriba, se sobresalta, gira, se frota la nuca | 33,35 s | los de cada pieza |

### La cara

Seis expresiones nuevas: tristeza, resignación, angustia, llanto, ansiedad y grito pidiendo ayuda. Están adentro de cada movimiento de la cápsula, siguiendo cada gesto, y también sueltas, en los dos archivos.

## 4. Qué es captura y qué está hecho a mano

- **Captura:** el cuerpo de casi todo, siempre de personas reales de CMU. La toma de cada uno está en las tablas.
- **A mano:** toda la cara, los dedos, el agarre del cuchillo, dónde toca cada mano o pie el vidrio, lo que pasa después del contacto en las versiones `_Impact`, la pose sentada con los brazos sobre las rodillas, casi todos los brazos de las variantes sentadas e inquietas, y la respiración.
- **No hay capturas libres de alguien con un cuchillo ni encerrado en una cápsula.** El cuchillo sale de golpes de boxeo, de hacha y de mímica. Los golpes al vidrio, de gente que golpea una pared, hacha leña o empuja.
- Casi por completo a mano: `Capsule_Sad_Give_Up` y `Capsule_Sad_Glass_Up`, que es el mismo recorrido al revés.

## 5. Comprobado

- 232 uniones entre movimientos: 0,001 mm y 0,015° de diferencia como máximo.
- Los 189 movimientos anteriores que no eran de pelea quedaron idénticos, dato por dato.
- El vidrio no se atraviesa más de 6 mm en la desesperada.
- La hoja del cuchillo nunca toca su propio cuerpo.
- El validador de Khronos da 0 errores en los dos archivos.

## 6. Qué queda flojo

- Lo revisé por láminas y mediciones, no viéndolo en movimiento. **Nada se probó en Godot.**
- **Pelea:** `Punch_Desperate` sigue muy retocado. El gancho se prepara con el brazo abierto y avisa. El rodillazo sigue siendo moderado.
- **Cuchillo:** el revés es más lento que el tajo. El tercer golpe de `Knife_Combo` y el segundo paso de `Knife_Lunge` están muy retocados. En `Knife_Stab_Grab`, la segunda puñalada repite la primera. El modelo no tiene funda: la mano va a la cadera.
- **Desesperada:** en `Retreat`, las manos quedan al lado de la cabeza y no la aprietan. El codazo y el hombrazo tienen el brazo a mano. Al cargar los dos puños, un brazo roza la cabeza. En `Back`, las piernas se tocan un instante al girar.
- **Resignada:** el codo pasa el vidrio 17 mm en `Give_Up` y `Glass_Up`, y la cola de pelo 25 mm sentada contra el vidrio. Al taparse la cara, los antebrazos se hunden un poco entre sí, y al agarrarse la cabeza el brazo entra 45 mm en la campera o el pelo.
- **Inquieta:** al frotarse, las manos se separan por momentos 2 o 3 cm. En `Pace_Tight_Enter` y `Pace_Tight_Exit`, un pie roza el piso.
- No hay lágrimas: la cara llora sin agua. Y como la resignada va con la cabeza gacha, la cara se ve poco: conviene una cámara baja.
- La cola de pelo va rígida con la cabeza.

## 7. Para pasarlos a los otros humanos

- `datos/clips/*.npz`: los 116 movimientos a 120 Hz.
- `scripts/`: cómo se hicieron. `p2_` son los golpes, `kn_` el cuchillo, `cd_` la desesperada, `cr_` la resignada y la inquieta, `cc_` la cara y las correcciones.
- Con otro cuerpo hay que rehacer las huellas de los pies, los contactos con el vidrio y con el propio cuerpo, y el agarre.

## 8. Archivos

- `videos/humano01_combate_y_capsula.mp4`.
- `img/`: los ataques con cuchillo en el contacto y las seis caras nuevas.
- `COMO_USARLO_EN_GODOT.md`, con la regla para sortear los movimientos sin que se repitan.
- `datos/eventos.json` y `datos/eventos_capsula.json`: contactos con segundo, punto y fuerza, para sonidos, daño y vibración.
- `blender/`: los dos archivos. En el de la cápsula, la cara está en acciones sueltas; la que va adentro de cada movimiento está en el GLB.
- `MOVIMIENTOS_FALTANTES.md` y `LICENCIAS.md`.
