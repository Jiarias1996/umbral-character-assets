# UMBRAL · Rig, pesos y animación de los 19 personajes

Rama: `rig-19-personajes`, que sale de la rama del piloto `piloto-rig-h01-r04`. Los originales en `humanos/` y `robots/` siguen sin cambios. El informe del piloto está en `derivados/piloto/INFORME.md`.

## Qué hay

| Carpeta | Contenido |
|---|---|
| `derivados/humanos/NN_rig.glb` | Los 14 humanos con esqueleto de 53 huesos (nombres humanoides de Godot y dedos completos) y las animaciones Idle, Walk (con root motion en `Root`), Walk_InPlace, Hands_Relaxed, Hands_Grip y Hands_Fist. |
| `derivados/robots/NN_rig.glb` | Los 5 robots con rig rígido. Los 01 a 04 tienen Idle, Walk y Walk_InPlace; el 05 tiene Idle, Drive y Drive_InPlace. |
| `derivados/renders/` | Contactos de todos los humanos (Idle, Walk y sentadilla), las manos de cada humano (relajada, agarre y puño) y caminatas en GIF. |
| `derivados/reportes/` | Las mediciones de cada personaje en JSON. |
| `derivados/pipeline/` | Los scripts que generan todo (`build_human.sh NN` hace un humano completo en unos 35 s). |

Las poses de mano se exportan como acciones de cuerpo entero. En Godot conviene mezclarlas con un filtro que solo deje pasar los huesos de los dedos.

## Dedos (lo que pediste cuidar)

Agregué una prueba medible. Cada falange tiene un volumen (su radio medido en la malla) y cuento cuántos vértices de un dedo **entran** en otro dedo de la misma mano y a qué profundidad. Solo cuento lo que agrega el rig: las mallas de Meshy ya traen algunos dedos pegados en reposo, y eso se descuenta.

Cambios que hicieron falta:
1. **Cada dedo se cierra en su propio plano.** Antes todos giraban sobre el mismo eje, y los dedos abiertos en abanico se cruzaban al cerrar. Ahora el eje sale de la dirección de cada dedo.
2. **Ejes de dedos centrados.** En la malla de Meshy el eje de un dedo quedaba arriba del guante, y los vértices de abajo pasaban al dedo vecino. Ahora el eje se centra en el grosor real del dedo.
3. **Un vértice de dedo sigue solo a su dedo.** Saqué los pesos cruzados entre dedos vecinos.
4. **Ajuste automático por personaje.** Para cada mano y cada grado de cierre se buscan la separación lateral de anular, meñique e índice, cuánto cierra cada dedo y la posición del pulgar, de forma que no haya choques. Si un puño muy cerrado no queda limpio, se usa el cierre más fuerte que sí lo está (80°, 72°, 64° o 56°).
5. **Pulgar.** Lo limité para que cruce hacia la palma en lugar de apuntar hacia abajo en el agarre.

Resultado: **al caminar los 14 humanos tienen 0 vértices de dedo dentro de otro dedo**, salvo el 05 (1 vértice, 1,6 mm). En Idle y con la mano relajada quedan como máximo 5 vértices y 2,3 mm. Los choques que quedan están en los puños cerrados y son de pocos milímetros, salvo el 02 (21 vértices, 13 mm). Ese guante tiene los dedos muy juntos en la malla original.

