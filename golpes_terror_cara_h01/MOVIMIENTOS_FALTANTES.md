# Movimientos que le faltan al humano 01

Pensado para un survival horror, con ella como NPC y también lista para ser protagonista.

- **Ya tiene:** 84 movimientos sin arma y 193 con pistola y escopeta, más 15 capas y 26 animaciones de la cara. Lo último que se sumó: golpes, caídas, muertes, estados de terror y expresión.
- **Faltan:** 134. De esos, 30 son imprescindibles, 75 importantes y 29 pueden esperar. Algunas filas son un par, como izquierda y derecha, así que los clips van a ser más.
- **Sin captura gratuita:** 48, 12 de ellos imprescindibles. Son sobre todo el resto de la cara, las puertas, curarse y sacar las armas. Esos van animados a mano.

Las 28 acciones viejas del repo (guardia, golpes, empujón) no cuentan: están hechas con fórmulas, que es lo que rechazaste.

## Por dónde empezar

**Tanda 1. Jugable como protagonista** (13). Completa lo que se usa todo el tiempo con el control en la mano.
`Crouch_Idle`, `Crouch_Enter`, `Stealth_Start`, `Crouch_Aim_Idle`, `Dodge_Back`, `Dodge_Left`, `Pistol_Draw`, `Shotgun_Draw`, `Pistol_Aim_Offset`, `Shotgun_Aim_Offset`, `Heal`, `Flashlight_Idle`, `Flashlight_Walk`

**Tanda 2. Usar el escenario** (9). Conviene cuando estén las medidas de tus puertas y escalones: si cambian, hay que rehacerlos.
`Door_Open_Push`, `Door_Open_Pull`, `Door_Locked`, `PickUp_Low`, `PickUp_Table`, `Button_Press`, `Lever_Pull`, `Stairs_Up`, `Stairs_Down`

**Tanda 3. NPC con vida y agarres** (8). Los agarres van después de tener al robot 02 con su movimiento corregido, porque se animan de a dos.
`Talk_A`, `Listen`, `Point`, `Head_Yes_No`, `Grab_Arm_Start`, `Grab_Arm_Struggle`, `Grab_Arm_Escape`, `Push_Off`

Los importantes van después, en el mismo orden de grupos.

## Lo que tenés que decidir

1. ¿Habla con voz, o solo con texto? De eso depende hacer las formas de la boca.
2. ¿Los enemigos son solo los robots, o también hay personas o criaturas? Cambia los agarres, las muertes y a quién se le anima la otra mitad.
3. ¿Va a pelear cuerpo a cuerpo? Si no, se sacan ocho movimientos de la lista.
4. ¿Puede saltar y trepar libremente, o solo en lugares marcados? Con lugares marcados hace falta bastante menos.

## La lista completa

**P** es la prioridad: 1 imprescindible, 2 importante, 3 más adelante. **↻** es un bucle y **→** tiene recorrido propio. El asterisco marca una toma que existe en la biblioteca y que todavía no miré. Las demás las vi dibujadas en su esqueleto; ninguna está probada en ella. UAL es una biblioteca animada a mano, no es captura.

### Base: quieto, arranques y desplazamiento

Ya tiene caminar, correr, retroceder, laterales, sigilo, arranques, giros y medias vueltas. Falta esto:

