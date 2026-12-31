# UMBRAL — Fase 2: prototipos (humano 01 y robot 03 como jefe)

Fecha: 31/12/2026. Rama: `overhaul-animacion-fase2` (sale de `rig-19-personajes`). Los originales no se tocaron.

## Qué se ejecutó de verdad y qué no

| Ejecutado en esta máquina | No ejecutado |
|---|---|
| Blender 5.3 sin interfaz (paquete bpy), Python 3.13, ffmpeg | Godot: el repo no trae proyecto ni ejecutable, y no instalé uno sin tu permiso |
| Render con Cycles por CPU (no hay GPU) para los videos | Prueba dentro del juego, AnimationTree, transiciones y controlador |
| Métricas cuadro a cuadro sobre huesos y sobre la malla deformada | Captura de movimiento real: zenodo.org (100STYLE) y mocap.cs.cmu.edu (CMU) están bloqueados por el proxy de esta máquina |
| Exportación GLB y verificación del archivo | Entrenamiento de redes o modelos de IA (no hacía falta y no está permitido sin tu ok) |

Todo el movimiento nuevo es procedural y escrito desde cero (código propio en `pipeline/overhaul/`). No hay datos de terceros en los clips. Los videos son renders reales de los GLB/Blend de esta rama, no conceptos.

## Robot 03 como jefe

Confirmaste que el jefe es el robot 03 (el mech pesado del ancla y la ametralladora).

### Qué cambió en el movimiento

- **Motor de movimiento mecánico nuevo:** curvas de servo (arranque seco y llegada con micro-rebote), impulsos amortiguados para impactos, seguimiento de objetivo con sacadas (la cabeza/torso salta de un punto a otro y corrige con un pequeño sobrepaso), filtro de resorte de segundo orden para la inercia del chasis.
- **Planificador de pasos:** los pies se apoyan según la velocidad real del cuerpo, así puede arrancar explosivo y frenar en seco sin patinar.
- **Restricción de piso:** brazos, ancla y cadera nunca atraviesan el piso; la corrección se suaviza en dos pasadas para que no haya saltos.
- **Plano de rodilla estable:** la IK toma la dirección de flexión del cuerpo, no del objetivo, y ya no puede invertir la rodilla 180°.

### Clips (13)

| Clip | Duración | Qué muestra |
|---|---|---|
| Activate | 3,2 s | encendido: sacudidas de servo, calibración de cada miembro, se para |
| Idle_Scan | 4,6 s (bucle) | escaneo con sacadas de torso, micro-ajustes de peso, el arma sigue un objetivo |
| Walk_Patrol | 2,4 s (bucle) | patrulla pesada a 0,87 m/s (antes 0,56), impacto en cada apoyo |
| Charge_Start | 1,0 s | arranque explosivo de 0 a 3,2 m/s |
| Charge_Loop | 0,93 s (bucle) | embestida a 3,2 m/s |
| Brake_Stop | 1,3 s | frenada seca, el chasis sigue por inercia y asienta |
| Limp_Walk | 3,0 s (bucle) | caminata dañada, pata derecha que falla |
| Anchor_Swing | 1,25 s | barrido con el ancla: anticipación lenta, golpe a 127°/cuadro, recuperación pesada |
| Anchor_Slam | 1,5 s | golpe vertical contra el piso con rebote del chasis |
| Gun_Burst | 1,65 s | ráfaga con retroceso por disparo y deriva del cañón |
| Hit_React_Left / Right | 1,1 s c/u | impacto lateral con resorte amortiguado y paso de recuperación |
| Collapse | 3,0 s | se apaga por partes y cae de rodillas sin atravesar el piso |

### Antes y después (medido cuadro a cuadro)

| Métrica | Antes | Después |
|---|---|---|
| Punto más bajo de la malla, peor clip | −326 mm (Ground_Pound), −257 mm (Anchor_Slam) | −0,7 mm (Walk_Patrol); el resto +1,4 mm |
| Deslizamiento de pies, peor clip | 0 a 3 mm | 0 mm en 12 clips, 3,1 mm en Anchor_Slam |
| Velocidad punta del golpe con ancla | 87°/cuadro | 127°/cuadro |
| Velocidad máxima de desplazamiento | 0,56 m/s | 3,2 m/s (embestida) |
| Variación de velocidad al caminar | 0,017 | 0,027 (impacto por paso) |
| Saltos de rotación de un cuadro | 0 | 0 |
| Cierre de bucles | 0° | 0° a 0,9° |
| Clips | 10 | 13 (sin Walk_Back ni giros todavía: ver pendientes) |

Roces de malla que quedan: el cañón de la ametralladora roza el pie derecho y el pie izquierdo roza el torso en algunas poses. Ya estaban en la versión anterior (vienen de la proporción del modelo) y no se agravaron salvo en Collapse, donde el cuerpo se pliega a propósito.

## Humano 01

### Rig

