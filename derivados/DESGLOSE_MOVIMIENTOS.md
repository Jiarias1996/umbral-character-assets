# UMBRAL · Desglose de movimientos

Este documento dice qué hace cada personaje. Las animaciones salen de los scripts de `derivados/pipeline/` y están dentro de cada GLB.

## Humanos (los 14)

Los 14 comparten el mismo esqueleto y el mismo set de acciones. Para que no se muevan todos igual, cada uno tiene un estilo propio armado a partir de cómo se lo ve: edad, contextura y ropa. El estilo cambia la velocidad, el largo del paso, cuánto se inclina, cuánto mueve los brazos, cuánto rebota y qué tan abierta es su postura.

### Acciones

| Grupo | Acciones | Notas |
|---|---|---|
| Base | Idle, Walk, Walk_InPlace | Walk tiene root motion en `Root`; las versiones `_InPlace` no se desplazan. |
| Direcciones | Walk_Back, Strafe_Left, Strafe_Right | Caminar hacia atrás y de costado, con los pies bloqueados en el piso. |
| Correr | Run, Run_InPlace | Con fase en el aire, inclinación hacia adelante y brazos doblados. |
| Agacharse | Crouch_Idle, Crouch_Walk | Cadera baja, torso inclinado, paso corto y silencioso. |
| Golpes | Guard, Punch_Jab, Punch_Cross, Kick_Front, Shove | Guardia con puños cerrados; directo con el brazo de adelante, cruzado con giro de cadera, patada frontal y empujón con las dos manos. |
| Reacción | Hit_React | Golpe recibido en el torso y vuelta a la guardia. |
| Pistola | Pistol_Idle, Pistol_Aim, Pistol_Fire | Idle con la pistola baja en la mano derecha. Al apuntar, agarre a dos manos con la izquierda envolviendo a la derecha; el índice queda estirado en el gatillo. Disparo con retroceso. |
| Escopeta | Shotgun_Idle, Shotgun_Aim, Shotgun_Fire, Shotgun_Pump | Culata al hombro y mano izquierda en el guardamanos. Idle con el cañón hacia abajo; disparo con patada al hombro; bombeo con la mano izquierda. |
| Manos | Hands_Relaxed, Hands_Grip, Hands_Fist | Poses sueltas de dedos para mezclar en Godot. |

### Armas
- Cada humano tiene dos huesos de anclaje que no deforman la malla: `WeaponSocket_R` (mano derecha) y `WeaponSocket_L` (mano izquierda). En Godot se usa `BoneAttachment3D` sobre `WeaponSocket_R` para la pistola o la escopeta.
- El anclaje está en el centro del puño, donde va la empuñadura. En Blender su eje +Y apunta hacia donde dispara el arma y su eje +Z hacia arriba. El modelo del arma tiene que tener el origen en la empuñadura, con el cañón hacia +Y. Al importarlo en Godot conviene probar una vez con un arma de prueba por si hay que girarla.
- Las poses de dos manos están armadas sobre medidas fijas: pistola compacta y escopeta de bombeo con el guardamanos unos 30 cm delante de la empuñadura y la culata a 33 cm por detrás. Si las armas del juego son muy distintas, se ajustan dos números por arma en el script.
- Los modelos de armas no están en el repo. En los GIFs se ven cajas naranjas de referencia que no van dentro de los GLB.

### Estilo de cada humano

