# UMBRAL: los 14 humanos con todos los movimientos

Fecha: 02/01/2027, segunda entrega. Rama: `caminata-captura-real-h01`, sin pull request. **Los 42 archivos de `glb/` reemplazan a los anteriores, también los de la 01.**

Cada humano tiene 142 movimientos sin arma, 197 con pistola y escopeta, 15 capas que se suman y 45 animaciones de la cara. Son tres archivos por persona: `humano_NN_locomocion`, `humano_NN_pistola` y `humano_NN_escopeta`. Los 61 huesos y los nombres son iguales en los 14, salvo la muerte de costado: unos tienen `Death_Left` y otros `Death_Right`.

## Qué cambió

- **Heridos, hechos de nuevo.** Los anteriores parecían personas de brazos cruzados echadas para atrás: la toma elegida era mala. Ahora salen de otras capturas de gente herida, rengueando o arrastrando una pierna. Cada uno tiene su herida, su pierna mala y su velocidad, y la mano aprieta la ropa donde le duele. Se sumaron `Limp_Walk` e `Injured_Stumble`, un tropezón.
- **Muertes, cinco por persona y 70 en total.** Las anteriores eran gente levantándose, pasada al revés. Ahora el golpe empieza en una captura real y la caída sale de una simulación física sobre el cuerpo de cada uno, con músculos que se aflojan por partes. Por eso cada uno queda tirado de otra manera.
- **Golpes recibidos y derribos:** también propios de cada uno, y se sumó `Knockdown_Front`, que es caer de frente y levantarse.
- **Quietos y gestos:** cada uno tiene su espera, de 8 a 12 segundos, y tres gestos propios. Son 42 gestos de 33 tipos.
- **Miedo:** cinco maneras de estar asustado, tres de estar alerta y cuatro de acurrucarse, repartidas entre los 14.
- **Marcha y armas:** los pasos son los mismos, pero los hombros, los brazos y la cabeza salen de otra forma de caminar en cada uno. Cada uno sostiene, apunta, recibe el retroceso y recarga a su modo.
- **Pelea y cuchillo:** los 31 golpes nuevos de la 01 y los 16 de cuchillo están en los 14, cada uno con su guardia.
- **Caras:** los 13 recibieron las 19 expresiones nuevas de la 01.

Lo de cada uno, persona por persona, está en `QUIEN_HACE_QUE.md`.

Los movimientos de la cápsula no están acá: falta decidir qué personajes la usan y la medida real.

## Cómo se mueve cada uno

Hombre, mujer, edad y carácter los leí de la imagen del modelo. **El modelo 04 es el que más dudas me deja: lo tomé como mujer.** Si alguno no es como lo imaginaste, se cambia y se vuelve a generar.

| Nº | | Cuerpo | Manera | Camina, m/s | Corre, m/s |
|---|---|---|---|---|---|
| 01 | mujer | la original | la de la captura | 1,14 | 2,92 |
| 02 | varón | joven, bajo y fuerte | enérgico: pisa rápido y mueve los hombros | 1,27 | 3,16 |
| 03 | mujer | contextura media | nerviosa: pasos cortos y rápidos, hombros altos, mira para todos lados | 1,18 | 2,79 |
| 04 | mujer | mayor, robusta, con faja | fuerte y cansada: espalda dura, pisada abierta | 0,98 | 2,59 |
| 05 | varón | mayor, pesado | lento, panza adelante, brazos separados, pies para afuera | 0,95 | 2,57 |
| 06 | varón | muy robusto | pesado y seguro: pecho abierto, hombros que se balancean | 0,99 | 2,69 |
| 07 | mujer | delgada, piernas largas | precisa: derecha, paso largo y angosto, cadera marcada | 1,31 | 3,23 |
| 08 | varón | joven, delgado | tranquilo: paso largo y suelto | 1,27 | 3,34 |
| 09 | mujer | robusta | apesadumbrada: cabeza baja, paso corto, cadera pesada | 0,92 | 2,49 |
| 10 | mujer | mayor, firme | militar: erguida, poca cadera, brazos rectos | 1,22 | 3,09 |
| 11 | varón | joven, contextura media | relajado: un poco echado atrás, se hamaca | 1,14 | 2,96 |
| 12 | varón | viejo, flaco | encorvado y lento, rodillas flojas, brazos doblados | 0,73 | 2,10 |
| 13 | varón | joven, desgarbado | tenso: hombros adelante, cabeza gacha, pies para adentro | 1,17 | 2,87 |
| 14 | mujer | joven, atlética | decidida: paso largo y rápido, cadera y hombros activos | 1,40 | 3,49 |

Cambian la postura, cuánto giran hombros y cadera, el braceo, el ancho y el largo del paso, la apertura de los pies y el ritmo.

