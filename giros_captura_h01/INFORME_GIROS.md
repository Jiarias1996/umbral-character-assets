# UMBRAL: giros de 90 grados del humano 01, parado y caminando, desde captura real

Fecha: 01/01/2027. Rama: `caminata-captura-real-h01`, carpeta `giros_captura_h01`. Mismo método que los movimientos anteriores. Solo humano 01.

## 1. Capturas elegidas

| Movimiento | Captura | Por qué |
|---|---|---|
| Girar parado a la izquierda | CMU 69, toma 17 | parte quieta y gira 90° con dos pasos: abre un pie sobre el talón y trae el otro |
| Girar parado a la derecha | CMU 69, toma 19 | la misma persona hacia el otro lado, sin espejar |
| Doblar a la izquierda caminando | CMU 16, toma 19, espejada | dobla 90° en un solo apoyo, girando sobre el pie de adentro |
| Doblar a la derecha caminando | CMU 16, toma 17, espejada | la misma persona dobla 90° empujando con el pie de afuera |

Las dos tomas caminando están espejadas para que la persona entre al giro con el mismo pie con el que empieza `Walk`. Así el giro empieza en el primer paso y no en el segundo. Los dos lados doblan distinto porque salen de dos giros diferentes.

## 2. Qué hay en cada clip

| Clip | Duración | Empieza en | Termina en | A 45° | A 80° |
|---|---|---|---|---|---|
| `Turn_Left_90` | 1,65 s | primer cuadro de `Idle` | `Idle`, girado 90° | 0,56 s | 1,02 s |
| `Turn_Right_90` | 1,78 s | primer cuadro de `Idle` | `Idle`, girado 90° | 0,73 s | 1,25 s |
| `Walk_Turn_Left_90` | 2,33 s | primer cuadro de `Walk` | `Walk`, girado 90° | 0,84 s | 1,04 s |
| `Walk_Turn_Right_90` | 2,20 s | primer cuadro de `Walk` | `Walk`, girado 90° | 0,80 s | 1,02 s |

En los dos clips caminando, el final ya es caminata pura: desde 1,80 s (izquierda) y 1,68 s (derecha) coinciden con el cuadro 98 y 99 de `Walk`, y el juego puede pasar a `Walk` ahí.

Leídos del GLB final, los 19 empalmes del archivo coinciden: 0,02 mm y 0,002° de diferencia como máximo.

## 3. Cómo usarlos en el juego

- En los clips normales, el hueso `Root` lleva el recorrido **y el rumbo**: termina girado exactamente 90°. Hay que leer posición y rotación de `Root`.
- En los `_InPlace` de los giros, `Root` no avanza ni gira. El juego tiene que mover y girar al personaje.
- Los giros parados también corren al personaje unos centímetros (18 y 17 cm), porque la persona no gira sobre un punto.

## 4. Cómo se hicieron

- El retargeting ahora admite que la persona cambie de rumbo: la orientación de cada pie se calibra cuadro a cuadro y la rodilla se resuelve hacia donde mira la pelvis. La caminata, la carrera, los laterales y el arranque dan exactamente el mismo resultado que antes con esta versión.
- Cada pie pasa de una captura a la otra mientras está en el aire, también al salir y al volver al quieto.
- **Corregido a mano:** los pies del giro parado caen donde los necesita `Idle`, hasta 7 cm y 22° distinto de la persona, que los deja más juntos y abiertos. En el giro a la izquierda caminando separé los pies 4 cm por lado porque las botas se cruzaban.

## 5. Resultado medido

Diferencia media con la captura en grados, de las cuatro tomas adaptadas antes de engancharlas:

| | 69_17 | 69_19 | 16_19 | 16_17 |
|---|---|---|---|---|
| Rumbo de la pelvis | 0,4 | 0,5 | 0,4 | 0,4 |
| Rumbo de los hombros | 1,1 | 1,0 | 2,0 | 1,9 |
| Codos | 0 | 0 | 0 | 0 |
| Rodillas, izquierda y derecha | 8,1 y 7,2 | 8,8 y 6,0 | 6,9 y 7,9 | 6,1 y 6,4 |
| Inclinación de los pies | 2,0 y 1,1 | 3,3 y 1,5 | 3,3 y 2,8 | 4,0 y 2,4 |

Deslizamiento máximo de la suela apoyada, por cuadro de 120 Hz: 3,5 mm en los giros parados y 2,4 mm caminando. Incluye el pivote: la suela gira sobre el piso a propósito. La suela entra 2,2 mm en el piso como máximo.

## 6. Qué sigue débil o sin hacer

- Los giros caminando solo salen del primer cuadro de `Walk`, que dura 2,2 s. El cuadro 66 tiene casi la misma pose (46 mm y 9° de diferencia como máximo), así que el juego también podría entrar ahí con una mezcla corta. No lo probé en un motor.
- No hay giros de 45°, de 180°, corriendo ni en sigilo. Dos giros parados seguidos dan 180° en unos 3,4 s, lento para reaccionar a un ataque.
- Los giros parados son tranquilos, como los de la persona.
- Las mangas rozan el torso hasta 1,8 cm, las botas 0,8 cm en el giro a la izquierda y la mano izquierda el muslo 1,6 cm al salir de ese giro.
- **Encontré un roce que no había informado:** en `Walk`, las piernas se tocan hasta 1,7 cm cuando un pie pasa junto al otro. Apareció al medir más cuadros. Está en la caminata y en todo lo que termina en ella. Se corrige junto con las rodillas.
- Dedos sin captura. Pelo, ropa y manómetro sin movimiento propio.
- Godot sigue sin probarse en esta máquina.
- Lo revisé por láminas, curvas y mediciones, no viéndolo en movimiento.

## 7. Archivos

- `videos/humano01_giros_ABC.mp4`: dos secuencias, girar parado a los dos lados y doblar caminando a los dos lados. La columna A dice de qué captura sale cada tramo.
- `glb/humano_01_locomocion_captura.glb` y `.blend`: quince movimientos, los once anteriores sin cambios más los cuatro giros, cada uno también en el lugar (`_InPlace`), a 60 cuadros por segundo. **Reemplaza a los archivos de las carpetas anteriores.** El validador de Khronos da 0 errores.
- `datos/` y `referencias/`: mediciones, ajustes y capturas originales.
- Créditos obligatorios: `LICENCIAS.md`.
