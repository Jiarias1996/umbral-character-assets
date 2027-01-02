# UMBRAL, humano 01: puños y patadas

Fecha: 01/01/2027. Rama: `punos-patadas-h01`, que sale de `caminata-captura-real-h01`. Solo humano 01.

`glb/humano_01_locomocion_captura.glb` **reemplaza al archivo del mismo nombre** de `golpes_terror_cara_h01`: trae todo lo anterior más estos 14 movimientos. Los de pistola y escopeta no cambiaron, siguen siendo los de esa carpeta.

`Guard`, `Punch_Jab`, `Punch_Cross` y `Kick_Front` del primer prototipo estaban hechos con fórmulas. No se retocaron: se hicieron de cero.

## 1. Qué hay y de dónde sale

| Movimiento | Qué es | Dura | Contacto | Captura |
|---|---|---|---|---|
| `Fight_Enter` | se pone en guardia | 0,70 s | | CMU 56_06 |
| `Fight_Idle` ↻ | espera en guardia | 2,77 s | | CMU 56_04 |
| `Fight_Exit` | baja la guardia | 0,87 s | | CMU 56_04 |
| `Punch_Jab` | directo de izquierda | 0,53 s | 0,17 s | CMU 14_03 |
| `Punch_Cross` | directo de derecha | 0,73 s | 0,18 s | CMU 14_03 |
| `Punch_Hook` | gancho de izquierda | 0,77 s | 0,22 s | CMU 14_01 |
| `Punch_Uppercut` | de abajo hacia arriba | 0,83 s | 0,31 s | CMU 14_03 |
| `Punch_Combo` | derecha, izquierda, derecha | 0,93 s | 0,17 / 0,35 / 0,55 s | CMU 14_01, una sola toma seguida |
| `Punch_Desperate` | se tira encima, sin guardia | 1,03 s | 0,28 s | CMU 76_02 |
| `Kick_Front` | patada de frente, a la panza | 0,97 s | 0,37 s | CMU 86_06 |
| `Kick_Round` | patada de costado | 1,05 s | 0,38 s | CMU 86_08 |
| `Kick_Low` | patada baja, al muslo o la rodilla | 0,87 s | 0,32 s | CMU 143_24 |
| `Kick_Shove` | para sacárselo de encima, sin guardia | 1,07 s | 0,33 s | CMU 143_24 |
| `Knee_Strike` | agarra, tira y da un rodillazo | 0,93 s | 0,35 s | CMU 86_06 |

**Por qué estos.** Medí 69 tomas. Cubren altura de cara, panza y rodilla, y dos maneras de pelear: en guardia, como alguien que algo sabe, y desde quieta, como alguien que se defiende como puede. `Punch_Desperate` y `Kick_Shove` son las que mejor van con el survival horror, también si queda como NPC. Dejé afuera las patadas de karate a la cabeza (135_04, 135_07) y las voladoras: se ven bien, pero no son de este personaje.

## 2. Qué es captura y qué está hecho a mano

- **Captura:** cadera, tronco, piernas, brazos y el ritmo de cada golpe. En los movimientos en guardia, las puntas se mezclan con la guardia para que todo enganche.
- **A mano:**
  - El puño cerrado. Ninguna captura trae dedos.
  - La altura de los golpes de puño y de la patada baja. Los directos pegaban a la altura del pecho y los subí a la cara, girando el hombro hasta 14 grados. En `Punch_Desperate`, 34.
  - El brazo que no pega, que en la captura bajaba de más y acá vuelve en parte a cubrir.
  - La mirada, que sigue al rival, y el giro del pie de apoyo en las patadas.
  - Dónde apoyan los pies en los golpes en guardia. En las tomas de boxeo la pisada es más abierta; acá quedan en la huella de la guardia para no patinar, y las piernas se acomodan a eso.
  - Algunas partes van más rápido que en la toma, hasta 2 veces, en la vuelta del rodillazo.

## 3. Comprobado

- 222 uniones leídas del GLB: 0,02 mm y 0,002° de diferencia como máximo. Todo sale de `Idle` o de `Fight_Idle` y vuelve ahí.
- Los pies apoyados no patinan y nada entra más de 2,3 mm en el piso.
- En las patadas, el peso cae sobre el pie de apoyo en el momento del contacto. En `Kick_Low` queda 7 cm adelante, como alguien que empuja.
- Roces entre brazos, cuerpo, cara y piernas: 9 mm como máximo.
- El validador de Khronos da 0 errores.

## 4. Qué queda flojo

- **Nadie le pega a nada.** Son tomas de golpes al aire: el brazo llega y vuelve sin frenarse. Para que se sienta el impacto, el juego tiene que pausar unas centésimas; el valor sugerido está en `eventos.json`.
- Los puños en guardia salen de un boxeador. Pega mejor que una persona común.
- `Punch_Desperate` es el más retocado: en la toma, la mano iba más abajo.
- `Knee_Strike` es lento (3 m/s) y le falta la otra mitad: el rival agarrado.
- `Punch_Hook` es un gancho abierto: barre de costado, pero con el codo a 130 grados, no a 90.
- `Punch_Combo` arranca con un primer golpe corto, con el codo doblado.
- Solo pega con las manos vacías. No hay culatazo ni golpes con un arma en la mano.
- No hay pasos en guardia: para acercarse o alejarse hay que pasar por `Fight_Exit`.
- La manga y el hombro se arrugan un poco con el brazo estirado a la altura de la cara.
- Lo revisé por láminas y mediciones, no viéndolo en movimiento. **Nada se probó en Godot.**

## 5. Para pasarlos a los otros humanos

- `datos/clips/*.npz`: los 14 movimientos a 120 Hz, en el mismo formato que los anteriores (`names`, `G`, `H`, `fps`, `TV`).
- `scripts/`: cómo se hicieron. `pk_moves.py` tiene la toma y los tiempos de cada uno; `pk_lib.py`, el puño y las piernas.
- Al cambiar de cuerpo hay que rehacer tres cosas: las marcas de los pies según el largo de pierna, la altura de los golpes y el despeje de los brazos. El puño depende del guante de cada modelo.

## 6. Archivos

- `videos/humano01_punos_patadas.mp4`: los golpes viejos contra los nuevos, cada golpe al lado de su captura, y una pelea encadenada.
- `img/golpes_en_el_contacto.jpg`: los once golpes en el momento en que llegan.
- `COMO_USARLO_EN_GODOT.md`, `LICENCIAS.md`, `datos/eventos.json`.
- `MOVIMIENTOS_FALTANTES.md`: la lista puesta al día. Salen `Punch` y `Kick`; quedan 132, 30 imprescindibles.
