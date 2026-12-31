# UMBRAL · Fase 1: auditoría de movimiento de los 19 personajes

Se midió cada acción de cada personaje cuadro por cuadro sobre la rama `rig-19-personajes` (`pipeline/audit_motion.py`, `pipeline/audit_deform.py`). Los números completos están en `auditoria/`.

## Por qué se ven trabados (humanos)

Las animaciones actuales son procedurales: cada articulación sigue una curva seno con los mismos parámetros, ajustada por IK. Eso explica los síntomas que describís, y se ve en los números.

| Síntoma | Medición en caminar, correr y agachado (mín / mediana / máx de los 14) | Valor natural de referencia |
|---|---|---|
| Velocidad constante dentro del paso | variación de la velocidad de la cadera 0,000 / 0,002 / 0,011 | 0,05 a 0,15: el cuerpo acelera y frena en cada apoyo |
| Brazos y piernas en espejo perfecto | simetría izquierda-derecha 0,97 / 0,995 / 0,999 | 0,80 a 0,93: siempre hay un lado dominante |
| Curvas de una sola frecuencia | pureza del balanceo de brazos 0,59 / 0,77 / 0,79 | 0,35 a 0,55: el movimiento real tiene armónicos |
| Hombro y codo se mueven a la vez | retraso del antebrazo respecto del brazo 0 / 0 / 2 cuadros | 2 a 4 cuadros a 30 fps (rotura sucesiva de articulaciones) |
| Pelvis sin báscula adelante-atrás | 0° en los 14 | 3° a 6° por ciclo |
| Torso que contragira como espejo exacto | correlación −1,00 en los 14 | −0,6 a −0,9, con desfase |
| Cabeza congelada al caminar | 0,13° de cabeceo en el mundo | 2° a 5° |
| Mismo giro de pelvis y torso para todos y a toda velocidad | giro de pelvis 10°, inclinación 6°, torso 2° en todos | cambia con la velocidad y la contextura |
| Los 14 hacen el mismo movimiento | correlación entre personajes: caminar 0,98, correr 0,99, agachado 0,99, apuntar escopeta 0,998 | por debajo de 0,85 entre personas distintas |

Lo que sí está bien: los pies no patinan (1 a 4 mm), no hay saltos de rotación ni cuaterniones invertidos, los ciclos cierran sin salto y los dedos no se atraviesan.

**Lo que falta en la biblioteca:** arranques, frenadas, giros de 45° a 180°, pivotes, cambios de ritmo, caminar en diagonal, trotar y esprintar, caídas, recuperación, muerte, interacciones (puertas, palancas, terminales, recoger objetos) y variantes de idle (nervioso, alerta, cansado). Sin esas piezas, cualquier sistema de transiciones en Godot va a cortar de golpe entre clips.

## Deformación del rig humano

Pruebas de estrés sobre los humanos 01 y 06 (radio medio de la malla alrededor de la articulación, comparado con la pose de reposo):

| Prueba | Resultado | Lectura |
|---|---|---|
| Girar la muñeca 90° | la muñeca se achica al 80 %, algunas zonas al 71 %; el medio del antebrazo no gira nada | efecto caramelo: falta un hueso de giro en el antebrazo |
| Doblar el codo 130° | pierde 30 % de volumen, algunas zonas al 44 % | colapso del codo |
| Doblar la rodilla 120° | 94 %, algunas zonas al 52 % | aceptable con correcciones locales |
| Levantar el hombro 70° | 99 % | bien |
| Flexionar la cadera 100° | 97 % | bien |

Godot no tiene skinning de cuaternión dual, así que la solución es estructural: huesos de giro en antebrazo y brazo, y pesos corregidos en codo y rodilla.

## Robots

| Robot | Problema principal medido |
|---|---|
| 01 trípode | el segmento superior de una pata gira 179° en un solo cuadro durante la caminata y el pisotón: la IK invierte el plano de la rodilla cuando la pata se estira |
| 02 cangrejo | el mismo giro de 174° a 180° por cuadro en las patas traseras al caminar, de costado y al lanzarse |
| 03 mech | velocidad constante (variación 0,02) y vaivén de una sola frecuencia: se lee como una persona pesada, no como una máquina |
| 04 bípedo | caminata con curvas seno puras (pureza 0,56) y ataques con anticipación y recuperación simétricas |
| 05 tanque | las ruedas giran 119° por cuadro en la embestida: a 30 fps parecen girar para atrás |

En los cinco, el movimiento arranca y frena con curvas suaves y simétricas. No hay quietud seguida de arranque explosivo, ni frenado seco con rebote y asentamiento, ni pequeñas recalibraciones. Por eso ningún robot se siente rápido ni peligroso aunque la velocidad sea alta.

## Contacto con el piso (malla deformada, punto más bajo por clip)

Medido sobre la malla completa animada, no sobre los huesos. Valores negativos = la malla atraviesa el piso.

| Personaje | Clip | Punto más bajo |
|---|---|---|
| Robot 03 | Ground_Pound | −326 mm |
| Robot 03 | Anchor_Slam | −257 mm |
| Robot 03 | Walk | −28 mm |
| Robot 05 tanque | Ram | −79 mm |
| Robot 05 tanque | Drive | −28 mm |
| Robot 05 tanque | Reverse | −16 mm |
| Robot 01, 02 y 04 | todos | 0 a +7,5 mm (bien) |
| Humanos 01 y 06 | todos | 0 a +2 mm (bien) |

En el robot 03 los brazos y el ancla se meten en el piso durante los golpes; en el tanque, el chasis cabecea por debajo de la línea de las orugas al embestir.

## Qué causa cada problema

| Origen | ¿Aplica? |
|---|---|
| Animaciones individuales pobres (curvas seno, sin peso) | sí, es la causa principal |
| Malla que atraviesa el piso en golpes y embestidas | sí, en los robots 03 y 05 |
| Biblioteca incompleta (sin arranques, frenadas, giros, caídas) | sí |
| Pesos y deformación (muñeca, codo) | sí |
| IK de robots que invierte la rodilla | sí, en 01 y 02 |
| Desfase entre velocidad visual y desplazamiento | no: el root motion coincide con el paso |
| Transiciones, AnimationTree, controlador, doble desplazamiento | no se puede evaluar: el repo no tiene el proyecto de Godot |
