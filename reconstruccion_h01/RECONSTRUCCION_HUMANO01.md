# UMBRAL — Reconstrucción del humano 01: esqueleto, rig, brazos y carrera

Fecha: 01/01/2027. Rama: `reconstruccion-humano01` (sale de `overhaul-animacion-fase2`). Los originales y las versiones anteriores no se tocaron.

## 1. Diagnóstico

**Causa principal: la pose de los brazos estaba mal diseñada en el código de la carrera.** La versión anterior ubicaba las manos con IK en objetivos fijos: siempre a la altura del pecho, a 25–35 cm del centro del cuerpo, con la mano apuntando hacia adelante y el codo empujado hacia afuera. El antebrazo quedaba casi horizontal durante todo el ciclo. Eso es la "bandeja invisible".

**Causa secundaria: la postura de reposo de los brazos.** Al caminar y en reposo, el brazo colgaba separado 27° del cuerpo, con la mano a 40 cm del centro. Ese ángulo venía de un valor fijo (64° desde la pose en T), no de la forma real del cuerpo.

**Problemas reales del esqueleto, menores:**
- La articulación del hombro estaba 2,2 cm adelante y 1,1 cm adentro del centro anatómico (encima del pliegue de la axila).
- El eje del brazo y del antebrazo corría unos 2 cm por delante del centro de la malla.
- Los ejes locales de brazos y piernas seguían convenciones distintas.

Estos puntos no causaban la bandeja, pero empeoraban el giro del hombro. Se corrigieron igual.

**Lo que se descartó con pruebas:**
- No hay restricciones, drivers, capas NLA activas, shape keys ni modificadores extra que agreguen movimiento encima de los clips.
- No hay retargeting: los clips se generan directamente sobre este esqueleto, así que no hay rotaciones copiadas entre esqueletos distintos.
- La exportación no deforma nada. El archivo glTF, reproducido por un motor independiente, da las mismas posiciones que Blender.
- Pesos: todos normalizados (suma 1,0), ningún vértice sin peso, máximo 4 influencias y ningún vértice asignado a un hueso del lado contrario.

## 2. Las cinco pruebas de aislamiento

| Prueba | Estado | Resultado |
|---|---|---|
| 1. Animación sobre su esqueleto de origen | no aplica | No hay animación de origen ni esqueleto fuente: los clips se calculan directamente sobre el esqueleto de UMBRAL. El defecto ya estaba en los objetivos que el código le daba a la IK de la carrera |
| 2. Reproducción en Blender | hecha | bandeja medida: antebrazo entre −20° y +5° respecto de la horizontal todo el ciclo, manos a 0–5 cm de la altura del pecho, separación del brazo hasta 20° |
| 3. Sin IK ni capas adicionales | hecha | el rig no tiene ninguna restricción ni capa activa; los clips están horneados, así que la reproducción es idéntica a la prueba 2 |
| 4a. Exportado y reproducido fuera de Blender | hecha, con un evaluador propio | leí el .glb con un reproductor independiente escrito para esta prueba (muestreo, interpolación esférica de cuaterniones, matrices de bind, como hace un motor). Diferencia con Blender: menos de 0,01 mm en los 58 huesos y en todos los cuadros de Run, Walk e Idle, antes y después. Matrices de bind inversas correctas (error 0,0000016) |
| 4b. Validador oficial de Khronos | hecha | 0 errores y 1 aviso: la malla con skin queda dentro del nodo del esqueleto (normal en exportaciones de Blender). El aviso de tangentes faltantes se corrigió exportándolas |
| 4c. Godot sin AnimationTree | **no hecha** | autorizaste instalar Godot, pero esta máquina no puede descargarlo: godotengine.org y las descargas de GitHub de Godot están bloqueadas por la red |
| 5. Dentro del juego | **no hecha** | el proyecto de Godot del juego no está en el repo |

## 3. Auditoría y corrección del esqueleto

