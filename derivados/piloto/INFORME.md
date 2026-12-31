# Piloto de rig y animación · UMBRAL · humano 01 y robot 04

Rama: `piloto-rig-h01-r04`. Los originales en `humanos/` y `robots/` no se tocaron. Todo lo nuevo está en `derivados/`.

## 1. Qué había en el repo

- Los 19 GLB son exportaciones crudas de Meshy: **una sola malla, sin esqueleto, sin pesos y sin animaciones**. No había pesos para corregir: hubo que crear el rig desde cero.
- Cada modelo tiene entre 27k y 32k triángulos y texturas de 8K (color) más 4K (metal/rugosidad y normal).
- Todos vienen escalados dentro de un cubo de 1 m. Para el piloto usé **1,70 m para el humano y 2,20 m para el robot**. Las dos medidas son supuestos que conviene confirmar.
- Las mallas no son cerradas: el humano 01 tiene 121 piezas sueltas y unas 2.600 aristas abiertas. Por eso fallan los pesos automáticos de Blender.
- **Humanos:** los 14 están en T-pose con proporciones parecidas, así que un solo pipeline sirve para todos.
- **Robots:** son 5 anatomías distintas. El 01 es un trípode con faro y arpón, el 02 un cuadrúpedo tipo cangrejo, el 03 un mech pesado con ancla, el 04 un bípedo con brazo cañón y gatling, y el 05 un tanque de orugas. Cada uno necesita su propio rig.

Contactos: `renders/00_humanos_originales.jpg` y `renders/00_robots_originales.jpg`.

## 2. Por qué estos dos

- **Humano 01:** arnés con correas, guantes y botas. Es el caso típico del grupo y tiene piezas sueltas sobre el cuerpo, que son las que más se rompen al deformar.
- **Robot 04:** es el único bípedo. Lo que se aprende con él (piernas con IK, rig rígido) es lo más reutilizable para el resto de los robots.

## 3. Qué hice

### Humano 01 → `derivados/humanos/01_rig.glb`
- Esqueleto de **53 huesos** con nombres del perfil humanoide de Godot (Hips, Spine, Chest, UpperChest, Neck, Head, Left/Right Shoulder, UpperArm, LowerArm, Hand, UpperLeg, LowerLeg, Foot, Toes), más **dedos completos** (pulgar, índice, medio, anular y meñique con 3 huesos cada uno) y un hueso `Root` para root motion.
- Las articulaciones se ubican solas a partir de la malla: entrepierna por cortes de sección, cuello en la parte más angosta, muñecas por proporciones y dedos detectando cada dedo por separado.
- **Pesos geodésicos en vóxeles:** relleno el cuerpo en una grilla de 8 mm y mido la distancia de cada vértice a cada hueso por dentro del volumen. Así el peso no salta entre piernas ni del brazo al torso, y las correas y bolsillos sueltos heredan el peso del cuerpo que tienen debajo.
- Límite de 4 influencias por vértice, pesos normalizados y suavizado leve. Los dedos se pesan aparte, a lo largo de cada falange.
- Animaciones a 30 fps:
  - `Idle` (3 s): respiración, balanceo del peso, mirada y manos relajadas.
  - `Walk` (1,07 s, 1,22 m/s): caminata con **root motion** en `Root`. Los pies quedan bloqueados en el piso con IK analítica: contacto de talón, pie plano, despegue sobre la punta y arco de balanceo.
  - `Walk_InPlace`: la misma caminata sin desplazamiento, para controladores simples.

### Robot 04 → `derivados/robots/04_rig.glb`
- Rig **rígido** de 13 huesos: Root, Hips, Torso (gira como torreta sobre el anillo remachado), brazo cañón y brazo gatling (2 huesos cada uno) y piernas de rodilla invertida (UpperLeg, LowerLeg y Foot).
- Las articulaciones las ubiqué a mano, mirando vistas laterales con grilla. Cada pieza mecánica sigue a un solo hueso, sin estirarse: el 94,4 % de los vértices tiene una sola influencia y solo hay una mezcla mínima donde Meshy fusionó piezas.
- Animaciones:
  - `Idle` (4 s): zumbido hidráulico y el torso barriendo de lado a lado, que sirve para el terror.
  - `Walk` (1,33 s, 0,83 m/s): pisada pesada con hundimiento al apoyar. El cañón se mantiene apuntando y la gatling se balancea con retraso.
  - `Walk_InPlace`: la misma caminata sin desplazamiento.

