# UMBRAL: manejo de armas del humano 01, con pistola y con escopeta

Fecha: 01/01/2027. Rama: `caminata-captura-real-h01`, carpeta `armas_captura_h01`. Solo humano 01.

## 1. Qué hay

Los diecinueve movimientos ya hechos, llevados a las dos armas que el repositorio tenía previstas en `derivados/DESGLOSE_MOVIMIENTOS.md`: pistola compacta y escopeta de bombeo.

| | Arma baja | Apuntando |
|---|---|---|
| Pistola | 19 movimientos, en la mano derecha | 15 movimientos, a dos manos |
| Escopeta | 19 movimientos, a dos manos, cañón al piso. Al correr la cruza sobre el pecho | 15 movimientos, culata al hombro |

Apuntando faltan a propósito los cuatro con carrera (`Run`, `Walk_To_Run`, `Run_To_Walk`, `Run_Stop`): corriendo lleva el arma baja.

Más nueve acciones, parado:

| Acción | Duración | De dónde sale el movimiento |
|---|---|---|
| `Shotgun_Raise`, `Shotgun_Lower` | 0,45 y 0,55 s | el ritmo de las manos es de CMU 79_96, una persona que se echa al hombro un arma larga. El recorrido va de una pose de UMBRAL a la otra |
| `Shotgun_Aim_Fire` | 0,45 s | retroceso de la mano derecha de la misma toma, ampliado un 25 %. La subida del caño y la inclinación del torso están puestas a mano |
| `Shotgun_Aim_Pump` | 0,55 s | la separación entre las manos de la misma toma, llevada a 9,5 cm de carrera |
| `Shotgun_Aim_Load` | 1,70 s | **hecha a mano, sin captura**. Un cartucho por repetición, con la culata en el hombro |
| `Pistol_Raise`, `Pistol_Lower` | 0,50 y 0,52 s | el ritmo de CMU 79_96, que es de arma larga |
| `Pistol_Aim_Fire`, `Pistol_Aim_Reload` | 0,50 y 1,67 s | Universal Animation Library de Quaternius (CC0). **Es animación hecha a mano por un animador, no captura** |

## 2. Cómo se hicieron las variantes de movimiento

- **Piernas, pelvis y recorrido son los mismos de los clips sin arma.** No se tocaron, así que los tiempos, los pies y los empalmes son los que ya conocés, con sus mismas debilidades.
- No hay una captura armada para cada movimiento. El tronco, los brazos y las manos se acomodaron alrededor del arma siguiendo lo que medí en una persona que se mueve como con un arma larga (100STYLE, estilo "Swat"):
  - el arma gira junto con los hombros (correlación de 0,99);
  - los hombros acompañan a la pelvis en vez de girar al revés, como hacen al caminar con los brazos libres;
  - la mano de atrás conserva casi todo el rebote del paso y la de adelante bastante menos, y por eso el caño cabecea un poco.
- Apuntando, el vaivén se redujo a propósito para que la mira no se vaya.

| Caminando | Persona armada | Escopeta baja | Escopeta apuntando |
|---|---|---|---|
| Arma con hombros, correlación | 0,99 | 1,00 | 0,99 |
| Vaivén lateral del arma | 16,7° | 6,6° | 1,9° |
| Cabeceo del arma | 2,6° | 3,3° | 0,7° |

El vaivén quedó menor que el de la persona, que camina agazapada y exagera el gesto.

## 3. Cómo usarlos en el juego

- El arma se cuelga de `WeaponSocket_R` con un `BoneAttachment3D`: +Y es el caño, +Z arriba, origen en la empuñadura.
- Los nombres son `Arma_Postura_Movimiento`, por ejemplo `Shotgun_Aim_Walk`. Los que avanzan o giran también están como `_InPlace`.
- Se encadenan igual que los originales dentro de la misma postura. Para pasar de baja a apuntando, `Raise` y `Lower` empiezan y terminan en el primer cuadro del quieto.
- Para levantar, disparar o recargar caminando, aplicar la acción solo de `Spine` para arriba y dejar las piernas con el movimiento.
- El guardamano de la escopeta tiene que moverse con la mano izquierda al bombear. La curva, en metros y a 60 cuadros por segundo, está en `datos/eventos.json`, junto con los momentos de disparo, cargador y cartucho.
- **Las armas del video son modelos de prueba míos.** No están en los GLB. La pose está armada para un guardamano a 26 cm de la empuñadura y una culata a 36 cm. Con un arma de otro tamaño hay que ajustar `datos/ajustes_poses.json` y volver a generar.

## 4. Resultado medido

- Empalmes leídos de los GLB: 132, con 0,02 mm y 0,002° de diferencia como máximo.
- El GLB contra la pose calculada: 7 mm en el peor cuadro, en los gestos más rápidos, por pasar de 120 a 60 cuadros por segundo.
- Choques, mirando nueve cuadros por clip: el arma no entra en la cabeza y toca el cuerpo hasta 4 mm. El antebrazo izquierdo se apoya hasta 12 mm en el torso al frenar o bajar de la carrera con la escopeta.
- Las aceleraciones de los brazos en los movimientos no superan a las de los clips sin arma.
- El validador de Khronos da 0 errores en los dos archivos.

## 5. Qué sigue débil o sin hacer

- Lo revisé por láminas, curvas y mediciones, no viéndolo en movimiento.
- Godot sigue sin probarse en esta máquina.
- El ojo queda algo por encima de la línea de mira de la escopeta.
- El cargador y el cartucho no se ven: no hay objeto en la mano al recargar.
- No hay disparo con la escopeta o la pistola bajas, ni cambio de arma, ni recarga en sigilo.
- Las rodillas, el roce de piernas en `Walk` y el quiebre del pie en los giros de 90° se heredan de los clips originales.

## 6. Archivos

- `videos/humano01_armas_ABC.mp4`, 45 segundos: la escopeta junto a la persona armada, después una secuencia con cada arma desde tres cámaras a la vez, la recarga de cerca y los laterales y el sigilo.
- `glb/humano_01_pistola.glb`, `glb/humano_01_escopeta.glb` y sus `.blend`. No reemplazan al archivo de diecinueve movimientos sin arma.
- `img/poses_armas.png`: lámina de poses.
- `datos/` y `referencias/`: mediciones, ajustes, eventos y capturas.
- Créditos obligatorios: `LICENCIAS.md`.
