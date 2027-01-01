# UMBRAL: pulido de todos los movimientos del humano 01

Fecha: 01/01/2027. Rama: `caminata-captura-real-h01`, carpeta `pulido_captura_h01`. Solo humano 01.

**Los tres archivos de esta carpeta reemplazan a los anteriores.** Tienen los mismos nombres de clips, las mismas duraciones y los mismos empalmes. El recorrido de cada clip cambia 6 cm como máximo.

## 1. Rodillas

Era lo más débil. La pierna de atrás no se estiraba y, al arrancar y frenar, el pie apoyaba con la rodilla muy doblada.

Ahora cada toma se ajusta contra la persona capturada: la altura de la pelvis, el lugar donde cae cada pie y el pie en el aire se resuelven juntos para que la rodilla se doble como en la captura. Los pies apoyados no se mueven.

Diferencia media de la rodilla con la captura, en grados, izquierda y derecha, medida en cada toma antes de engancharla:

| Toma | Antes | Ahora |
|---|---|---|
| Caminata | 5,7 y 6,7 | 2,1 y 2,2 |
| Carrera | 7,2 y 7,0 | 1,6 y 1,4 |
| Arranque y frenada | 10,4 y 7,9 | 2,6 y 2,5 |

La rodilla nunca baja de unos 10 grados, aunque la persona la trabe del todo, para que la pierna no se vea rígida. El resto está en `datos/rodillas_vs_captura.txt`.

## 2. Roces

- **Piernas:** en `Walk` se metían hasta 1,7 cm una en la otra. Ahora, el pie en el aire pasa por afuera. Quedan sin tocarse en 18 de los 19 movimientos. En `Walk_Turn_Left_90` queda un roce de 4 mm.
- **Manos:** en `Walk`, la izquierda entraba 2,1 cm en el muslo; quedan 0,9 cm.
- **Brazos en el quieto:** los antebrazos ya no tocan el cuerpo. Antes entraban 1,8 cm.
- **Mangas:** quedan contactos de hasta 1,9 cm al pasar de caminar a correr, y de 2,5 cm en la axila en la media vuelta parado a la derecha.

## 3. Pies

El quiebre de un cuadro al despegar ya no está en los giros de 90° parado: la aceleración de la punta bajó de 110 a entre 33 y 45 m/s². También se suavizó en la caminata, el arranque y el resto.

## 4. Armas

- **Escopeta:** ahora apoya la cara en la culata y el ojo queda a la altura de la mira. Antes quedaba unos 5 cm más arriba.
- **Recarga de la pistola:** rehice el recorrido de la mano izquierda. Saca un cargador del cinturón y lo mete en la empuñadura. El movimiento de la pistola sigue siendo el de Quaternius. La mano izquierda está **animada a mano**, sin captura.
- **Cargador y cartucho visibles** en el video; el cargador se ve mejor desde su derecha, porque es oscuro. En `datos/eventos.json` está cuándo aparecen y su posición en la mano, colgados de `WeaponSocket_L`, más la curva de la corredera al disparar.
- Las setenta y siete animaciones con armas se regeneraron sobre las piernas corregidas.

## 5. Comprobado

- 159 empalmes leídos de los GLB (27 sin arma y 132 con armas): 0,02 mm y 0,002° de diferencia como máximo.
- El validador de Khronos da 0 errores en los tres archivos.
- Comparé los diecinueve movimientos antes y después en deslizamiento, piso y aceleraciones: `datos/calidad_19_clips.txt`.

## 6. Qué quedó peor o sin resolver

- El pie sigue teniendo un quiebre fuerte al frenar la carrera y al bajar a caminar. Casi no cambió.
- Al frenar desde la caminata, el pie patina un poco más en el cuadro en que apoya: 5,8 mm contra 3,4.
- La suela entra hasta 6,4 mm en el piso al pasar de caminar a correr. Antes eran 3,9 mm.
- La punta del pie es más brusca en los giros caminando: pasó de 37 a 94 m/s² en el de 90° a la izquierda, por el rodeo que hace para no tocar la otra pierna.
- Al apuntar, la culata entra entre 4 y 15 mm en la mejilla. Con el modelo de arma definitivo conviene reajustarlo.
- Caminando, puede tardar hasta 2,2 segundos en empezar a frenar, correr o girar. Eso no lo toqué.
- Dedos sin captura al moverse sin arma. Pelo, ropa y manómetro sin movimiento propio.
- Lo revisé por láminas, curvas y mediciones, no viéndolo en movimiento. Godot sigue sin probarse en esta máquina.

## 7. Archivos

- `videos/humano01_pulido_antes_ahora.mp4`, 43 segundos: captura, antes y ahora, en la caminata y la carrera; una secuencia larga antes y ahora; y las recargas.
- `img/`: láminas de la caminata, la carrera y las dos recargas.
- `glb/` y `blender/`: `humano_01_locomocion_captura`, `humano_01_pistola` y `humano_01_escopeta`.
- `datos/`: mediciones, ajustes y eventos.
- `LICENCIAS.md`: todas las fuentes y los créditos obligatorios. En el pulido no se sumó ninguna captura nueva.
