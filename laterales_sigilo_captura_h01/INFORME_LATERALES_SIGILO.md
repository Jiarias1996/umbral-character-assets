# UMBRAL: laterales y sigilo del humano 01 desde captura real

Fecha: 01/01/2027. Rama: `caminata-captura-real-h01`, carpeta `laterales_sigilo_captura_h01`. Mismo método que la caminata y la carrera. Solo humano 01.

## 1. Capturas elegidas

Medí 49 archivos de CMU (algunos son la misma toma con dos números) sobre su esqueleto original: cuánto se parece el final del ciclo al principio, ruido de los marcadores, dirección del avance, rodillas y si los pies quedan quietos al apoyar.

| Movimiento | Captura | Por qué |
|---|---|---|
| Lateral izquierdo | CMU 69, toma 59, cuadros 498 a 620 | paso lateral sin cruzar las piernas, pies inmóviles al apoyar, menos de 1 mm de ruido |
| Lateral derecho | CMU 69, toma 62, cuadros 502 a 624 | la misma persona hacia el otro lado. **No está espejado** |
| Sigilo | CMU 136, toma 09, cuadros 886 a 1030 | caminata agachada continua, el ciclo que mejor cierra (0,9 cm de diferencia media) y 0,3 mm de ruido |

Descarté la 141_33 porque sus pies se mueven mientras apoyan, la 143_40 porque cruza las piernas y las botas chocarían, y las 139_31 y 139_32 porque su ciclo no cierra. La 139_29, un avance cauteloso casi de pie y más asimétrico, funciona bien en este esqueleto y queda como opción para otro clip.

Clavículas y muñecas vienen de 100STYLE (`Neutral_SW` y `Crouched_FW`), acopladas por fase, porque CMU no las grabó.

## 2. Resultado medido

| | Lateral izquierdo | Lateral derecho | Sigilo |
|---|---|---|---|
| Velocidad | 0,50 m/s | 0,53 m/s | 0,77 m/s |
| Ciclo | 1,02 s, un paso completo | 1,02 s, un paso completo | 1,20 s, dos pasos |
| Sube y baja de la pelvis contra la captura | correlación 0,999 | 0,993 | 0,989 |
| Rodillas, diferencia media izq. / der. | 7,6° / 6,5° | 5,0° / 5,1° | 2,9° / 3,7° |
| Caderas, diferencia media izq. / der. | 5,6° / 3,1° | 3,7° / 2,8° | 2,2° / 2,8° |
| Pies, diferencia media izq. / der. | 1,4° / 0,7° | 1,0° / 1,3° | 2,4° / 2,5° |
| Codos, diferencia media | 0,1° | 0,1° | 0° |
| Brazos más abiertos que la persona, izq. / der. | 4,5° / 12,6° | 8,0° / 11,2° | 11,7° / 12,3° |
| Deslizamiento máximo de la suela por cuadro de 120 Hz | 2,9 mm | 3,5 mm | 1,4 mm |
| Suela dentro del piso, máximo | 0,1 mm | 0,1 mm | 1,8 mm |

La caminata va a 1,14 m/s: los laterales son pasos cautelosos, bastante más lentos.

## 3. Lo que hubo que resolver

- **Avance de costado:** el método solo sabía avanzar hacia adelante. Lo amplié; comprobé que la caminata y la carrera dan exactamente lo mismo que antes.
- **Apoyo de punta:** en el lateral el pie que abre el paso apoya primero la punta y después el talón. Se respeta, y la suela rueda también sobre sus bordes.
- **Salto al despegar:** un pie giraba de golpe en un solo cuadro al dejar el piso. Corregido: las aceleraciones de los pies volvieron al nivel de la captura.
- **Botas:** con los pies juntos se atravesaban hasta 3 cm. Separé cada pie 2,5 cm (izquierdo) y 1 cm (derecho).
- **Espalda del sigilo:** el torso quedaba más derecho que en la captura porque casi toda la inclinación caía en el pecho. Ahora también se curva la zona lumbar, como en la persona real.

## 4. Qué sigue débil o sin hacer

- En el sigilo los brazos casi no se mueven y cuelgan al costado. Es así en la captura; no agregué movimiento inventado.
- Las mangas y el cinturón obligan a llevar los brazos entre 5° y 13° más abiertos que la persona real. Quedan roces de hasta 1,4 cm entre la manga y el torso, y de 0,8 cm entre la mano y el muslo en el sigilo.
- En los laterales la pelvis queda girada entre 5° y 11° hacia la izquierda, y la cabeza mira hacia donde va (26° a la izquierda, 13° a la derecha). Si el juego va a hacer que apunte al frente, eso se corrige encima.
- Los ciclos son cortos y se repiten. No hay arranque, frenada, giros ni transiciones entre movimientos.
- No hay lateral rápido, lateral agachado, retroceso ni quieto en sigilo.
- Dedos fijos, semicerrados. Pelo, ropa y manómetro sin movimiento propio.
- Godot sigue sin probarse en esta máquina.
- Lo revisé por láminas, curvas y mediciones, no viéndolo en movimiento.

## 5. Archivos

- `videos/humano01_laterales_ABC.mp4` y `videos/humano01_sigilo_ABC.mp4`: captura, esqueleto y personaje, a velocidad normal y a la mitad. La captura se ve al 97 % de su tamaño y con los extremos del ciclo unidos.
- `glb/humano_01_locomocion_captura.glb` y `.blend`: `Walk`, `Run`, `Strafe_Left`, `Strafe_Right` y `Stealth`, cada uno con avance real y en el lugar (`_InPlace`), a 60 cuadros por segundo. **Reemplaza a los archivos de las carpetas de la caminata y la carrera.** El validador de Khronos da 0 errores y los cinco ciclos cierran exactos al reproducirlos fuera de Blender.
- `img/`: láminas de fases y curvas. `datos/`: mediciones y ajustes. `referencias/`: capturas originales usadas.
- Créditos obligatorios: `LICENCIAS.md`.