| Movimiento | Para | P | De dónde sale |
|---|---|---|---|
| `Crouch_Idle` ↻<br>agachada y quieta | ambos | 1 | 100STYLE Crouched_ID*, UAL Crouch_Idle_Loop* |
| `Crouch_Enter`<br>se agacha y se para (y Crouch_Exit) | ambos | 1 | CMU 77_09. Una misma toma baja y sube dos veces |
| `Stealth_Start` →<br>arranca y frena agachada (y Stealth_Stop) | ambos | 1 | CMU 77_34. Avanza sigilosa, para y vuelve a arrancar |
| `Idle_Shift`<br>cambio de peso, para romper la quietud | ambos | 2 | CMU 139_02 |
| `Run_Turn_180` →<br>media vuelta corriendo | ambos | 2 | CMU 38_03. Cuadros 147 a 435: gira 185° en 2,4 s y sigue corriendo |
| `Run_Turn_Left_90` →<br>dobla corriendo, a los dos lados | ambos | 2 | CMU 16_51, CMU 16_53*, CMU 127_15*, CMU 127_16*. Más su par Run_Turn_Right_90 |
| `Sprint` ↻ →<br>corrida a fondo, más rápida que Run | ambos | 2 | CMU 127_07*, CMU 127_06, UAL Sprint_Loop*. Hoy corre a 2,9 m/s |
| `Stealth_Back` ↻ →<br>retrocede agachada | protagonista | 2 | CMU 136_11, 100STYLE Crouched_BW* |
| `Stealth_Strafe_Left` ↻ →<br>de costado agachada, a los dos lados | protagonista | 2 | CMU 139_14, 100STYLE Crouched_SW*. Más su par Stealth_Strafe_Right |
| `Stealth_Turn_90`<br>gira agachada, a los dos lados | protagonista | 2 | 100STYLE Crouched_TR1* |

### Esquivar y recibir daño

Ya recibe golpes, trastabilla, cae y se levanta. Falta esto:

| Movimiento | Para | P | De dónde sale |
|---|---|---|---|
| `Dodge_Back` →<br>salta o da un paso rápido atrás | protagonista | 1 | CMU 76_03, CMU 76_11. 76_03 es una persona evitando a un atacante durante 9 s |
| `Dodge_Left` →<br>esquive corto, a los dos lados | protagonista | 1 | CMU 76_03. Más su par Dodge_Right |
| `Knockdown_Front` →<br>la tiran de boca | ambos | 2 | **Sin captura:** a mano o conseguir otra. 90_16 figura como caída de cara, pero es un salto con voltereta: descartada |
| `Dodge_Roll` →<br>se tira y rueda | protagonista | 2 | CMU 128_10, CMU 127_23*, UAL Roll* |
| `Duck`<br>se agacha de golpe para evitar algo | ambos | 2 | CMU 77_09 |
| `Startle`<br>sobresalto | ambos | 2 | **Sin captura:** a mano o conseguir otra |
| `GetUp_Side` →<br>se levanta de costado | ambos | 3 | CMU 140_03* |
| `Run_Duck` →<br>pasa corriendo por debajo de algo | protagonista | 3 | CMU 127_29, CMU 127_31*. Necesita el escenario |

### Agarres y forcejeo

Los enemigos del repo son los cinco robots. Cada agarre se arma de a dos, con el robot que lo hace.

| Movimiento | Para | P | De dónde sale |
|---|---|---|---|
| `Grab_Arm_Start` →<br>le agarran el brazo | ambos | 1 | CMU 19_03, CMU 18_03. Dos personas grabadas a la vez: una tira y la otra se resiste. Necesita el robot |
| `Grab_Arm_Struggle` ↻<br>tironea para soltarse | ambos | 1 | CMU 19_03, CMU 19_06*. Necesita el robot |
| `Grab_Arm_Escape` →<br>se suelta | ambos | 1 | CMU 19_03, CMU 19_05. Necesita el robot |
| `Push_Off` →<br>empuja con las dos manos para sacárselo de encima | ambos | 1 | **Sin captura:** a mano o conseguir otra. Hay un Shove viejo hecho por fórmulas, del tipo que rechazaste. Necesita el robot |
| `Grab_Arm_Fail` →<br>la arrastran | ambos | 2 | CMU 19_05, CMU 19_06*. Necesita el robot |
| `Grab_Leg` →<br>le agarran una pierna y cae | ambos | 2 | **Sin captura:** a mano o conseguir otra. El robot 02 es bajo y con pinzas: es el agarre que mejor le va. Necesita el robot |
| `Grab_Front`<br>la levantan o la aprietan de frente | ambos | 3 | **Sin captura:** a mano o conseguir otra. Necesita el robot |
| `Impaled`<br>la alcanza el arpón del robot 01 | ambos | 3 | **Sin captura:** a mano o conseguir otra. Necesita el robot |

### Muertes

