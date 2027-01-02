# UMBRAL: los 14 humanos con todos los movimientos

Fecha: 02/01/2027. Rama: `caminata-captura-real-h01`, sin pull request.

Los humanos 02 a 14 tienen ahora todo lo que tenía la 01: 98 movimientos sin arma (con los 14 de puños y patadas), 193 con pistola y escopeta, 15 capas que se suman y 26 animaciones de la cara. La 01 está en la misma carpeta, sin cambios, para tener los 14 juntos.

Son tres archivos por persona: `humano_NN_locomocion`, `humano_NN_pistola` y `humano_NN_escopeta`. Los nombres de los movimientos, los 61 huesos y las formas de la cara son iguales en los 14, así que el código que anda con una anda con todos.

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

- **Es la misma captura.** No hay caminatas nuevas: cada movimiento de la 01 se llevó al cuerpo de cada uno, cuadro por cuadro. Lo que en la 01 era a mano (el instante de los golpes, la respiración, la cara) sigue siendo a mano.
- **Piernas:** la misma flexión de rodilla que la captura, con pasos del largo de sus piernas, y cada bota medida para apoyar sin hundirse.
- **Brazos:** medí la ropa de cada cuerpo. El brazo guarda la misma distancia que guardaba en ella, y en los robustos pasa por encima de la panza.
- **Armas:** cada uno apunta con su propio ojo y apoya la culata en su propio hombro.
- **Piso:** al caer y al quedar tendidos, apoyan según el grosor de su cuerpo.
- **Rig y cara:** los rehíce en los 13 con el método de la 01. En la 07, la 10 y el 13 las piernas del modelo venían pegadas entre sí, y las separé. Los originales de `humanos/` no se tocaron.

## Comprobado

- **Empalmes:** 481 por persona, 6.253 en total, leídos de los archivos entregados. Coinciden con 0,32 mm de diferencia como máximo.
- **Formato:** los 39 archivos nuevos pasan el validador oficial de glTF sin errores.
- **Herido:** el 06 es tan ancho que su mano derecha no llega a taparse la panza y queda sobre la cadera; en algunos cuadros se separa un poco.
- **Saltos:** busqué sacudones de un cuadro en los 3.783 movimientos y los corregí. Quedan 49 con algún tirón más brusco que en la 01, casi todos de uno o dos cuadros: la rodilla al pasar de caminar a correr y en tres golpes, sobre todo en la 07, el 08 y la 14, y la mano al bajar la pistola en algunos.
- **A la vista:** miré más de 30 poses de cada uno en imágenes fijas, y cuadros sueltos del video de los 14, no el video corrido.

## Lo que queda flojo

- **No se probó en Godot.**
- **Estatura:** todos siguen midiendo 1,70 m, como vienen los modelos. Las diferencias de altura son decisión tuya y cambian mucho el conjunto.
- **Mismo momento, misma toma:** los 14 parten de la misma persona capturada. La manera los separa, pero si ponés a dos juntos en `Idle` conviene arrancarlos en segundos distintos.
- **Piernas robustas:** al correr, la tela de las piernas se cruza hasta unos 3 cm en varios. Girando, el 12 llega a casi 4 cm.
- **Tendidos boca arriba:** el 05, el 06 y el 12 quedan con la cabeza entre 7 y 10 cm del piso, por el grosor de la espalda.
- **Mano en la herida:** los más anchos no llegan a agarrarse el otro brazo y apoyan la mano en la panza.
- **Cara:** en el 05 y el 12 la boca abierta tiene el borde tosco, y en el 12 y el 13 los párpados cerrados se ven manchados.
- **Ropa:** los delantales, las camperas y los cinturones se mueven pegados al cuerpo. No hay tela ni pelo con física.

## Archivos

- `glb/`: 42 archivos, tres por persona. Los nuevos pesan unos 14 MB cada uno, porque las texturas van en JPEG.
- `blender/`: el rig, los pesos y la cara de cada uno, sin las animaciones.
- `datos/humano_NN/`: `puntos_de_salida.json` y `eventos.json` con los tiempos, las velocidades y los alcances **de cada persona**. No uses los de la 01 con los demás.
- `videos/` e `img/`: los 14 a la vez.
- `COMO_USARLO_EN_GODOT.md` y `LICENCIAS.md`.
- Los programas están en `pipeline/humanos_movimiento_completo/`.