Agregué 6 huesos de apoyo sin tocar los 55 existentes: un hueso de giro por antebrazo y un hueso de volumen en cada codo y rodilla. Los pesos se pasan de los huesos vecinos, así la pose de reposo no cambia. Los ángulos de esos huesos quedan horneados en cada clip.

| Prueba de deformación (radio de la malla vs reposo) | Antes | Después |
|---|---|---|
| Girar la muñeca 90° | 80 % (peor zona 71 %) | 91 % (peor zona 88 %) |
| Doblar el codo 130° | 70 % (peor zona 44 %) | 84 % (peor zona 70 %) |
| Doblar la rodilla 120° | 94 % (peor zona 53 %) | 97 % (peor zona 74 %) |
| Hombro y cadera | sin cambio | sin cambio |

### Marcha nueva

- **Pasos planificados:** el mismo código arma los bucles, los arranques y las frenadas; los pies quedan clavados mientras apoyan.
- **Peso real:** la cadera se desplaza hacia el pie de apoyo antes de levantar el otro (anticipación), la velocidad cambia dentro de cada paso (más rápido al apoyar el talón, más lento a mitad del apoyo).
- **Pelvis:** giro, caída del lado que balancea y basculación hacia adelante, en lugar de solo giro y balanceo.
- **Tronco:** la contrarrotación se reparte en tres vértebras con un retraso creciente, en vez de ser el espejo exacto de la pelvis.
- **Cabeza:** estabilizada en el mundo con un leve cabeceo natural.
- **Brazos:** hombro, codo y muñeca con retraso sucesivo; el brazo dominante (derecho) balancea menos que el izquierdo.
- **Arranque y frenada:** inclinación por aceleración con un resorte poco amortiguado, que asienta al frenar.
- **Idle de 8 s:** cambio de peso de una pierna a la otra, dos respiraciones, una mirada a un costado y otra hacia abajo.

### Clips nuevos o rehechos

Idle, Walk, Run, Walk_Start, Walk_Stop, Turn_Left_90, Turn_Right_90. Los otros 21 clips de la fase anterior siguen, ahora con los huesos de apoyo funcionando. Total: 28.

Empalmes medidos: el final de Walk_Start coincide con el primer cuadro de Walk (1,2° y 14 mm de diferencia máxima), y el final de Walk coincide con el inicio de Walk_Stop (1,1° y 10 mm). Se pueden encadenar sin mezcla.

### Antes y después (Walk)

| Métrica | Antes | Después | Referencia humana aproximada |
|---|---|---|---|
| Variación de velocidad de la cadera dentro del paso | 0,001 (constante) | 0,07 | 0,05 a 0,10 |
| Basculación de la pelvis (pico a pico) | 0° | 2,4° | 2° a 4° |
| Caída lateral de la pelvis (pico a pico) | 6° | 9,4° | 7° a 10° |
| Contrarrotación del tórax (pico a pico) | 2° | 4° | 4° a 8° |
| Correlación pelvis-tórax | −1,00 (espejo exacto) | −0,98 | entre −0,7 y −0,95 |
| Cabeceo de la cabeza en el mundo | 0,13° | 1,5° | 1° a 3° |
| Deslizamiento de pies, peor cuadro | 0,7 mm | 1,1 mm | menos de 5 mm |
| Dedos que se atraviesan (vértices nuevos, total de 28 clips) | 10 | 9 | — |

Lo que sigue débil: el retraso del codo respecto del hombro es de 1 cuadro (debería ser 2 o 3) y la simetría izquierda-derecha sigue muy alta (0,99) porque la asimetría solo cambia amplitudes. Los brazos al correr rozan el pecho cerca de la axila (ya pasaba antes, bajó de 716 a 592 triángulos en el peor cuadro).

## Archivos

| Archivo | Qué es |
|---|---|
| `videos/robot03_jefe_antes_despues.mp4` | mismo ángulo, antes a la izquierda y después a la derecha |
| `videos/robot03_jefe_clips_nuevos.mp4` | los clips que no existían antes |
| `videos/humano01_antes_despues.mp4` | Idle, Walk y Run antes y después |
| `videos/humano01_clips_nuevos.mp4` | arranque, caminata, frenada y giros |
| `glb/robot_03_jefe_prototipo.glb` | 15 huesos, 13 animaciones |
| `glb/humano_01_prototipo.glb` | 61 huesos (55 + 6 de apoyo), 28 animaciones |
| `perfiles/` | perfil de movimiento del humano 01 y del robot 03 |
| `metricas/` | todas las mediciones en JSON |

## Pendientes antes de escalar a los 19

1. Tu ok sobre el estilo de movimiento de estos dos prototipos.
2. Captura de movimiento real para los humanos: hace falta que habilites zenodo.org y mocap.cs.cmu.edu en esta máquina, o que subas los archivos BVH/AMC al repo.
3. Robot 03: rehacer Walk_Back y los giros con el motor nuevo.
4. Probar los GLB en el proyecto de Godot (no está en el repo): mezclas, AnimationTree y que los huesos de apoyo se importen bien.