| Punto | Antes | Después |
|---|---|---|
| Escalas del objeto y la malla | 1,0 uniforme, sin negativas | igual |
| Pose de reposo | T (brazos a 0,6° de la horizontal, codo con 10° de flexión) | igual: no hacía falta cambiarla |
| Hombro (cabeza del húmero) | x 0,157 · y 0,030 · z 1,345 | x 0,168 · y 0,052 · z 1,337 (2,6 cm) |
| Codo | en el eje | recentrado 1,5 a 2,5 mm |
| Muñeca | 1 cm adelante del centro del antebrazo | recentrada (9,5 mm) |
| Ejes locales del brazo | el eje Z era la bisagra del codo | el eje X es la bisagra del codo, igual que en rodillas y piernas |
| Simetría de brazos | error máximo de ejes 0,5° | 0° (se promedia izquierda y derecha; la malla de los brazos es simétrica) |
| Simetría de piernas | diferencia de 3 a 5 cm | sin cambio: la malla tiene los pies separados de forma asimétrica y el esqueleto la sigue |
| Proporciones | brazo/antebrazo 1,27 (referencia humana ~1,27) | 1,22 |
| Pesos | normalizados, máx. 4 influencias, ningún vértice del lado contrario | igual |
| Huesos de apoyo | giro de antebrazo y volumen de codo y rodilla | realineados al brazo corregido |

Prueba de deformación después de la corrección: muñeca girada 90° conserva el 91 % del volumen, codo a 130° el 84 %, rodilla a 120° el 97 %, hombro levantado 70° el 99 %.

Los pesos se conservaron porque se guardan por vértice y por hueso. Los huesos se movieron 2,6 cm como máximo. No reconstruí el esqueleto entero porque la auditoría no encontró fallas estructurales que lo justifiquen. Tampoco usé la unión por vóxel desde cero: la actual ya era geodésica por vóxel y pasó las pruebas.

## 4. Brazos nuevos

Los brazos ya no se ubican con objetivos de IK. Cada pose se define con ángulos anatómicos medidos en el tórax:

- flexión y extensión del hombro (plano sagital)
- separación del cuerpo (abducción)
- rotación del húmero
- flexión del codo
- pronación y supinación del antebrazo, repartida entre la muñeca y el hueso de giro
- flexión de la muñeca
- adelantamiento y elevación de la clavícula

Al separar el brazo del cuerpo, la bisagra del codo se inclina y el antebrazo flexionado tendería a cruzar delante del cuerpo (era el defecto que todavía se veía en la primera prueba de frente). Lo compenso con rotación externa del húmero proporcional a esa separación, así el antebrazo queda en un plano casi sagital.

La separación del brazo no es un número fijo. En cada cuadro se calcula la mínima que evita que codo, antebrazo y mano atraviesen el torso o la cadera, medidos sobre la malla real, y después se suaviza. Este personaje tiene una cadera muy ancha (25 cm de semiancho con el arnés y el cinturón), así que la mano al costado no puede quedar a menos de unos 30 cm del centro sin atravesar la cadera.

### Carrera hecha por poses clave

Poses clave para el brazo izquierdo; el derecho es el mismo medio ciclo después:

| Fase | Hombro | Codo | Qué pasa |
|---|---|---|---|
| Apoyo del pie izquierdo | −40° (atrás) | 74° | la mano pasa junto a la cadera, el brazo derecho está adelante |
| Paso intermedio | 6° | 88° | el brazo cruza el costado del cuerpo |
| Apoyo del pie derecho | +42° (adelante) | 102° | la mano llega a la altura del pecho, cerca del centro sin cruzarlo |
| Vuelta | −8° | 82° | el codo se abre al volver atrás |

Se interpolan con un spline periódico. La clavícula acompaña: 5° atrás y 6° adelante, con 2,5° de elevación en el avance. El tórax rota en sentido contrario a la pelvis con más amplitud que en la caminata. Las manos van relajadas y semicerradas, con el pulgar arriba.

### Antes y después, brazo izquierdo en la carrera (cuadro a cuadro)

| Métrica | Antes | Después | Referencia de carrera real (aprox.) |
|---|---|---|---|
| Hombro (atrás / adelante) | −42° / +18° | −41° / +43° | −40° / +40° |
| Codo | 86° a 115° | 74° a 102° | 70° a 110° |
| Inclinación del antebrazo | −18° a +5° (horizontal todo el ciclo) | −53° a +39° | cambia con la fase |
| Altura de la mano respecto del pecho | 0 a +5 cm (fija) | −14 a +19 cm | de la cadera al pecho |
| Mano adelante, distancia al centro del cuerpo | 24 cm, con el antebrazo cruzado | 20 cm, con el antebrazo hacia adelante y arriba | cerca del centro sin cruzarlo |
| Separación del brazo | −5° a 20° | 11° a 20° | pequeña, según el cuerpo |
| Choques brazo-torso (peor cuadro) | 592 triángulos | 0 | — |

