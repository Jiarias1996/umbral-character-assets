# UMBRAL: caminata del humano 01 desde captura real

Fecha: 01/01/2027. Rama: `caminata-captura-real-h01`, sale de `reconstruccion-humano01`. Los originales y las ramas anteriores no se tocaron. La caminata y la carrera rechazadas no están en los archivos de esta carpeta.

**El movimiento ya no sale de fórmulas.** Todas las curvas de pelvis, columna, cabeza, brazos y piernas vienen de una persona grabada con cámaras ópticas a 120 cuadros por segundo. Lo que agregué yo son compensaciones fijas de postura, el ajuste de los pies al piso y correcciones marcadas más abajo.

## 1. Qué captura se eligió y por qué

Medí 14 tomas de caminata recta de CMU y los tramos rectos de la caminata neutra de 100STYLE, siempre sobre su esqueleto original. Miré ruido de marcadores, cierre entre zancadas, coordinación brazo y pierna y ángulos de cada articulación.

| Fuente | Resultado | Decisión |
|---|---|---|
| CMU, sujeto 07, toma 02 | 1,33 m/s, 110 pasos por minuto, ruido de 1 a 2 mm, dos zancadas enteras con cierre de 2,5° de promedio, pelvis y tórax en contrafase (correlación −0,78) | **base de la caminata** |
| CMU 35_02, 35_03, 16_58 | muy limpias, pero con brazos casi quietos | finalistas, descartadas |
| 100STYLE `Neutral_FW` | muy limpia, lenta (0,89 m/s), brazos rígidos; sí trae clavículas y muñecas | aporta **solo clavículas y muñecas**, que CMU no grabó |
| Universal Animation Library, `Walk_Loop` | pelvis con 4° de giro y en la misma fase que el tórax: está estilizada, no se comporta como una captura | control, **no se usó** |

## 2. Dónde se perdía la naturalidad

Comparé los dos esqueletos en los 261 cuadros (`datos/comparacion_cuadro_a_cuadro.csv`, gráfico en `img/comparacion_curvas.png`).

1. **La bota no estaba apoyada en la pose de reposo.** El talón queda 14 mm en el aire, con la suela inclinada unos 4°. Todo pie "plano" quedaba en punta. Se compensa en la animación, sin tocar la pose de reposo.
2. **Zancada demasiado larga para estas piernas.** El personaje tiene la cadera a 84 cm y botas grandes. Con la escala directa caminaba con las rodillas dobladas. La zancada quedó en 0,86 de la original.
3. **Hombros en T.** Al bajar los brazos las clavículas seguían arriba. Ahora bajan 9° y se mueven con la captura.
4. **Cadera muy ancha.** Con los brazos copiados tal cual, las manos atravesaban los bolsillos. En cada cuadro se abre el brazo lo mínimo necesario, medido sobre la malla.

## 3. Resultado medido

| Ángulo | Captura | UMBRAL | Diferencia media | Correlación |
|---|---|---|---|---|
| Rotación de pelvis | −4° a 9° | −4° a 9° | 0,4° | 1,00 |
| Oblicuidad de pelvis | −8° a 6° | −7° a 7° | 1,3° | 1,00 |
| Rotación de tórax | −5° a 9° | −3° a 12° | 2,4° | 1,00 |
| Hombro izquierdo / derecho | −25° a 21° / −23° a 11° | −25° a 21° / −23° a 12° | 0,6° / 0,8° | 1,00 |
| Codo izquierdo / derecho | 4° a 47° / 12° a 46° | 7° a 47° / 12° a 46° | 0,7° / 0,0° | 1,00 |
| Cadera izquierda / derecha | −30° a 33° / −28° a 35° | −20° a 35° / −14° a 42° | 5,5° / 7,2° | 0,96 |
| Rodilla izquierda / derecha | 0° a 73° / 0° a 73° | 11° a 75° / 16° a 80° | 7,3° / 7,8° | 0,92 / 0,91 |

Velocidad 1,14 m/s. Los pies ruedan de talón a punta sobre la suela real: el deslizamiento máximo de un punto apoyado es de 1,4 mm por cuadro de 120 Hz, el pie plano se corre de 4 a 5 mm en todo el apoyo y la suela entra como mucho 2,2 mm en el piso. La punta pasa a 1,6 cm del piso en el vuelo.

## 4. Las ocho fases (pierna izquierda, captura / UMBRAL)

Lámina en `img/fases.png`: arriba la captura, en el medio el esqueleto, abajo el personaje.