## 4. Pruebas y resultados

| Prueba | Humano 01 | Robot 04 |
|---|---|---|
| Pesos: suma = 1, máx. influencias | 1,0 / 4 | 1,0 / 3 |
| Vértices sin peso | 0 | 0 |
| Patinaje de pies en `Walk` (máx.) | **3,2 mm** | **0 mm** |
| Patinaje en `Idle` | 0 mm | 0 mm |
| Pies debajo del piso | 0 mm | 0 mm |
| Aristas muy estiradas o comprimidas en animación (promedio) | 0,7 % | 0,4 % |
| Choques nuevos entre partes lejanas, `Idle` (promedio) | 4,6 pares de caras (dedos entre sí) | 0 |
| Choques nuevos entre partes lejanas, `Walk` (promedio) | 33 (manga contra torso) | 0 |
| GLB reimportado en Blender | OK | OK |

Poses de prueba del humano (`renders/02_humano01_poses_prueba.jpg` y `03_...primeros_planos.jpg`): brazos abajo, alcanzar con puño cerrado, sentadilla profunda y torsión con un brazo arriba. Los números están en `reportes/humano01_poses.json`.

### Defectos encontrados y corregidos
1. **Los pesos automáticos de Blender fallaron por completo** en la malla de Meshy, con 0 vértices pesados. Los reemplacé por pesos geodésicos en vóxeles.
2. **El eje del meñique salía mal calculado**, con huesos de 1,2 m y picos de geometría de 50 cm al cerrar el puño. Lo recalculé desde la punta y la base de cada dedo, y los picos desaparecieron.
3. **Los brazos al costado atravesaban el torso:** unos 1.000 pares de caras en `Idle` y 490 en `Walk`. Bajé y separé los brazos (63° en lugar de 72°) y quedaron en 5 y 33.
4. **Los pies patinaban hasta 60 mm por cuadro al apoyar.** Corregí la curva de levantamiento y dónde se planta el pie respecto de la cadera, y quedó en 3 mm.
5. **La pierna de apoyo se estiraba de más al despegar** porque el pie quedaba demasiado atrás. Ajusté la zancada respecto de la cadera.

## 5. Lo que necesita tu ojo artístico
- **Escala:** confirmá 1,70 m para el humano y 2,20 m para el robot.
- **Estilo de movimiento:** la caminata humana es neutra y correcta, pero no tiene personalidad. Para UMBRAL quizás quieras una versión cautelosa o cansada, distinta por personaje.
- **Hombros con brazo muy arriba y codo cerrado:** se ve el aplanado típico del skinning lineal. Godot no soporta dual quaternion, así que el arreglo pasa por huesos de torsión y correctivos, que no agregué todavía.
- **El brazo izquierdo roza el torso al caminar** por lo voluminoso del mameluco. Podés aceptarlo o separar más los brazos.
- **Robot:** la gatling no gira, porque los caños están fusionados con el brazo en la malla de Meshy. Las piernas van rígidas sin pistones telescópicos. Su postura de reposo tiene un pie más atrás que el otro.
- **No lo probé dentro de Godot** (no está en mi entorno). Los nombres siguen el perfil humanoide de Godot y el root motion va en el track `Root`, pero conviene importarlo y confirmar.

## 6. Para los otros 17
- **13 humanos restantes:** el pipeline es automático (`rig_human.py` → `anim_human.py` → `export_glb.py`), unos minutos por personaje. Sí hay que revisar a ojo las articulaciones de cada uno, sobre todo la detección de dedos y la entrepierna en los de ropa holgada (06 y 11).
- **4 robots restantes:** cada uno necesita su propio rig y su propia animación (trípode, cuadrúpedo, mech pesado y tanque con orugas). El método rígido sirve igual, pero las articulaciones y la caminata se arman a mano para cada uno.
- Antes de replicar conviene que apruebes estos dos, así los ajustes de estilo se aplican una sola vez.
