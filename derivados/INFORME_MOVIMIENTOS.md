# UMBRAL · Set completo de movimientos

Esta etapa suma a los 19 personajes todo lo que faltaba además de caminar: agacharse, moverse de costado y hacia atrás, correr, golpear y usar pistola y escopeta en los humanos, y un set de movimientos y ataques propio para cada robot. Qué hace cada uno está en [DESGLOSE_MOVIMIENTOS.md](DESGLOSE_MOVIMIENTOS.md).

## Qué hay en la rama
- `humanos/NN_rig.glb`: los 14 humanos con 26 acciones cada uno y dos anclajes de armas (`WeaponSocket_R` y `WeaponSocket_L`).
- `robots/NN_rig.glb`: los 5 robots con sus movimientos y ataques (8 a 10 acciones cada uno).
- `renders/movimientos/`: un GIF por robot, un GIF del humano 01 con todas sus acciones y una hoja que compara a los 14 humanos en las mismas acciones.
- `reportes/humanos/NN/` y `reportes/robots/NN/`: las mediciones de cada acción (`*_acciones.json`, `penetracion.json`).
- `pipeline/`: los scripts para regenerar todo (`build_human2.sh`, `anim_legged2.py`, `anim_robot2.py`, `anim_tank2.py`).

## Cómo está hecho
- **Pies:** todas las acciones de desplazamiento usan IK de piernas con los pies bloqueados en el piso, tanto hacia adelante como hacia atrás y de costado. Al caminar de costado, los pies nunca se cruzan: se mantiene una separación mínima según el largo del paso.
- **Brazos y armas:** los golpes y las armas usan IK de brazos. La escopeta se apoya con la culata en el hombro y la mano izquierda va al guardamanos. En la pistola, la mano izquierda envuelve a la derecha. Las manos se ubican a partir de la posición del arma, así que el agarre queda igual en los 14 humanos aunque cambie su tamaño.
- **Estilo propio:** cada humano tiene su velocidad, largo de paso, inclinación, balanceo de brazos, rebote y apertura de piernas (`pipeline/estilos_humanos.json`). Por eso no hay dos que se muevan igual.
- **Contextura:** los brazos al correr y las armas se separan más del cuerpo en los personajes más anchos o con más volumen en el pecho, y el agacharse se ajusta al largo de las piernas.
- **Robots:** cada robot usa su propio cuerpo para atacar. Las patas pisan con IK también al girar en el lugar y al ir de costado.

## Arreglos en personajes de la etapa anterior
- **Humanos 07, 10 y 13:** la malla original trae las piernas pegadas (en el 13 de la entrepierna al tobillo, en el 10 debajo de la rodilla, en el 07 en los tobillos). Al separar las piernas, la tela se estiraba como una membrana. Corté la franja que une las piernas y tapé el corte en cada pierna. Esto cambia también sus GLB de la etapa anterior, para bien.
- **Humano 13:** la cadera había quedado muy baja (a 51 cm del piso), porque las piernas pegadas confundían la detección. Ahora está a la altura correcta y la rodilla dobla donde corresponde.

## Pruebas
Cada acción se revisó cuadro por cuadro. Las versiones `_InPlace` no se cuentan en el patinaje porque ahí los pies se deslizan a propósito.

| Humano | Acciones | Patinaje máx. (mm) | Dedos: peor acción | Agarres de armas | Choques de brazos o piernas (>10 mm) |
|---|---|---|---|---|---|
| 01 | 26 | 1.0 | Guard: 1 vért., 2.2 mm | 0 vért., 0 mm | ninguno |
| 02 | 26 | 3.8 | Guard: 21 vért., 13.0 mm | 15 vért., 6.5 mm | ninguno |
| 03 | 26 | 2.0 | Guard: 1 vért., 2.9 mm | 0 vért., 0 mm | ninguno |
| 04 | 26 | 1.7 | Guard: 10 vért., 6.9 mm | 0 vért., 0 mm | ninguno |
| 05 | 26 | 2.1 | Guard: 14 vért., 5.1 mm | 4 vért., 2.8 mm | ninguno |
| 06 | 26 | 3.4 | Guard: 6 vért., 6.3 mm | 0 vért., 0 mm | ninguno |
| 07 | 26 | 2.3 | Guard: 4 vért., 4.1 mm | 1 vért., 1.9 mm | ninguno |
| 08 | 26 | 3.0 | Run: 3 vért., 2.4 mm | 0 vért., 0 mm | ninguno |
| 09 | 26 | 3.9 | Guard: 5 vért., 3.6 mm | 0 vért., 0 mm | Shotgun_Fire (11 vért.) |
| 10 | 26 | 3.8 | Guard: 2 vért., 3.2 mm | 0 vért., 0 mm | ninguno |
| 11 | 26 | 2.7 | Guard: 6 vért., 8.5 mm | 0 vért., 0 mm | ninguno |
| 12 | 26 | 1.7 | Guard: 7 vért., 8.5 mm | 0 vért., 0 mm | ninguno |
| 13 | 26 | 1.0 | Guard: 6 vért., 3.6 mm | 1 vért., 1.2 mm | Walk_Back (22 vért.), Walk (11 vért.) |
| 14 | 26 | 1.0 | Run: 7 vért., 3.2 mm | 4 vért., 2.9 mm | ninguno |

| Robot | Acciones | Patinaje máx. (mm, sin InPlace) | Choques nuevos entre piezas |
|---|---|---|---|
| 01 | 9 | 1.7 | ninguno |
| 02 | 9 | 8.0 | Pincer_Snap (212, ClawLeft con ClawRight), Lunge (202, ClawLeft con ClawRight), Strafe_Left (132, ClawLeft con ClawRight), Strafe_Right (98, ClawLeft con ClawRight) |
| 03 | 10 | 0.0 | Ground_Pound (470, LegRightFoot con RightLowerArm), Anchor_Slam (296, LegRightFoot con RightLowerArm), Turn_Left (164, LegRightFoot con RightLowerArm), Anchor_Swing (150, LegRightFoot con RightLowerAr |
| 04 | 9 | 3.5 | ninguno |
| 05 | 8 | no aplica (orugas) | ninguno |

**Cómo leer la tabla:**
- **Dedos:** son vértices de un dedo que entran en otro dedo de la misma mano, descontando lo que ya se tocaba en la pose de reposo. Con menos de 10 mm no se nota.
- **Choques de brazos o piernas:** cuenta los vértices del antebrazo, la mano o la pierna que entran más de 10 mm en el torso o en la otra pierna. Por debajo de 10 vértices es roce de ropa y no lo listo.

## Límites que quedan
- **Humano 02:** la mano derecha trae el anular y el meñique pegados en la malla original. En el puño cerrado se meten hasta 13 mm y en los agarres hasta 6,5 mm. Bajé el agarre de sus armas para que no empeore.
- **Humano 09:** al disparar la escopeta, el codo derecho roza el peto durante un instante.
- **Humano 13:** al caminar hacia atrás, las piernas rozan en la parte interna del muslo.
- **Robot 02:** las pinzas chocan entre sí al cerrarse, que es lo buscado, y también se tocan un instante al ir de costado o al lanzarse.
- **Robot 03:** el cañón largo del brazo derecho roza el pie derecho en casi todas las acciones. Pasaba igual en la etapa anterior y es por cómo está modelado.
- **Vuelo:** ninguno de los 5 robots tiene alas, hélices ni propulsores en la malla, así que ninguno vuela.
- **Armas:** las poses están armadas para una pistola compacta y una escopeta de bombeo de medidas comunes. Los modelos de armas no están en el repo; en los renders se ven cajas naranjas de referencia.
