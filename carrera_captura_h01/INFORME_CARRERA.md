# UMBRAL: carrera del humano 01 desde captura real

Fecha: 01/01/2027. Rama: `caminata-captura-real-h01`, carpeta `carrera_captura_h01`. Mismo método que la caminata. Solo humano 01.

## 1. Captura elegida

Medí 47 corridas de CMU sobre su esqueleto original. Elegí la **toma 07 del sujeto 09** (cuadros 25 a 115, 120 Hz): corre a 3,4 m/s, sus marcadores tienen menos de 1,5 mm de ruido y es la que mejor une el final con el principio (3,2° de promedio, 4° como máximo). Los brazos se mueven de verdad: el antebrazo sube y baja entre −58° y 31° según el lado y el momento. Los sprints del sujeto 127 quedaron afuera porque no llegan a completar una zancada pareja.

Clavículas y muñecas vienen del trote de 100STYLE (`Neutral_FR`, cuadros 463 a 572), acopladas por fase, porque CMU no las grabó.

## 2. Resultado medido

| Ángulo | Captura | UMBRAL | Diferencia media | Correlación |
|---|---|---|---|---|
| Rotación de pelvis | −4° a 5° | −4° a 5° | 0,5° | 1,00 |
| Rotación de tórax | −8° a 12° | −8° a 15° | 2,2° | 1,00 |
| Hombro izquierdo / derecho | −50° a 6° / −49° a −9° | −51° a 8° / −50° a −8° | 1,4° / 0,7° | 1,00 |
| Codo izquierdo / derecho | 107° a 123° / 75° a 117° | 107° a 123° / 75° a 116° | 0,4° / 0,5° | 1,00 |
| Cadera izquierda / derecha | −36° a 40° / −34° a 41° | −32° a 43° / −28° a 43° | 3,4° / 3,4° | 0,99 |
| Rodilla izquierda / derecha | 0° a 110° / 4° a 112° | 9° a 101° / 14° a 98° | 8,1° / 7,6° | 0,98 |
| Pie izquierdo / derecho | −29° a 43° / −40° a 39° | −35° a 27° / −37° a 31° | 10,4° / 4,8° | 0,96 / 0,99 |

Velocidad 2,9 m/s, ciclo de 0,75 s. El sube y baja del cuerpo sigue la curva de la captura (correlación 0,99) y los dos vuelos de cada ciclo se conservan. Un punto de la suela apoyado se desliza como máximo 1,9 mm por cuadro de 120 Hz y la suela entra hasta 3,5 mm en el piso al impulsarse.

## 3. Lo que hubo que resolver

- **Zancada:** reducida a 0,85 para las piernas y botas de este cuerpo.
- **Vuelo:** en la caminata, una pierna estirada hace bajar la pelvis. Acá eso aplastaba el rebote, así que solo el pie apoyado puede hacerlo; la pierna en el aire se adapta sola.
- **Aterrizaje:** al apoyar, la rodilla daba un tirón de un cuadro. Se suavizó en las primeras y últimas tres o cuatro imágenes del apoyo; las aceleraciones de las piernas quedaron parecidas a las de la captura.
- **Bandeja y codos abiertos:** los codos siguen a la captura y quedan junto al cuerpo. Para no atravesar el cinturón y el manómetro, el antebrazo gira primero hacia afuera y solo después se abre el brazo: entre 6° y 9° más que la persona real.
- **Medición de choques:** la prueba que usaba marcaba choques falsos cerca de bolsillos y costuras. La cambié por una más confiable y volví a medir también la caminata.

## 4. Qué sigue débil o sin hacer

- Los antebrazos rozan el cinturón y el arnés hasta 1 o 2 cm en algunos cuadros.
- La rodilla que va atrás en el aire se pliega unos 10° menos que en la captura y el pie izquierdo cae más plano.
- El ciclo tiene una sola zancada, porque el espacio de captura no alcanza para dos: en una corrida larga se va a repetir antes que la caminata.
- No hay arranque, frenada ni giros, ni transición entre caminata y carrera.
- Dedos fijos, semicerrados. Pelo, ropa y manómetro sin movimiento propio.
- Godot sigue sin probarse: su descarga está bloqueada en esta máquina.
- La revisé por láminas, curvas y mediciones, no viéndola en movimiento.
- Laterales, sigilo y demás animaciones: sin empezar.

## 5. Archivos

- `videos/humano01_carrera_ABC.mp4`: captura, esqueleto y personaje, a velocidad normal y lenta. La captura se ve al 97 % de su tamaño y con los extremos del ciclo unidos.
- `glb/humano_01_locomocion_captura.glb` y `.blend`: clips `Walk`, `Walk_InPlace`, `Run` y `Run_InPlace`, a 60 cuadros por segundo. **Reemplaza al archivo de la carpeta de la caminata**, cuyo ciclo repetía con un desfase de media imagen; acá las dos animaciones cierran exactas.
- Créditos obligatorios: los mismos de `caminata_captura_h01/LICENCIAS.md` (CMU y 100STYLE).