| Humano | Huesos | Dedos: choque nuevo al caminar / Idle / mano relajada | Puño (grados, choque) | Patinaje Walk | Choques en Walk (prom.) |
|---|---|---|---|---|---|
| 01 | 53 | 0 v / 0 mm · 1 v / 1.1 mm · 0 v / 0 mm | 56° · 1 v / 2.2 mm | 3.2 mm | 45.4 |
| 02 | 53 | 0 v / 0 mm · 1 v / 1.0 mm · 0 v / 0 mm | 56° · 21 v / 13.0 mm | 4.9 mm | 2.0 |
| 03 | 53 | 0 v / 0 mm · 0 v / 0 mm · 0 v / 0 mm | 80° · 1 v / 2.9 mm | 1.7 mm | 11.6 |
| 04 | 53 | 0 v / 0 mm · 0 v / 0 mm · 0 v / 0 mm | 56° · 10 v / 6.9 mm | 4.8 mm | 80.1 |
| 05 | 53 | 1 v / 1.6 mm · 5 v / 2.3 mm · 1 v / 1.9 mm | 56° · 14 v / 5.1 mm | 1.7 mm | 73.2 |
| 06 | 53 | 0 v / 0 mm · 1 v / 1.1 mm · 0 v / 0 mm | 56° · 6 v / 6.3 mm | 1.1 mm | 26.9 |
| 07 | 53 | 0 v / 0 mm · 0 v / 0 mm · 0 v / 0 mm | 56° · 4 v / 4.1 mm | 1.1 mm | 0 |
| 08 | 53 | 0 v / 0 mm · 0 v / 0 mm · 0 v / 0 mm | 80° · 0 v / 0 mm | 1.1 mm | 0 |
| 09 | 53 | 0 v / 0 mm · 0 v / 0 mm · 0 v / 0 mm | 56° · 5 v / 3.6 mm | 1.1 mm | 70.2 |
| 10 | 53 | 0 v / 0 mm · 1 v / 1.3 mm · 0 v / 0 mm | 80° · 2 v / 3.2 mm | 5.1 mm | 0 |
| 11 | 53 | 0 v / 0 mm · 1 v / 1.2 mm · 0 v / 0 mm | 56° · 6 v / 8.5 mm | 1.1 mm | 41.4 |
| 12 | 53 | 0 v / 0 mm · 2 v / 1.3 mm · 0 v / 0 mm | 56° · 7 v / 8.5 mm | 4.8 mm | 7.9 |
| 13 | 53 | 0 v / 0 mm · 0 v / 0 mm · 0 v / 0 mm | 56° · 6 v / 3.6 mm | 4.1 mm | 0 |
| 14 | 53 | 0 v / 0 mm · 2 v / 1.2 mm · 0 v / 0 mm | 56° · 2 v / 3.1 mm | 1.1 mm | 0 |

"v" son vértices y "mm" la profundidad máxima. "Choques en Walk" son pares de caras de partes lejanas que se tocan, sobre todo manga contra torso.

## Robots

| Robot | Rig | Animaciones | Pruebas |
|---|---|---|---|
| 01 trípode | 14 huesos: cuerpo, faro giratorio, arpón de 2 piezas montado en el faro, 3 patas | Idle (el faro barre), Walk de a una pata | 0 mm de patinaje, 0 choques entre partes |
| 02 cangrejo | 16 huesos: cuerpo, 4 patas, 2 pinzas montadas en las patas delanteras | Idle (las pinzas se abren y cierran), Walk al trote | 5 mm de patinaje, 0 choques |
| 03 mech pesado | 15 huesos: cadera, torso, contrapeso, brazo cañón, brazo ancla (3 piezas), 2 piernas | Idle, Walk pesada con el ancla balanceándose | 0 mm de patinaje. El cañón roza el pie derecho (41 pares de caras en promedio) |
| 04 bípedo | 13 huesos (del piloto) | Idle, Walk | 0 mm, 0 choques |
| 05 tanque | 17 huesos: casco, sensor y 14 ruedas que giran según la distancia recorrida | Idle (el sensor barre), Drive | 0 choques |

Medidas supuestas: humanos 1,70 m, trípode 2,60 m, cangrejo 1,30 m, mech 2,40 m, bípedo 2,20 m y tanque 1,50 m.

## Lo que necesita tu ojo artístico
- **Escalas:** confirmá las medidas supuestas.
- **Puños:** el puño del 02 y la posición del pulgar en algunos agarres (por ejemplo 03 y 07) conviene revisarlos a mano.
- **Movimiento:** las caminatas humanas son iguales para los 14. Falta darle a cada personaje su forma de moverse.
- **Tanque:** las orugas no se mueven. Eso se hace mejor en Godot desplazando la textura, y la rueda motriz delantera está fusionada con la oruga en la malla.
- **Mech 03:** el cañón pasa muy cerca del pie derecho.
- **Robots en general:** las articulaciones las ubiqué yo mirando la malla, porque Meshy fusiona piezas. Se puede afinar en Blender abriendo el GLB.
- **Godot:** no lo probé dentro del motor.