Para no inventar las maneras, medí 16 formas de caminar de un mismo actor en 100STYLE (viejo, pesado, orgulloso, deprimido, apurado, marchando y otras) contra su caminata normal. De ahí salió qué cambia y en qué sentido. Las cantidades las elegí yo, y son más marcadas que las medidas, para que se noten a la distancia de la cámara del juego.

## Cómo se hizo

- **Captura:** todo parte de tomas reales de CMU y 100STYLE, menos lo que se aclara abajo. La toma exacta de cada movimiento está en `datos/humano_NN/captura_de_cada_clip.json`.
- **Simulación:** las muertes y los derribos usan la captura solo al principio, menos de medio segundo en casi todas; `Death_Collapse` y `Death_Slow` arrancan directo de la espera de cada uno. El resto es física calculada, no una persona filmada.
- **A mano:** los dedos, el lugar exacto donde apoya la mano, la respiración, la puntada de dolor, el retroceso de las armas y la mano izquierda en las recargas.
- **Cuerpos:** cada movimiento se resolvió sobre el largo de brazos, la ropa y las botas de cada uno.

## Comprobado

- **Empalmes:** 573 por persona, leídos de los archivos entregados. Coinciden con 0,07 mm de diferencia como máximo.
- **Formato:** los 42 archivos pasan el validador oficial de glTF sin errores.
- **Tiempos:** los de `eventos.json` y `puntos_de_salida.json` se compararon con los 42 archivos y coinciden.
- **Saltos:** la 02 a la 14 quedaron al nivel de la 01. Los cortes secos que quedan son los de las versiones `_Impact`, donde el golpe frena a propósito, y los del cuerpo contra el piso.
- **Arranques:** en el primer video se veía que los golpes y las muertes pasaban de quieto a golpeado en una décima de segundo. Ahora tardan entre 0,2 y 0,35 segundos: primero el torso, después los brazos, y los pies dan un paso.
- **Brazos:** encontré y corregí unos 30 movimientos donde una muñeca o un brazo giraba de golpe, sobre todo al acurrucarse y al salir del miedo.
- **A la vista:** miré en imágenes fijas los heridos, las 70 muertes, los golpes, los quietos, los gestos, el miedo, la marcha, las armas, la pelea y el cuchillo de los 14, y cuadros sueltos del video. No los vi corridos.

## Lo que queda flojo

- **No se probó en Godot.**
- **Muertes:** la simulación no sabe de paredes ni de escalones. En el piso plano anda bien; contra una pared, el cuerpo la atraviesa.
- **Parecidas:** la muerte de frente del 04 y la de costado de la 10 terminan en poses casi iguales, y también `Death_Collapse` del 02 y `Death_Slow` de la 04.
- **Pelea:** los golpes son la misma captura en los 14. Cambian la guardia, el ritmo y la amplitud, y la diferencia se nota poco.
- **Pasos:** las piernas al caminar y correr son las mismas tomas de la entrega anterior. Lo que cambió es de la cadera para arriba y cuánto levantan el pie.
- **Piso:** el rodete de la 07 y la 09 se mete hasta 4,5 cm en el piso al quedar tendidas, y una bota del 05, unos 3 cm al acurrucarse. El resto, hasta 2 cm.
- **Arrodillarse:** el cuerpo gira unos 100 grados respecto de la raíz y vuelve al pararse. La raíz no gira.
- **Brazos anchos:** el 06 no llega a cruzar la mano hasta la herida y usa la del mismo lado. Quedan manos que se hunden unos milímetros en hebillas y bolsillos.
- **Estatura:** todos siguen midiendo 1,70 m, como vienen los modelos.
- **Cara:** en el 05 y el 12 la boca abierta tiene el borde tosco, y en el 12 y el 13 los párpados cerrados se ven manchados.
- **Ropa y pelo:** se mueven pegados al cuerpo, sin física.

## Archivos

- `glb/`: 42 archivos, tres por persona.
- `QUIEN_HACE_QUE.md`: herida, gestos, miedo, muertes y armas de cada uno.
- `datos/humano_NN/`: `eventos.json`, `puntos_de_salida.json` y `captura_de_cada_clip.json`, con los tiempos **de esa persona**.
- `blender/`: el rig, los pesos y la cara de cada uno, sin las animaciones.
- `videos/los_14_humanos.mp4`: los 14 a la vez, 2 minutos y 4 segundos, con los heridos de antes y los de ahora. `img/`: cuadros de ese video.
- `COMO_USARLO_EN_GODOT.md` y `LICENCIAS.md`.
- Los programas están en `pipeline/humanos_movimiento_completo/`, y los de esta entrega en `segunda_entrega/`.