| Movimiento | Para | P | De dónde sale |
|---|---|---|---|
| `Death_Knees`<br>cae de rodillas y después al piso | ambos | 2 | **Sin captura:** a mano o conseguir otra |
| `Dead_Idle` ↻<br>cuerpo quieto en el piso (dos poses) | ambos | 2 | CMU 90_18, CMU 140_01 |
| `Death_Run` →<br>muere corriendo | ambos | 3 | **Sin captura:** a mano o conseguir otra |
| `Death_Wall`<br>se desliza contra una pared | ambos | 3 | **Sin captura:** a mano o conseguir otra. Necesita el escenario |

### Puertas, objetos y cosas para usar

De puertas, palancas y botones no hay captura. Levantar cosas y empujar sí está bien cubierto.

| Movimiento | Para | P | De dónde sale |
|---|---|---|---|
| `Door_Open_Push` →<br>abre una puerta empujando y pasa | ambos | 1 | **Sin captura:** a mano o conseguir otra. De guía, UAL Interact*. No hay captura de puertas: el gesto va a mano. Necesita el objeto |
| `Door_Open_Pull` →<br>abre tirando y pasa | ambos | 1 | **Sin captura:** a mano o conseguir otra. Necesita el objeto |
| `Door_Locked`<br>prueba el picaporte y no abre | ambos | 1 | **Sin captura:** a mano o conseguir otra. Necesita el objeto |
| `PickUp_Low`<br>levanta algo del piso | ambos | 1 | CMU 26_09, CMU 69_68, CMU 69_73. 26_09 es la más limpia: se agacha bien y sube. Necesita el objeto |
| `PickUp_Table`<br>agarra algo de una mesa | ambos | 1 | CMU 80_08, UAL PickUp_Table*. Se inclina y agarra algo a media altura, sin mover los pies. Necesita el objeto |
| `Button_Press`<br>aprieta un botón o una tecla de luz | ambos | 1 | **Sin captura:** a mano o conseguir otra. De guía, UAL Interact*. Necesita el objeto |
| `Lever_Pull`<br>baja una palanca | ambos | 1 | **Sin captura:** a mano o conseguir otra. Necesita el objeto |
| `Door_Close`<br>cierra detrás de ella | ambos | 2 | **Sin captura:** a mano o conseguir otra. Necesita el objeto |
| `Door_Peek`<br>entreabre y espía | protagonista | 2 | **Sin captura:** a mano o conseguir otra. Necesita el objeto |
| `Door_Heavy` →<br>fuerza una puerta o una compuerta | protagonista | 2 | CMU 81_05, CMU 82_06*. Empujar algo pesado, con todo el cuerpo. Necesita el objeto |
| `Door_Hold` ↻<br>traba la puerta con el cuerpo | ambos | 2 | CMU 82_06*. Necesita el objeto |
| `Valve_Turn` ↻<br>gira una válvula | ambos | 2 | CMU 62_01. Es aflojar un bulón con llave: parecido, no igual. Necesita el objeto |
| `Terminal_Use` ↻<br>escribe en una terminal | ambos | 2 | CMU 79_85*. Necesita el objeto |
| `Key_Use`<br>pone una llave o una tarjeta | ambos | 2 | **Sin captura:** a mano o conseguir otra. Necesita el objeto |
| `Box_Open`<br>abre una caja o un cajón | ambos | 2 | CMU 62_19. Necesita el objeto |
| `Search_Ground` ↻<br>revisa el piso en cuclillas | ambos | 2 | CMU 77_08, CMU 77_06 |
| `Push_Object` ↻ →<br>empuja un mueble, con arranque y final | protagonista | 2 | CMU 81_05, CMU 81_06*. Necesita el objeto |
| `Throw`<br>tira un objeto para distraer | ambos | 2 | CMU 111_33, CMU 113_24*. Necesita el objeto |
| `Pull_Object` ↻ →<br>arrastra un mueble | protagonista | 3 | CMU 81_07, CMU 81_08*. Necesita el objeto |
| `Carry_Walk` ↻ →<br>camina cargando una caja | ambos | 3 | CMU 111_36*, CMU 113_26*. Necesita el objeto |

