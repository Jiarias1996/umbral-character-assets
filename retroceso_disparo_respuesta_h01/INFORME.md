# UMBRAL, humano 01: cara, retroceso, disparo en movimiento y respuesta rápida

Fecha: 01/01/2027. Rama: `caminata-captura-real-h01`. Solo humano 01.

**Los tres archivos de esta carpeta reemplazan a los de `pulido_captura_h01`.** Traen todo lo anterior más lo nuevo: 47 movimientos sin arma, 193 con pistola y escopeta, y 5 capas de disparo y recarga.

## 1. La cara

**Causa:** la cara no estaba pegada del todo a la cabeza. En la boca y el mentón, solo cerca de la mitad del peso seguía al hueso `Head`; el resto seguía al cuello y al pecho. Cada vez que giraba el cuello, la cara se estiraba.

**Arreglo:** cara, ojos, orejas y pelo siguen ahora solo a la cabeza. La piel se dobla entre la mandíbula y el cuello del pulóver. La cara en reposo, los triángulos y los huesos son los mismos de antes.

| Cuánto se deformaba, en mm | Antes, máximo | Antes, promedio | Ahora |
|---|---|---|---|
| Piel de la cara | 83,5 | 8,9 | 0 |
| Boca | 72,4 | 20,1 | 0 |
| Ojos | 37,8 | 9,7 | 0 |
| Orejas | 44,6 | 6,1 | 0 |

Medido en 96 movimientos. El peor caso era la media vuelta a la derecha.

También corregí dos poses que eso tapaba:

- En las medias vueltas a la derecha, la cabeza apuntaba hasta 42° para arriba. Ahora, 20° como máximo.
- Al apuntar con la escopeta, la culata se metía unos 15 mm en la mejilla. El informe anterior decía de 4 a 15, y era poco. Ahora son unos 4,5 mm en lo habitual y menos de 11, salvo un momento de 16 mm en la media vuelta a la derecha parada.

## 2. Retroceder

`Walk_Back_Start`, `Walk_Back` y `Walk_Back_Stop`, sin arma, con el arma baja y apuntando. Los tres salen de una sola toma de CMU, la 113_01, sin espejar: la persona está quieta, retrocede y vuelve a quedar quieta. Va a 0,65 m/s.

La persona capturada caminaba mirando unos 50° sobre el hombro derecho. Dejé el 20 % de ese giro, para que mire hacia adelante, a la amenaza. Al arrancar echa un vistazo corto hacia atrás.

## 3. Disparar y recargar en movimiento

Con las dos armas, sobre caminar, retroceder, ir a cada costado y sigilo. Las piernas son exactamente las del movimiento.

- **Capas aditivas (5):** responden en el momento. Son para el protagonista.
- **Clips enteros (20):** empiezan y terminan en el ciclo. Son para el NPC y para recargar agachada, donde la capa deja la mano entre 3 y 7 cm corrida.

## 4. Responder más rápido

Antes solo podía salir de la caminata en un punto del ciclo. Ahora sale en cualquiera de los cuatro pasos, y de la carrera en los dos.

| Orden | Antes: espera / efecto | Ahora: espera / efecto | Se cuenta hasta |
|---|---|---|---|
| Frenar caminando | 2,2 / 4,3 s | 0,6 / 1,5 s | casi quieta |
| Caminar a correr | 2,2 / 2,3 s | 0,6 / 0,7 s | corriendo |
| Girar 90° caminando | 2,2 / 3,0 s | 0,6 / 1,4 s | mitad del giro |
| Girar 180° caminando | 2,2 / 3,1 s | 0,6 / 1,5 s | mitad del giro |
| Frenar la carrera | 0,8 / 2,3 s | 0,4 / 1,2 s | casi quieta |
| De quieta a correr | 2,8 s | 0,9 s | corriendo |

Son los peores casos. Hay 25 clips nuevos sin arma y 84 con armas. `datos/puntos_de_salida.json` tiene la tabla para el motor y `COMO_USARLO_EN_GODOT.md` explica cómo usarla.

Las salidas sobre el otro pie usan la misma toma espejada. `Run_Start` sale de CMU 143_03 y `Run_Stop_Quick`, de CMU 143_02.

## 5. Comprobado

- 386 empalmes leídos de los GLB: 0,02 mm y 0,002° de diferencia como máximo.
- Los clips del GLB difieren de las poses calculadas en menos de 1 mm.
- El validador de Khronos da 0 errores en los tres archivos.
- En el retroceso, las rodillas quedan a unos 3° de la captura en promedio.

## 6. Qué queda flojo

- La cara no tiene expresión ni parpadeo: el modelo no trae huesos ni formas faciales.
- La cola de pelo va rígida con la cabeza y roza el cuello de la campera cuando se echa atrás. En el giro extremo queda un pliegue oscuro sobre el pulóver.
- En la frenada rápida de la carrera, las rodillas se tocan hasta 8 mm y la mano izquierda frena de golpe.
- En los cambios a correr sobre el otro pie, el brazo derecho entra hasta 31 mm en la axila.
- La punta del pie es brusca al arrancar y al frenar la carrera.
- Cada giro caminando sigue durando entre 2 y 3 segundos una vez que empieza.
- No hay pase directo de avanzar a retroceder, ni arranque y frenada para los laterales y el sigilo.
- La mano izquierda al recargar sigue hecha a mano, sin captura.
- Lo revisé por láminas y mediciones, no viéndolo en movimiento. Nada se probó en Godot, tampoco las capas.

## 7. Archivos

- `videos/humano01_cara_retroceso_disparo_respuesta.mp4`, 58 segundos.
- `glb/` y `blender/`: los tres archivos.
- `MOVIMIENTOS_FALTANTES.md`: lo que falta para NPC y protagonista, con la toma candidata de cada uno.
- `COMO_USARLO_EN_GODOT.md`, `LICENCIAS.md`, `datos/` e `img/`.