| Humano | Cómo se lo ve | Velocidad | Paso | Inclinación | Brazos | Rebote |
|---|---|---|---|---|---|---|
| 01 | arnés de altura, guantes; ágil y cautelosa | 1.05 | 1.00 | 3° | 1.00 | 1.00 |
| 02 | joven con delantal de herramientas; enérgico | 1.12 | 1.05 | 2° | 1.25 | 1.30 |
| 03 | chaqueta gris, pantalón verde; rápida y nerviosa | 1.10 | 0.95 | 4° | 1.10 | 1.15 |
| 04 | mayor, faja lumbar; cansado y encorvado | 0.85 | 0.88 | 9° | 0.70 | 0.70 |
| 05 | mayor, chaleco; pesado | 0.88 | 0.90 | 6° | 0.80 | 0.75 |
| 06 | robusto, overol naranja y arnés; pesado y fuerte | 0.90 | 0.95 | 4° | 0.90 | 0.80 |
| 07 | delgada, camisa bordó; liviana y precisa | 1.08 | 1.00 | 1° | 0.90 | 1.10 |
| 08 | protectores auditivos, chaleco acolchado; firme | 1.00 | 1.00 | 2° | 1.00 | 1.00 |
| 09 | peto gris, robusta; firme y pesada | 0.95 | 0.95 | 3° | 0.90 | 0.85 |
| 10 | mayor, chaqueta militar; erguida y disciplinada | 0.95 | 1.00 | -1° | 0.75 | 0.80 |
| 11 | joven con overol azul; relajado | 1.00 | 1.05 | 2° | 1.15 | 1.10 |
| 12 | mayor con gorro; lento y encorvado | 0.82 | 0.85 | 10° | 0.65 | 0.65 |
| 13 | joven con chaqueta marrón; nervioso, hombros adelante | 1.08 | 0.95 | 7° | 1.00 | 1.20 |
| 14 | overol azul verdoso; decidida | 1.02 | 1.02 | 2° | 1.00 | 1.00 |

## Robots

Ninguno de los 5 tiene alas, hélices ni propulsores en su malla, así que no les armé vuelo. Si querés que alguno vuele, decime cuál y lo planteo como salto propulsado o vuelo bajo.

| Robot | Cuerpo | Movimientos | Ataques |
|---|---|---|---|
| 01 trípode | 3 patas largas, faro giratorio y arpón | Idle (el faro barre), Walk, Walk_Back, Turn_Left, Turn_Right | Harpoon_Thrust (estocada rápida con el arpón), Harpoon_Aim (pose de apuntar, en bucle), Leg_Stomp (pisotón con una pata) |
| 02 cangrejo | Cuerpo bajo, 4 patas, 2 pinzas | Idle (pinzas que se abren y cierran), Walk, Strafe_Left, Strafe_Right (de costado, como un cangrejo), Walk_Back | Pincer_Snap (cierra las dos pinzas rápido), Pincer_Jab (golpes alternados y rápidos con cada pinza), Lunge (salto corto hacia adelante con las pinzas) |
| 03 mech pesado | Torso con tambor, cañón a la derecha, ancla a la izquierda | Idle, Walk, Walk_Back, Turn_Left, Turn_Right | Anchor_Swing (golpe pesado con el ancla), Anchor_Slam (ancla de arriba hacia el piso), Gun_Fire (ráfaga del cañón con retroceso), Ground_Pound (golpe con todo el cuerpo) |
| 04 bípedo | Cuerpo cilíndrico, cañón a la izquierda, gatling a la derecha | Idle, Walk, Walk_Back, Strafe_Left, Strafe_Right | Cannon_Fire (disparo del cañón con retroceso), Gatling_Burst (ráfaga con vibración del brazo), Body_Ram (embestida con el cuerpo) |
| 05 tanque | Casco con orugas, 14 ruedas, sensor arriba | Idle (el sensor barre), Drive, Reverse, Turn_Left, Turn_Right (ruedas en sentido opuesto) | Ram (embestida hacia adelante), Sensor_Lock (el sensor fija el blanco y el casco se tensa) |

## Pruebas en todas las acciones
- **Dedos:** cuenta los vértices de un dedo que entran en otro dedo de la misma mano, en cada cuadro de cada acción, incluidos los agarres de armas.
- **Patinaje:** mide cuánto se desliza un pie mientras está apoyado. En las versiones `_InPlace` el deslizamiento es esperable.
- **Choques:** cuenta las partes lejanas del cuerpo que se atraviesan.
- **Penetración:** mide cuántos milímetros se meten el antebrazo, la mano o la pierna dentro del torso o de la otra pierna. Se toma como problema cuando más de 10 vértices pasan los 10 mm.