### Curarse, inventario y linterna

| Movimiento | Para | P | De dónde sale |
|---|---|---|---|
| `Heal`<br>se aplica un curativo, parada y caminando | ambos | 1 | **Sin captura:** a mano o conseguir otra. Va en capa de brazos, así se puede caminar mientras. Necesita el objeto |
| `Flashlight_Idle` ↻<br>sostiene la linterna | ambos | 1 | **Sin captura:** a mano o conseguir otra. De guía, UAL Idle_Torch_Loop*. Capa de un brazo, sirve sobre todo lo demás. Necesita el objeto |
| `Flashlight_Walk` ↻ →<br>camina en lo oscuro con la linterna | ambos | 1 | 100STYLE InTheDark_FW*, 100STYLE InTheDark_ID*. Tanteando con el cuerpo; el brazo se apunta aparte. Necesita el objeto |
| `Flashlight_Pistol` ↻<br>linterna y pistola a la vez | protagonista | 2 | **Sin captura:** a mano o conseguir otra. Necesita el objeto |
| `Flashlight_Toggle`<br>la prende, la apaga o la sacude | ambos | 2 | **Sin captura:** a mano o conseguir otra. Necesita el objeto |
| `Inventory_Open` ↻<br>abre la mochila o el cinturón | protagonista | 2 | **Sin captura:** a mano o conseguir otra. Necesita el objeto |
| `Read_Note` ↻<br>lee un papel o una pantalla chica | ambos | 2 | CMU 79_80*. Necesita el objeto |
| `Radio_Talk` ↻<br>habla por radio | ambos | 2 | CMU 79_36, CMU 80_25*, 100STYLE OnPhoneLeft_FW*. Contestando un teléfono; se cambia el agarre. Necesita el objeto |
| `Drink`<br>toma agua | NPC | 3 | CMU 79_38*, CMU 13_07*. Necesita el objeto |

### Escaleras, trepar, saltar y arrastrarse

| Movimiento | Para | P | De dónde sale |
|---|---|---|---|
| `Stairs_Up` ↻ →<br>sube una escalera, con entrada y salida | ambos | 1 | CMU 13_35, CMU 14_21, CMU 113_20. Solo hay tramos de tres escalones: el ciclo sale de un paso. Necesita el escenario |
| `Stairs_Down` ↻ →<br>baja una escalera, con entrada y salida | ambos | 1 | CMU 13_35, CMU 14_21, CMU 113_20. Necesita el escenario |
| `Stairs_Run` ↻ →<br>sube y baja corriendo | protagonista | 2 | **Sin captura:** a mano o conseguir otra. Necesita el escenario |
| `Ladder_Up` ↻ →<br>sube por una escalera de mano (y Ladder_Down) | ambos | 2 | CMU 13_33, CMU 14_33*, CMU 86_13. Sube unos 90 cm: alcanza para armar el ciclo. Necesita el escenario |
| `Climb_Up` →<br>se sube a algo de un metro | protagonista | 2 | CMU 01_02. Juegos de plaza; hay que revisar qué tramo sirve. Necesita el escenario |
| `Climb_Down` →<br>se descuelga de un borde | protagonista | 2 | CMU 81_14, CMU 81_15*. Necesita el escenario |
| `Drop_Down` →<br>salta desde un borde y cae | protagonista | 2 | CMU 82_02, CMU 82_03*. Necesita el escenario |
| `Vault` →<br>pasa por encima de un obstáculo bajo | protagonista | 2 | CMU 40_06, CMU 143_16. Es pasar por encima caminando, no apoyando las manos. Necesita el escenario |
| `Jump_Over` →<br>salta un obstáculo corriendo | protagonista | 2 | CMU 127_25, CMU 127_27*. Necesita el escenario |
| `Crawl` ↻ →<br>gatea | ambos | 2 | CMU 111_03. Es una embarazada gateando despacio, con cuidado; hay que ver si va |
| `Squeeze` ↻ →<br>pasa de costado por un hueco | protagonista | 2 | CMU 139_14. Laterales con sigilo; los brazos van a mano. Necesita el escenario |
| `Jump` →<br>salto hacia adelante, parada | protagonista | 3 | CMU 13_11, CMU 91_39* |
| `Fall_Loop` ↻<br>cayendo (y Land) | protagonista | 3 | **Sin captura:** a mano o conseguir otra. De guía, UAL Jump_Loop*, UAL Jump_Land* |
| `Crawl_Prone` ↻ →<br>se arrastra cuerpo a tierra | protagonista | 3 | **Sin captura:** a mano o conseguir otra |
| `Balance_Walk` ↻ →<br>camina por una viga | protagonista | 3 | 100STYLE Balance_FW*. Necesita el escenario |

