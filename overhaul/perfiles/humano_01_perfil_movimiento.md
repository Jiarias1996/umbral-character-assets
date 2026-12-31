# Perfil de movimiento — Humano 01

Descripción del modelo (estilos del repo): arnés de altura, guantes; ágil y cautelosa.

| Rasgo | Valor en el prototipo | De dónde sale |
|---|---|---|
| Altura de pierna | 0,74 m | medida del rig |
| Caminata | 1,32 m/s, ciclo de 30 cuadros (1,0 s), zancada 1,30 m | estilo `speed 1.05`, `stride 1.0` |
| Carrera | 3,18 m/s, ciclo de 19 cuadros, 34 % de apoyo, vuelo visible | mismo estilo |
| Lado dominante | derecho: su brazo balancea 12 % menos | supuesto del prototipo, se puede cambiar por personaje |
| Inclinación base | 3° hacia adelante | estilo `lean 3` |
| Pelvis | giro ±4,5°, caída lateral ±4,7°, basculación ±1,2° | variación propia de este personaje (semilla 01) |
| Brazos | retraso de 0,04 ciclo respecto de las piernas; codo 0,07 y muñeca 0,13 más tarde | |
| Idle | 8 s: carga de peso alternada, 15 respiraciones por minuto, mira a la izquierda y después abajo | |
| Arranque | 0,27 s de quietud, carga el peso sobre el pie derecho, primer paso corto con el izquierdo, velocidad plena en 1,3 s | |
| Frenada | de 1,32 m/s a 0 en 1,2 s, se inclina hacia atrás al frenar y asienta con un pequeño rebote | |
| Giro de 90° | 1,5 s, tres pasos; la cabeza anticipa 4 cuadros, el pecho 2 | |
| Armas | pistola y escopeta con los mismos agarres de la fase 3; la escopeta en reposo va 4 cm más afuera para que el antebrazo no toque el pecho | |

Cómo se ajusta por personaje: `estilos_humanos.json` (velocidad, zancada, inclinación, balanceo, rebote, ancho de pies) más una semilla por personaje que varía amplitudes y retrasos dentro de rangos humanos, para que los 14 no se muevan igual.
