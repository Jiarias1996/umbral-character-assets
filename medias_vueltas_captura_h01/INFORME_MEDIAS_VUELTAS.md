# UMBRAL: medias vueltas del humano 01, parado y caminando, desde captura real

Fecha: 01/01/2027. Rama: `caminata-captura-real-h01`, carpeta `medias_vueltas_captura_h01`. Mismo método que los movimientos anteriores. Solo humano 01.

## 1. Capturas elegidas

Medí el rumbo de la pelvis en las 2.554 tomas de CMU para encontrar las personas que dan media vuelta, y me quedé con dos.

| Movimiento | Captura | Por qué |
|---|---|---|
| Media vuelta parado, a los dos lados | CMU 01, toma 01 (cuadros 1870 a 2160 y 950 a 1225) | la misma persona gira a cada lado en un segundo y medio, con dos o tres pasos. A la derecha mira primero por encima del hombro |
| Media vuelta caminando, a los dos lados | CMU 38, toma 04 (cuadros 1130 a 1580 y 1590 a 2040), espejada | camina a paso firme, frena, gira en tres pasos y vuelve a caminar |

Cada lado sale de su propio giro. Los dos de la toma caminando están espejados para que la persona entre con el mismo pie con el que empieza `Walk`.

## 2. Qué hay en cada clip

| Clip | Duración | Empieza en | Termina en | A 90° | A 160° |
|---|---|---|---|---|---|
| `Turn_Left_180` | 1,62 s | primer cuadro de `Idle` | `Idle`, girado 180° | 0,73 s | 1,19 s |
| `Turn_Right_180` | 1,63 s | primer cuadro de `Idle` | `Idle`, girado 180° | 0,81 s | 1,27 s |
| `Walk_Turn_Left_180` | 3,12 s | primer cuadro de `Walk` | `Walk`, girado 180° | 0,94 s | 1,54 s |
| `Walk_Turn_Right_180` | 3,33 s | primer cuadro de `Walk` | `Walk`, girado 180° | 0,69 s | 1,20 s |

Con dos giros de 90° seguidos, la media vuelta parado llevaba unos 3,4 s.

En los dos clips caminando, el final ya es caminata pura desde 2,58 s (izquierda) y 2,79 s (derecha), a la altura del cuadro 98 de `Walk` a 60 cuadros por segundo. El juego puede pasar a `Walk` ahí. Antes de volver, el personaje avanza unos 70 cm.

Leídos del GLB final, los 27 empalmes del archivo coinciden: 0,02 mm y 0,002° de diferencia como máximo.

## 3. Cómo usarlos en el juego

- En los clips normales, el hueso `Root` lleva el recorrido **y el rumbo**: termina girado exactamente 180°. Hay que leer posición y rotación de `Root`.
- En los `_InPlace`, `Root` no avanza ni gira. El juego tiene que mover y girar al personaje.
- El giro parado a la izquierda corre al personaje 25 cm, porque la persona no gira sobre un punto. El de la derecha lo deja en el mismo lugar.

## 4. Cómo se hicieron

- Cada pie pasa de una captura a la otra mientras está en el aire, igual que en los giros de 90°.
- Al doblar tanto, la caminata seguía derecho mientras la persona ya giraba, y las piernas se cruzaban. Ahora, desde que despega, cada pie sigue el recorrido capturado y solo se desvanece la diferencia con la que despegó.
- **Corregido a mano:** un paso de cada lado cae unos centímetros más afuera que en la persona (4 cm en el giro parado a la derecha, 5,5 cm caminando a la izquierda) para que las botas no se toquen. Además, los pies en el aire giran más suave, porque quedaba un quiebre de un cuadro justo al despegar.
- Ese mismo quiebre está en los giros de 90°, que no toqué. Conviene corregirlo junto con las rodillas.

## 5. Resultado medido

Diferencia media con la captura en grados, de las tomas adaptadas antes de engancharlas:

| | Parado, izquierda | Parado, derecha | Caminando, izquierda | Caminando, derecha |
|---|---|---|---|---|
| Rumbo de la pelvis | 0,3 | 0,4 | 0,4 | 0,5 |
| Rumbo de los hombros | 1,6 | 0,9 | 0,9 | 1,4 |
| Codos | 0 | 0 | 0 | 0 |
| Rodillas, izquierda y derecha | 7,4 y 4,6 | 4,6 y 4,7 | 7,4 y 7,6 | 8,7 y 7,4 |
| Inclinación de los pies | 3,3 y 1,6 | 3,5 y 3,6 | 4,1 y 3,3 | 4,2 y 3,6 |

Deslizamiento máximo de la suela apoyada, por cuadro de 120 Hz: 6,1 mm parado y 5,1 mm caminando. Incluye el pivote: la suela gira sobre el piso a propósito. La suela entra 2,3 mm en el piso como máximo.

## 6. Qué sigue débil o sin hacer

- Los giros caminando solo salen del primer cuadro de `Walk`, así que el jugador puede esperar hasta 2,2 s.
- No hay medias vueltas corriendo ni en sigilo.
- Las mangas rozan el torso hasta 2,7 cm en el giro parado a la derecha.
- El roce de piernas de `Walk` (hasta 1,7 cm) también aparece al final de los dos clips caminando. Se corrige junto con las rodillas.
- Dedos sin captura. Pelo, ropa y manómetro sin movimiento propio.
- Godot sigue sin probarse en esta máquina.
- Lo revisé por láminas, curvas y mediciones, no viéndolo en movimiento.

## 7. Archivos

- `videos/humano01_medias_vueltas_ABC.mp4`: dos secuencias, parado y caminando, a los dos lados. La columna A dice de qué captura sale cada tramo.
- `glb/humano_01_locomocion_captura.glb` y `.blend`: diecinueve movimientos, los quince anteriores sin cambios más las cuatro medias vueltas, cada uno también en el lugar (`_InPlace`), a 60 cuadros por segundo. **Reemplaza a los archivos de las carpetas anteriores.** El validador de Khronos da 0 errores.
- `datos/` y `referencias/`: mediciones, ajustes y capturas originales.
- Créditos obligatorios: `LICENCIAS.md`.