### Esconderse y cubrirse

| Movimiento | Para | P | De dónde sale |
|---|---|---|---|
| `Hide_Enter` →<br>se mete en un casillero (y Hide_Exit) | ambos | 2 | **Sin captura:** a mano o conseguir otra. Necesita el escenario |
| `Hide_Idle` ↻<br>escondida, respira apenas | ambos | 2 | **Sin captura:** a mano o conseguir otra. Necesita el escenario |
| `Cover_Idle` ↻<br>espalda contra la pared | ambos | 2 | **Sin captura:** a mano o conseguir otra. Necesita el escenario |
| `Cover_Peek`<br>se asoma por la esquina, con y sin arma | protagonista | 2 | **Sin captura:** a mano o conseguir otra. Necesita el escenario |
| `Hide_Under` →<br>se mete abajo de una mesa | ambos | 3 | CMU 77_09, CMU 111_03. Necesita el escenario |
| `Cover_Move` ↻ →<br>avanza pegada a la pared | protagonista | 3 | CMU 139_15*. Necesita el escenario |

### Cuerpo a cuerpo

| Movimiento | Para | P | De dónde sale |
|---|---|---|---|
| `Melee_Swing`<br>golpe con caño o llave, a dos manos | protagonista | 2 | CMU 124_07. Es un bateo de béisbol: buen giro de cadera. Necesita el objeto |
| `Melee_Overhead`<br>golpe de arriba hacia abajo | protagonista | 2 | CMU 79_01, CMU 80_71*. Hachando madera; algo de ruido en las manos. Necesita el objeto |
| `Knife_Attack`<br>cuchillada | protagonista | 2 | CMU 02_07, UAL Sword_Attack*. Es esgrima: hay que acortarla. Necesita el objeto |
| `Melee_Idle` ↻<br>guardia con arma de mano | protagonista | 2 | CMU 76_02. Necesita el objeto |
| `Gun_Butt`<br>culatazo con la escopeta | protagonista | 2 | **Sin captura:** a mano o conseguir otra |
| `Melee_Combo`<br>segundo golpe encadenado | protagonista | 3 | CMU 124_07, CMU 02_07. Necesita el objeto |
| `Punch`<br>trompada desesperada | ambos | 3 | CMU 76_01, CMU 143_23* |
| `Kick`<br>patada | ambos | 3 | CMU 143_24*, CMU 135_04* |

### Armas: lo que falta

Pistola y escopeta ya tienen arma baja, apuntar, disparar y recargar.

| Movimiento | Para | P | De dónde sale |
|---|---|---|---|
| `Pistol_Draw`<br>saca la pistola (y Pistol_Holster) | ambos | 1 | CMU 139_05. 4 s, parada. Necesita el objeto |
| `Shotgun_Draw`<br>saca la escopeta de la espalda (y la guarda) | ambos | 1 | **Sin captura:** a mano o conseguir otra. Necesita el objeto |
| `Crouch_Aim_Idle` ↻<br>apunta agachada y quieta, con cada arma | protagonista | 1 | 100STYLE Crouched_ID*. Ya puede avanzar agachada apuntando |
| `Weapon_Switch`<br>cambia de un arma a la otra | protagonista | 2 | **Sin captura:** a mano o conseguir otra. Sale de los dos de arriba. Necesita el objeto |
| `Crouch_Fire`<br>dispara y recarga agachada | protagonista | 2 | **Sin captura:** a mano o conseguir otra. Mismas capas de disparo y recarga, sobre otras piernas |
| `Pistol_Jam`<br>arma trabada o sin balas | protagonista | 2 | **Sin captura:** a mano o conseguir otra |
| `Bow_Aim` ↻<br>arco o arma nueva | protagonista | 3 | CMU 79_86*. Necesita el objeto |

