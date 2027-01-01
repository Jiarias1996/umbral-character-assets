# UMBRAL: de caminar a correr, de correr a caminar y frenada de la carrera, desde captura real

Fecha: 01/01/2027. Rama: `caminata-captura-real-h01`, carpeta `caminar_correr_captura_h01`. Mismo método que los movimientos anteriores. Solo humano 01.

## 1. Capturas elegidas

Busqué en CMU personas que cambian de marcha en línea recta.

| Movimiento | Captura | Por qué |
|---|---|---|
| Caminar a correr | CMU 16, toma 55, espejada | parte a paso de caminata, con los dos pies en el piso, se inclina y en dos pasos está corriendo |
| Correr a caminar, y correr a quieto | CMU 16, toma 57 | la misma persona viene corriendo, se echa atrás, frena en tres apoyos, pasa por velocidad de caminata y se queda quieta |

Descarté las tomas 104_06, 104_08, 104_09 y 104_10, de la persona que dio el arranque y la frenada de la caminata: al trotar, la captura de sus pies y rodillas tiene cuadros rotos mientras están en el aire.

La 16_55 está espejada para que la persona salga con el mismo pie con el que empieza `Walk`. El movimiento es el de la captura, con izquierda y derecha cambiadas.

## 2. Qué hay en cada clip

| Clip | Duración | Empieza en | Termina en | Qué tarda |
|---|---|---|---|---|
| `Walk_To_Run` | 1,17 s, avanza 2,9 m | primer cuadro de `Walk` | primer cuadro de `Run` | llega a 2,6 m/s en unos 0,35 s |
| `Run_To_Walk` | 2,13 s, avanza 3,3 m | primer cuadro de `Run` | primer cuadro de `Walk` | está a velocidad de caminata en unos 0,8 s |
| `Run_Stop` | 2,10 s, avanza 2,4 m | primer cuadro de `Run` | primer cuadro de `Idle` | baja de 0,5 m/s a los 1,3 s |

Leídos del GLB final, los once empalmes del archivo coinciden: 0,02 mm y 0,002° de diferencia como máximo. En los seis nuevos, el mayor cambio de velocidad es de 0,16 m/s, en la punta de un pie.

## 3. Cómo se engancharon

- La persona que cambia de marcha lleva el tiempo. La caminata y la carrera se sincronizan con ella por el apoyo y el despegue de cada pie.
- Cada pie pasa de una captura a la otra mientras está en el aire.
- Lo que pasa de una captura a la otra es la velocidad de la cadera, no su posición, para que no haya tirones.

## 4. Lo que corregí a mano

- **Inclinación al acelerar:** la persona se inclina 28°, como en una largada. La bajé a 21° sin cambiar su curva.
- **Agachada al acelerar:** suavicé un cuarto de lo que baja la cadera.
- **Primer empuje:** el pie de la caminata apoya más adelante que el de la persona que acelera. Sumé 14 cm de avance de cadera durante ese apoyo para que la pierna de atrás termine de empujar.
- **Pies al quedarse quieto:** la persona termina con los pies más juntos que el `Idle`. El izquierdo cae 9,5 cm más afuera y el derecho 4 cm, y el ajuste se hace en el aire.
- **Rodillas:** la corrección de velocidad al despegar y al apoyar duraba todo el vuelo y bajaba el pie. Ahora dura 22 cuadros (0,18 s). Solo está aplicada en estas dos tomas.
- **Brazos:** hasta 3° más abiertos para que las manos no entren en el cuerpo.

## 5. Resultado medido

Diferencia media con la captura, en grados, de las dos tomas adaptadas antes de engancharlas y antes de las correcciones del punto 4 sobre inclinación, cadera y primer empuje:

| | Acelerar (16_55) | Frenar (16_57) |
|---|---|---|
| Pelvis y tórax, rotación | 0,2 y 1,1 | 0,4 y 1,6 |
| Hombros, izquierdo y derecho | 0,5 y 1,0 | 0,6 y 0,9 |
| Codos | 0 | 0 |
| Pies | 1,5 y 4,8 | 1,2 y 1,5 |
| Caderas | 3,3 y 4,9 | 4,4 y 4,3 |
| Rodillas | 4,9 y 9,2 | 7,4 y 8,7 |
| Separación de los brazos | 7,8 y 11,0 | 7,9 y 15,2 |

Deslizamiento máximo de la suela apoyada, por cuadro de 120 Hz: 3,2 mm al acelerar, 2,2 mm al bajar a caminar y 2,2 mm al frenar. La suela entra 3,5 mm en el piso como máximo.

## 6. Qué sigue débil o sin hacer

- `Walk_To_Run` solo sale del primer cuadro de la caminata, que dura 2,2 s. El cuadro 66 de 130 (1,1 s) tiene casi la misma pose: 46 mm y 9° de diferencia como máximo, así que el juego también podría entrar ahí con una mezcla corta. No lo probé en un motor.
- `Run_To_Walk` y `Run_Stop` salen del primer cuadro de la carrera, que dura 0,75 s: esa es la espera máxima.
- Las mangas rozan el torso hasta 1,8 cm y las manos hasta 1 cm.
- Las rodillas de `Walk`, `Run`, `Walk_Start` y `Walk_Stop` no cambiaron. Probé en la carrera la corrección de rodillas de estas tomas: la diferencia con la captura baja de 8,4° y 7,2° a 4,3° y 3,5°. En la caminata casi no cambia, así que ahí el problema es otro. No la apliqué a los clips existentes.
- No hay arranque directo de quieto a carrera, ni giros.
- Dedos sin captura. Pelo, ropa y manómetro sin movimiento propio.
- Godot sigue sin probarse en esta máquina.
- Lo revisé por láminas, curvas y mediciones, no viéndolo en movimiento.

## 7. Archivos

- `videos/humano01_caminar_correr_ABC.mp4`: dos secuencias, caminar, correr y volver a caminar, y correr y frenar. La columna A dice de qué captura sale cada tramo, por eso la figura cambia de persona.
- `glb/humano_01_locomocion_captura.glb` y `.blend`: once movimientos (`Idle`, `Walk_Start`, `Walk`, `Walk_Stop`, `Walk_To_Run`, `Run`, `Run_To_Walk`, `Run_Stop`, `Strafe_Left`, `Strafe_Right`, `Stealth`), cada uno con avance real y en el lugar (`_InPlace`), a 60 cuadros por segundo. **Reemplaza a los archivos de las carpetas anteriores.** El validador de Khronos da 0 errores.
- `img/`, `datos/` y `referencias/`: láminas, mediciones, ajustes y capturas originales.
- Créditos obligatorios: `LICENCIAS.md`.
