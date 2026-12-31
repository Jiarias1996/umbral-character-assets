# Perfil de movimiento — Robot 03 (jefe)

Máquina industrial pesada, bípeda, con ancla en el brazo izquierdo y ametralladora rotativa en el derecho.

| Rasgo | Valor en el prototipo |
|---|---|
| Altura de pierna | 0,79 m |
| Patrulla | 0,87 m/s, ciclo de 2,4 s, impacto y asentamiento en cada apoyo |
| Embestida | 3,2 m/s, 0 a velocidad plena en 1,0 s, frenada en 0,4 s con deriva del chasis |
| Comportamiento en reposo | quietud total cortada por sacadas: el torso salta a un punto nuevo en 2 a 3 cuadros y corrige con un sobrepaso de 2° a 4° |
| Servos | arranque seco (curva 1−(1−u)^k), llegada con micro-rebote, nada de curvas seno simétricas |
| Golpes | anticipación lenta y visible, golpe de 2 a 4 cuadros (pico de 127°/cuadro en el barrido), recuperación pesada |
| Impactos recibidos | impulso amortiguado con rebote, más un paso de recuperación |
| Daño | caminata con la pata derecha que falla cada ciclo (Limp_Walk) |
| Muerte | se apaga por partes: brazos, después piernas, cae de rodillas |
| Piso | ninguna parte de la malla baja de −1 mm en ningún clip |

Para otros robots se reutiliza el mismo motor cambiando masa (rigidez y amortiguación de los resortes), velocidad de servo y ritmo de las sacadas.