### Caminata y reposo

| Métrica | Antes | Después |
|---|---|---|
| Separación del brazo | 26° a 28° fija | 17° a 21° (la mínima que permite la cadera) |
| Mano respecto del centro del cuerpo | 40 cm | 30 cm |
| Inclinación del antebrazo | −57° a −63° | −66° a −71° (más vertical) |

## 5. Otras pruebas de la versión nueva

| Prueba | Resultado |
|---|---|
| Deslizamiento de pies | 0 a 1,1 mm; 2,4 mm en Run_Stop |
| Penetración en el piso (malla completa) | ninguna: el punto más bajo queda entre +1,7 y +3,1 mm |
| Dedos que se atraviesan | 1 vértice en Idle, como antes |
| Brazo contra torso | Run, Run_Start y Run_Stop: 0. Walk, Walk_Start y Walk_Stop: 16 a 52 triángulos del brazo derecho contra el costado del pecho, en la axila |
| Saltos de rotación y cierre de bucles | 0 saltos de cuaternión, bucles cerrados a 0° |
| Velocidad angular máxima | carrera 39°/cuadro (pierna, normal en carrera) |

## 6. Repositorios evaluados

| Herramienta | Licencia | ¿Sirve acá? |
|---|---|---|
| glTF Validator (Khronos) | Apache 2.0 | **usado**: instalado desde npm, valida los GLB |
| BlenRig | GPL 3.0, Blender 5 | no usado: rig de control completo con cara; para un personaje de juego con clips horneados agrega complejidad sin resolver la causa encontrada |
| UniRig | MIT | no usado: necesita GPU CUDA con 8 GB o más; esta máquina no tiene GPU |
| SkinTokens / TokenRig | MIT | no usado: necesita GPU NVIDIA con 14 GB o más |
| toyxyz Blender Retargeter | GPL 3.0 o posterior, Blender 5 | no aplica hoy: no hay animación de origen para retargetear; sirve cuando llegue la captura real |
| Motion Matching (orangeduck) | código MIT; datos LaFAN1 CC BY-NC-ND (no comercial) | no usado: dejaste claro que no va mientras el esqueleto y las poses básicas no estén bien; y sus datos no son de uso comercial |
| AI4Animation | solo investigación y educación, sin uso comercial | solo referencia |
| ozz-animation, trimesh, FCL | licencias permisivas según sus repos (no verificado hoy) | no hicieron falta: la intersección de mallas y el muestreo se resolvieron con scripts propios |
| Rigify | incluido en Blender | no usado por la misma razón que BlenRig |
| Documentación de Godot (retargeting 3D) | — | no leída hoy: el sitio de Godot está bloqueado en esta máquina |

## Videos

- `videos/humano01_carrera_antes_despues_8camaras.mp4`: antes y después con las mismas cámaras (frente, lateral, trasera, 3/4, brazos y hombros, manos, piernas, esqueleto superpuesto, cámara lenta x4, caminata y reposo).
- `videos/humano01_recorrido_pasillo.mp4`: el personaje recorre 25 m de un pasillo: reposo, arranque, caminata, frenada, reposo, arranque de carrera, carrera y frenada.

## 7. Qué falta o sigue débil

- **Godot:** hace falta permitir godotengine.org (o las descargas de Godot en GitHub) en la configuración de red para hacer la prueba 4c. Para la prueba 5 hace falta el proyecto del juego.
- **Captura real:** 100STYLE y CMU siguen bloqueados; la carrera está hecha a mano con referencias biomecánicas, no con captura.
- **Axila al caminar:** roce leve del brazo derecho contra el pecho (16 a 52 triángulos).
- **Brazos cerca de la cadera:** con esta cadera tan ancha, el brazo no puede bajar más de 17° sin atravesarla. Si querés los brazos más pegados, hay que afinar la malla del arnés y el cinturón, o aceptar un poco de choque.
- **Resto de los movimientos:** giros, caminar hacia atrás, de costado, agachado, golpes y armas todavía usan el sistema anterior. Siguiendo tu pedido, no los toqué hasta que apruebes la carrera.