### Herida, cansada y asustada

Un cambio de estado completo lleva quieta, caminar, correr, arrancar y frenar.

| Movimiento | Para | P | De dónde sale |
|---|---|---|---|
| `Limp_Walk` ↻ →<br>camina rengueando | ambos | 2 | 100STYLE LimpRight_FW*, CMU 77_19, CMU 91_25 |
| `Exhausted_Idle` ↻<br>sin aire, manos en las rodillas | ambos | 2 | **Sin captura:** a mano o conseguir otra |
| `Injured_Back` ↻ →<br>retrocede herida | protagonista | 3 | 100STYLE LimpRight_BW* |
| `Cold_Idle` ↻<br>tiene frío | ambos | 3 | CMU 79_68*, CMU 80_41* |

### NPC: convivir, hablar y trabajar

| Movimiento | Para | P | De dónde sale |
|---|---|---|---|
| `Talk_A` ↻<br>habla con gestos (tres variantes) | NPC | 1 | CMU 19_08, CMU 18_08. Charla real entre dos personas, 17 s |
| `Listen` ↻<br>escucha y asiente | NPC | 1 | CMU 18_08 |
| `Point`<br>señala un lugar | NPC | 1 | CMU 13_26, CMU 139_25 |
| `Call_Over`<br>hace señas para que la sigan o paren | NPC | 2 | CMU 13_26, CMU 141_16* |
| `Argue` ↻<br>discute, enojada | NPC | 2 | CMU 18_10*, CMU 19_10* |
| `Talk_Scared` ↻<br>cuenta algo alterada | NPC | 2 | CMU 79_74*, CMU 80_48*. Las dos con ruido en las manos |
| `Wait_Idle` ↻<br>espera, impaciente | NPC | 2 | CMU 40_10, CMU 40_11*. Casi un minuto cada una: salen varias variantes |
| `Sit_Down`<br>se sienta y se levanta (y Stand_Up) | NPC | 2 | CMU 143_18, CMU 13_04*. Necesita el objeto |
| `Sit_Idle` ↻<br>sentada en una silla | NPC | 2 | CMU 13_04*, CMU 13_05*. Necesita el objeto |
| `Sit_Despair` ↻<br>sentada, cara entre las manos | NPC | 2 | CMU 22_03. Necesita el objeto |
| `Sit_Ground` ↻<br>sentada en el piso | NPC | 2 | CMU 82_05 |
| `Work_Wrench` ↻<br>ajusta algo con una llave | NPC | 2 | CMU 62_01, CMU 62_02*. Necesita el objeto |
| `Cry` ↻<br>llora | NPC | 2 | CMU 79_72*, CMU 80_45* |
| `Shrug`<br>se encoge de hombros | NPC | 3 | CMU 141_21*, CMU 111_25* |
| `Sleep` ↻<br>acostada, duerme | NPC | 3 | CMU 113_08* |
| `Work_Hammer` ↻<br>martilla | NPC | 3 | CMU 62_07*, CMU 62_10*. Necesita el objeto |
| `Work_Rope` ↻<br>enrolla una soga | NPC | 3 | CMU 62_21*. Pega con su arnés de altura. Necesita el objeto |
| `Work_Kneeling` ↻<br>repara algo de rodillas | NPC | 3 | **Sin captura:** a mano o conseguir otra. De guía, UAL Fixing_Kneeling*. Necesita el objeto |

### NPC: peligro y escolta

