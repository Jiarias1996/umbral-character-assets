# UMBRAL, humano 01: golpes y muertes, estados de terror y expresión en la cara

Fecha: 01/01/2027. Rama: `caminata-captura-real-h01`. Solo humano 01.

**Los tres archivos de esta carpeta reemplazan a los de `retroceso_disparo_respuesta_h01`.** Traen todo lo anterior más lo nuevo: 84 movimientos sin arma, 193 con pistola y escopeta, 15 capas y 26 animaciones de la cara. La cara y las capas están en los tres; los golpes y los estados, en `humano_01_locomocion_captura`.

## 1. Golpes, caídas y muertes

| Movimiento | Dura | De dónde sale |
|---|---|---|
| `Hit_Front`, `Hit_Back`, `Hit_Left`, `Hit_Right` | 1 s | pasos de CMU 76_11, 19_05 y 19_06; el golpe, a mano |
| `Stagger_Back` | 2,1 s | CMU 76_11; el golpe, a mano |
| `Knockdown_Back` | 1,6 s | CMU 90_18, más un empujón a mano |
| `Down_Back_Idle`, `Down_Front_Idle` | 4,4 s | poses de captura; respiración a mano |
| `GetUp_Back`, `GetUp_Front` | 3,7 s | CMU 140_08 y 140_01 |
| `Death_Back` | 2 s | CMU 76_11 y 140_08 al revés; cabeza y brazos flojos a mano |
| `Death_Front` | 1,8 s | CMU 140_01 al revés, con tiempos de caída |
| `Add_Hit_*` (4 capas) | 0,5 s | a mano; para recibir golpes con un arma o caminando |

**No encontré ninguna captura gratuita de una persona que recibe un golpe de verdad.** Los pasos, las caídas y las levantadas son de personas; el golpe en sí, los primeros 0,1 a 0,5 segundos, está animado a mano.

El cuerpo entero apoya en el piso: nada entra más de 5 mm, salvo la cola de pelo, que entra hasta 28 mm cuando está boca arriba.

## 2. Estados de terror

| Estado | Movimientos | De dónde sale |
|---|---|---|
| Alerta | `Idle_Alert` con entrada y salida, `Idle_Look_Around` | CMU 140_06 y 77_04 |
| Asustada | `Scared_Enter`, `Scared_Idle`, `Scared_Exit` | CMU 79_73 |
| Caminar con miedo | `Scared_Walk` con arranque y frenada | CMU 142_17, 0,5 m/s |
| Correr escapando | `Scared_Run` con arranque y frenada | piernas de la carrera que ya tenía; torso de 100STYLE, mirando atrás |
| Herida | `Injured_Idle` e `Injured_Walk`, con entradas y salidas | CMU 91_26, 0,8 m/s |
| Rengueando | `Limp_Run` con arranque y frenada | 100STYLE, 1,1 m/s |
| Acurrucada | `Cower_Enter`, `Cower_Idle`, `Cower_Exit` | CMU 77_09 |
| Capas | `Breath_Calm`, `Breath_Heavy`, `Look_*` | a mano: nadie captura la respiración |

Las manos apoyan de verdad en la ropa o en la cabeza: la distancia típica es de 0 a 2 mm.

## 3. La cara

El modelo no tenía párpados que cerraran, ojos que giraran ni boca por dentro: el iris estaba pintado y los labios eran un pliegue. Le hice todo eso en el archivo de entrega. Los originales no se tocaron.

- **Formas:** 28, para párpados, cejas, mejillas, nariz, labios y mandíbula.
- **Ojos:** giran y los párpados los acompañan. Al cerrar no queda hueco.
- **Animaciones:** parpadeo, mirada, neutra, alerta, miedo, dolor, esfuerzo, sobresalto, golpe, grito y cara sin vida.
- **Parecido:** la piel vieja queda a menos de 0,01 mm de donde estaba. Los párpados y los labios son nuevos y difieren, en general, entre 0,2 y 0,7 mm, y hasta unos 2,7 mm en los párpados, porque la abertura ahora coincide con el ojo pintado.

La cara está animada a mano, sin captura. Ahora tiene 44.665 triángulos en total; antes eran 26.577.

## 4. Comprobado al juntar todo

- 454 empalmes leídos de los tres GLB: 0,02 mm y 0,002° de diferencia como máximo.
- Los clips del GLB difieren de las poses calculadas en menos de 1 mm.
- El validador de Khronos da 0 errores en los tres.
- Agregar la cara no cambió ninguna animación del cuerpo.

## 5. Qué queda flojo

- `Hit_Left` y `Hit_Right` son la misma toma espejada, y `Hit_Front` empieza igual que `Stagger_Back`.
- `Knockdown_Back` sale de un resbalón: los pies se van hacia adelante. `Death_Back` es la menos violenta, porque pasa por una sentada.
- `Limp_Run` es un trote rengo, no una carrera. `Idle_Alert` es muy agachada.
- `Scared_Idle` dura 2,8 s y se abraza y se suelta en cada vuelta: se nota si queda mucho en pantalla.
- En los estados quietos, los hombros no suben por el miedo.
- El antebrazo izquierdo entra unos 25 mm en la campera al caminar herida.
- La cara no tiene arrugas finas ni pestañas, y en primer plano se ven unos parches bajo el mentón que vienen del modelo original.
- Los dedos no tienen captura.
- No hay versiones con arma de los estados de terror. Las capas de golpe, respiración y mirada sí van con armas.
- Lo revisé por láminas y mediciones, no viéndolo en movimiento. Nada se probó en Godot.

## 6. Archivos

- `videos/humano01_golpes_terror_cara.mp4`, 55 segundos.
- `glb/` y `blender/`: los tres archivos.
- `MOVIMIENTOS_FALTANTES.md`: la lista actualizada. Quedan 134, 30 de ellos imprescindibles.
- `COMO_USARLO_EN_GODOT.md`, `LICENCIAS.md`, `datos/` e `img/`.