| Fase | Cadera | Rodilla | Pie | Hombro | Codo |
|---|---|---|---|---|---|
| 1 Initial Contact | 32° / 33° | 21° / 24° | 21° / 11° | −21° / −21° | 7° / 8° |
| 2 Loading Response | 32° / 30° | 29° / 25° | 6° / 3° | −21° / −21° | 6° / 7° |
| 3 Mid Stance | 10° / 4° | 25° / 12° | 1° / 1° | −4° / −4° | 21° / 21° |
| 4 Terminal Stance | −22° / −14° | 0° / 14° | −6° / −8° | 19° / 20° | 38° / 38° |
| 5 Pre-Swing | −30° / −18° | 1° / 18° | −23° / −26° | 17° / 17° | 44° / 44° |
| 6 Initial Swing | −3° / 7° | 60° / 67° | −56° / −42° | 6° / 7° | 44° / 44° |
| 7 Mid Swing | 26° / 32° | 68° / 68° | −25° / −22° | −8° / −9° | 35° / 36° |
| 8 Terminal Swing | 31° / 34° | 20° / 22° | 28° / 15° | −23° / −24° | 22° / 24° |

## 5. Técnicas pedidas

| Técnica | Cómo se aplicó |
|---|---|
| Real Human Motion Reference, Reference-Driven Animation | captura óptica de CMU como base de todas las curvas |
| Anatomical Retargeting | cada hueso se orienta por dirección del segmento y eje de la bisagra, no copiando rotaciones |
| Rest Pose Offset Compensation | T contra T, suela real del pie y pelvis, tórax y cabeza respecto de su neutro |
| Biomechanical Gait Analysis | eventos de talón, pie plano, despegue de talón y de punta para cada pie |
| Contact-Preserving Retargeting, Heel-to-Toe Foot Roll | rodadura sin deslizamiento sobre el perfil de la bota |
| Dynamic Weight Acceptance, Center of Mass Displacement | recorrido vertical y lateral de la pelvis tomado de la captura: unos 5 cm de sube y baja y 7 cm de lado a lado |
| Pelvic Rotation and Obliquity, Thoracic Counter-Rotation | captura directa, pelvis y tórax en contrafase |
| Natural Shoulder Depression, Scapular Mobility | 9° de descenso fijo y movimiento de clavícula de 100STYLE |
| Natural Arm Adduction, Relaxed Arm Swing, Contralateral Arm-Leg Coordination | captura directa, más la apertura mínima por la cadera |
| Natural Step Width, Natural Knee Flexion | ancho fijado en 14,5 cm con la variación capturada; rodillas según la tabla |
| Asymmetric Timing, Natural Motion Overlap | dos zancadas distintas en el ciclo, sin espejar izquierda y derecha |
| Relaxed Hand Posture | pose hecha a mano, distinta en cada mano; CMU no graba dedos |
| Animation Blocking and Polish | correcciones por fase: menos punta arriba al apoyar, talón que despega un poco antes y rodilla sin oscilación en el apoyo |

## 6. Qué no se hizo o sigue débil

- **Extensión de la pierna de atrás.** Es la mayor diferencia con la captura: la pierna que empuja se estira menos, sobre todo la derecha (rodilla con 16° como mínimo). Da un andar un poco más agazapado. Encaja con la tensión que pediste, pero no es fiel. Para recuperarlo hay que alargar la zancada o afinar las botas.
- **Brazo derecho más abierto** que en la captura, unos 10°, por el ancho de la cadera y el bolsillo. Quedan roces de 1 a 3 cm, en pocos puntos, al pasar la mano izquierda y el antebrazo derecho junto a la cadera.
- **Los pesos de la malla no se modificaron** y el esqueleto no se volvió a construir: con las compensaciones, el rig corregido reproduce la captura.
- **Los dedos no se mueven** durante la caminata y la ropa, el pelo y el manómetro no tienen movimiento propio.
- **Godot: no se probó.** Sus descargas están bloqueadas en esta máquina. El `.glb` pasa el validador de Khronos con 0 errores y 1 aviso, y un reproductor independiente da las mismas posiciones que el retargeting (0,002 mm).
- **La naturalidad la revisé con láminas cuadro a cuadro y curvas.** No puedo ver el video en movimiento como vos, así que el juicio final es tuyo.
- **Carrera, laterales, sigilo y lo demás: no empezados**, porque pediste resolver primero la caminata. Ya están ubicadas las capturas para hacerlos igual: carrera, pasos laterales y marcha atrás neutros y el estilo agachado de 100STYLE, y las carreras de CMU.

## 7. Archivos

- `videos/humano01_caminata_ABC.mp4` (31 s): frente, perfil y espalda a velocidad normal y a un cuarto, más pies y torso a la mitad. En A, el cuerpo liso es solo una forma de ver el esqueleto capturado: está al 97 % de su tamaño y con los extremos del ciclo unidos (2,5° de promedio) para que se repita. Cada columna tiene su propia cámara, que avanza a la velocidad media de esa figura.
- `glb/humano_01_caminata_captura.glb`: clips `Walk` (avanza con el hueso Root) y `Walk_InPlace` (en el lugar), 60 cuadros por segundo, ciclo de dos zancadas de 2,2 s.
- `blender/humano_01_caminata_captura.blend`: lo mismo, editable.
- `referencias/`: las dos capturas usadas. `LICENCIAS.md`: créditos obligatorios.
