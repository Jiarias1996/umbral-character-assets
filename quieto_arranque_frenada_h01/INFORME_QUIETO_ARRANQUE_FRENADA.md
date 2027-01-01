# UMBRAL: quieto, arranque y frenada del humano 01 desde captura real

Fecha: 01/01/2027. Rama: `caminata-captura-real-h01`, carpeta `quieto_arranque_frenada_h01`. Mismo método que los movimientos anteriores. Solo humano 01.

## 1. Capturas elegidas

Busqué en 726 tomas de CMU personas que empiezan quietas y salen caminando derecho, o que caminan y se detienen.

| Movimiento | Captura | Por qué |
|---|---|---|
| Arranque y frenada | CMU 104, toma 19 ("CasualWalk"), cuadros 70 a 885 | la misma persona, en una sola toma, está quieta, arranca, camina derecho, frena y vuelve a quedarse quieta |
| Quieto | CMU 82, toma 08, cuadros 30 a 794 | 6,4 segundos de pie, con los pies fijos, respiración, cambios de peso y una mirada hacia el costado |

Descarté las tomas 131 (imitan a Michael Jackson) y 133 (imitan a un bebé), aunque sus títulos dicen "Start Walk Stop" y "Walk Stop Walk", y la 137_29 porque la persona gira.

## 2. Qué hay en cada clip

| Clip | Duración | Empieza en | Termina en |
|---|---|---|---|
| `Idle` | 6,37 s | | se repite solo |
| `Walk_Start` | 2,67 s, avanza 2,0 m | primer cuadro de `Idle` | primer cuadro de `Walk` |
| `Walk_Stop` | 3,32 s, avanza 1,8 m | primer cuadro de `Walk` | primer cuadro de `Idle` |

Leídos del GLB final, los cinco empalmes (quieto con quieto, quieto con arranque, arranque con caminata, caminata con frenada y frenada con quieto) coinciden: 0,02 mm y 0,002° de diferencia como máximo. La velocidad también sigue: el mayor cambio en un empalme con la caminata es de 0,15 m/s, en una rodilla.

## 3. Cómo se engancharon

- El arranque y la frenada vienen de una persona y la caminata de otra. Las dos capturas avanzan juntas, sincronizadas por el apoyo de los talones, y cada pie cambia de una a la otra **mientras está en el aire**. Así un pie apoyado nunca resbala por el empalme.
- El quieto se apoya en la misma posición de pies con la que arranca y termina la otra toma.
- No hay movimiento inventado: entre captura y captura solo hay mezcla, y las piernas se resuelven de nuevo sobre la pelvis y los pies mezclados.

## 4. Lo que hubo que corregir

- **Piso de la captura:** el esqueleto de la toma 104_19 flotaba hasta 2,4 cm por debajo y 3 cm por encima del piso mientras el pie estaba apoyado. Eso hacía que el personaje apoyara con la rodilla doblada unos 50° cuando la persona apoyaba con unos 20°. Ahora se mide y se compensa. Al apoyar queda en general entre 25° y 35°.
- **Quieto agachado:** las rodillas quedaban dobladas unos 22°. Ahora 12° y 20°.
- **Pierna estirada de golpe:** en el arranque una rodilla daba un tirón al llegar al límite. La pelvis baja unos milímetros antes de que pase.

## 5. Resultado medido

| | Diferencia con la captura |
|---|---|
| Pelvis y tórax, rotación | 0,4° y 0,5° |
| Hombros | 0,6° y 0,9° |
| Codos | 0° y 0,1° |
| Pies | 3,4° y 3,1° |
| Caderas | 8,7° y 6,5° |
| Rodillas | 14,8° y 10,5° |
| Brazos más abiertos que la persona | 10,1° y 12,7° |

Son promedios de la toma completa, izquierda y derecha. Deslizamiento máximo de la suela apoyada, por cuadro de 120 Hz: 0,1 mm en quieto, 1,8 mm en arranque y 4,1 mm en frenada. La suela entra 2,2 mm en el piso como máximo.

## 6. Qué sigue débil o sin hacer

- Las rodillas son lo más lejano a la captura: cuando la pierna viene hacia adelante quedan más dobladas que en la persona real.
- Las mangas rozan el arnés y el torso hasta 2 cm, también en quieto, y la mano izquierda roza 1,7 cm al frenar.
- `Walk_Start` termina y `Walk_Stop` empieza en un solo punto de la caminata. Si el jugador suelta el control en otro momento, el juego tiene que esperar hasta 2,2 s o mezclar. Para responder más rápido harían falta frenadas desde cada pie.
- La frenada dura 3,3 s porque incluye los últimos pasos de caminata y el momento de acomodarse. El cuerpo ya casi no avanza a los 2,5 s.
- No hay arranque ni frenada de la carrera, ni pasaje de caminata a carrera, ni giros.
- Hay un solo quieto, tranquilo. En 6,4 s la mirada al costado se nota repetida si el personaje queda mucho tiempo parado.
- Dedos fijos. Pelo, ropa y manómetro sin movimiento propio.
- Godot sigue sin probarse en esta máquina.
- Lo revisé por láminas, curvas y mediciones, no viéndolo en movimiento.

## 7. Archivos

- `videos/humano01_quieto_arranque_frenada_ABC.mp4`: la secuencia completa. La columna A muestra de qué captura sale cada tramo, por eso la figura cambia de persona al pasar por la caminata.
- `glb/humano_01_locomocion_captura.glb` y `.blend`: ocho movimientos (`Idle`, `Walk_Start`, `Walk`, `Walk_Stop`, `Run`, `Strafe_Left`, `Strafe_Right`, `Stealth`), cada uno con avance real y en el lugar (`_InPlace`), a 60 cuadros por segundo. **Reemplaza a los archivos de las carpetas anteriores.** El validador de Khronos da 0 errores.
- `img/`, `datos/` y `referencias/`: láminas, mediciones, ajustes y capturas originales.
- Créditos obligatorios: `LICENCIAS.md`.
