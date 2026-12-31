# Matriz de animaciones (estado al cierre de la fase 2)

✓ = existe y pasó las pruebas de piso, pies y dedos · ◐ = existe con el sistema viejo · ○ = falta

## Humanos

| Clip | Humano 01 | Humanos 02 a 14 |
|---|---|---|
| Idle (8 s, cambio de peso, mirada) | ✓ nuevo | ◐ |
| Walk, Run | ✓ nuevo | ◐ |
| Walk_Start, Walk_Stop | ✓ nuevo | ○ |
| Turn_Left_90, Turn_Right_90 | ✓ nuevo | ○ |
| Walk_Back, Strafe_Left, Strafe_Right | ◐ con huesos de apoyo | ◐ |
| Crouch_Idle, Crouch_Walk | ◐ con huesos de apoyo | ◐ |
| Guard, Punch_Jab, Punch_Cross, Kick_Front, Shove, Hit_React | ◐ con huesos de apoyo | ◐ |
| Pistol_Idle, Pistol_Aim, Pistol_Fire | ◐ con huesos de apoyo | ◐ |
| Shotgun_Idle, Shotgun_Aim, Shotgun_Fire, Shotgun_Pump | ◐ con huesos de apoyo (Idle corregido) | ◐ |
| Hands_Relaxed, Hands_Grip, Hands_Fist | ✓ | ✓ |
| Giros de 180°, pivotes, trote, sprint, diagonales | ○ | ○ |
| Caídas, recuperación, muerte | ○ | ○ |
| Interacciones (puerta, palanca, terminal, recoger) | ○ | ○ |
| Idle nervioso, alerta, cansado | ○ | ○ |

## Robots

| Robot | Estado |
|---|---|
| 03 (jefe) | ✓ 13 clips nuevos; faltan Walk_Back y giros con el motor nuevo |
| 01 trípode, 02 cangrejo | ◐ falta corregir la rodilla que gira 180° y pasar al motor nuevo |
| 04 bípedo | ◐ curvas seno; pasar al motor nuevo |
| 05 tanque | ◐ falta corregir el chasis bajo el piso y las ruedas a 119°/cuadro |