| Movimiento | Para | P | De dónde sale |
|---|---|---|---|
| `Follow_Led` ↻ →<br>camina llevada del brazo | NPC | 2 | CMU 19_07, CMU 18_07. Dos personas, 2,4 s. Necesita otro personaje |
| `Shelter` ↻<br>se refugia detrás de alguien | NPC | 2 | CMU 22_11, CMU 23_11. Necesita otro personaje |
| `Help_Up`<br>la ayudan a levantarse, o ayuda ella | ambos | 2 | CMU 23_01, CMU 22_01*. Desde una silla, no desde el piso. Necesita otro personaje |
| `Give_Item`<br>entrega o recibe un objeto | NPC | 2 | CMU 22_13, CMU 23_13*. Necesita el objeto |
| `Comfort`<br>le apoya la mano a alguien | NPC | 3 | CMU 22_04, CMU 23_04*. Necesita otro personaje |
| `Beg` ↻<br>pide ayuda o que no la dejen | NPC | 3 | **Sin captura:** a mano o conseguir otra |

### Cara

Ya tiene párpados, ojos que giran, boca por dentro, parpadeo, mirada, alerta, miedo, dolor, esfuerzo y cara sin vida. Falta esto:

| Movimiento | Para | P | De dónde sale |
|---|---|---|---|
| `Face_Anger`<br>enojo | ambos | 2 | **Sin captura:** a mano o conseguir otra. Necesita las formas de la cara, que ya están |
| `Face_Sad`<br>tristeza y llanto | ambos | 2 | **Sin captura:** a mano o conseguir otra. Necesita las formas de la cara, que ya están |
| `Mouth_Breath` ↻<br>boca entreabierta al respirar | ambos | 2 | **Sin captura:** a mano o conseguir otra. Necesita las formas de la cara, que ya están |
| `Visemes`<br>formas de la boca para hablar (unas 12) | NPC | 2 | **Sin captura:** a mano o conseguir otra. Solo si habla con voz. Necesita las formas de la cara, que ya están |
| `Face_Relief`<br>alivio | ambos | 3 | **Sin captura:** a mano o conseguir otra. Necesita las formas de la cara, que ya están |

### Capas que se suman a todo

Van encima de cualquier movimiento, así no hay que multiplicar los clips.

| Movimiento | Para | P | De dónde sale |
|---|---|---|---|
| `Pistol_Aim_Offset`<br>apunta arriba, abajo y a los lados | ambos | 1 | **Sin captura:** a mano o conseguir otra. De guía, UAL Pistol_Aim_Up*, UAL Pistol_Aim_Down*. A partir de la pose que ya tiene |
| `Shotgun_Aim_Offset`<br>lo mismo con la escopeta | ambos | 1 | **Sin captura:** a mano o conseguir otra. A partir de la pose que ya tiene |
| `Head_Yes_No`<br>asiente y niega | NPC | 1 | **Sin captura:** a mano o conseguir otra |
| `Tremble` ↻<br>temblor de miedo o frío | ambos | 2 | **Sin captura:** a mano o conseguir otra |
| `Lean_Turn`<br>se inclina al doblar | ambos | 2 | **Sin captura:** a mano o conseguir otra. Poses de mezcla para caminar y correr en curva |
| `Hand_Poses`<br>manos: relajada, puño, agarrar, señalar | ambos | 2 | **Sin captura:** a mano o conseguir otra. Hay tres viejas: Hands_Relaxed, Hands_Grip y Hands_Fist |

## Tomas que conviene evitar

- **CMU 90_16, 90_12 y 85_15:** figuran como caídas, pero son acrobacias.
- **CMU 111_06, 111_12 y 111_21:** levantarse, acostarse y rodar. Tienen saltos de más de 60 cm entre dos cuadros.
- **CMU 19_04, 41_07, 62_25 y 104_55:** tienen saltos de 40 a 68 cm entre dos cuadros.
- **Sujetos 77 y 139, y 91 y 105:** son las mismas tomas repetidas con otro nombre. Por ejemplo, 77_05 figura como linterna y 139_05 como sacar un arma, y son iguales.

## Cómo se revisó

Medí 301 tomas de CMU (duración, altura de cadera, velocidad, ruido y saltos) y miré 99 dibujadas en palitos. De 100STYLE y de UAL comprobé que los archivos existen, sin abrirlos. En `movimientos.json` está cada movimiento con su empalme, lo que necesita y las medidas de sus tomas. CMU y 100STYLE piden crédito; UAL no.
