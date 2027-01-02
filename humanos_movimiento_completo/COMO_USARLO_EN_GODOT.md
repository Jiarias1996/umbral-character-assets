# Los 14 humanos en Godot 4

Nada de esto **se probó en Godot**.

Vale todo lo que explican las guías de la 01: `golpes_terror_cara_h01/COMO_USARLO_EN_GODOT.md` para las salidas, las armas, las capas y la cara, y la de `combate_y_capsula_h01`, en la rama `punos-patadas-h01`, para los golpes y el cuchillo. Acá va solo lo que cambia.

## Un solo árbol para todos

Los 61 huesos y los nombres de los movimientos son iguales, así que sirve el mismo `AnimationTree`. Lo que cambia es la biblioteca de cada uno.

**No compartas las animaciones de un personaje con otro.** Cada archivo está hecho para el largo de brazos, la ropa y la bota de esa persona. Con la biblioteca de otro, las manos se meten en el cuerpo y los pies patinan.

## Tiempos propios

Cada uno tiene su ritmo: la caminata dura entre 1,93 y 2,65 segundos. Las salidas, los golpes, los pasos y los disparos caen en otro momento. Cargá los datos de cada persona en lugar de escribirlos en el código:

```gdscript
var eventos: Dictionary
var salidas: Dictionary

func cargar(numero: String) -> void:
	var base := "res://humanos/datos/humano_%s/" % numero
	eventos = JSON.parse_string(FileAccess.get_file_as_string(base + "eventos.json"))
	salidas = JSON.parse_string(FileAccess.get_file_as_string(base + "puntos_de_salida.json"))

func velocidad(clip: String) -> float:
	return eventos["movimientos"][clip]["velocidad_m_s"]
```

- En `eventos.json`, todos los cuadros van a 60 por segundo, igual que los GLB. Ahora también en el de la 01.
- Si usás las versiones `_InPlace`, mové a cada uno con su `velocidad_m_s`. Con la velocidad de otro, patina.
- `punto_desde_Root_m` y `punta_m` dicen dónde pega cada golpe en ese cuerpo.

## Elegir una muerte

Cada uno tiene `Death_Back`, `Death_Front`, `Death_Collapse`, `Death_Slow` y una de costado. Preguntá cuál existe antes de pedirla:

```gdscript
func muerte(anim: AnimationPlayer, desde: String) -> String:
	match desde:
		"frente": return "Death_Back"
		"espalda": return "Death_Front"
		"costado": return "Death_Left" if anim.has_animation("Death_Left") else "Death_Right"
	return ["Death_Collapse", "Death_Slow"].pick_random()
```

- Arrancan en el cuadro 0 de `Idle`. Desde cualquier otra pose, usá una mezcla de 0,08 a 0,15 segundos.
- `soltar_arma_cuadro` dice cuándo abrir la mano, y `sonido_cuadros`, cuándo tocan el piso la rodilla, la mano, la cadera y la cabeza.
- Cerca de una pared, conviene `Death_Collapse`, que es la que menos lugar ocupa, o pasar a ragdoll.

## Heridos

- `Injured_*` lleva la mano en la herida y `Limp_*` deja las manos libres. Con pistola, están `Pistol_Injured_Idle`, `_Walk`, `_Walk_Start` y `_Walk_Stop`.
- `Injured_Stumble` es un tropezón de una sola vez, entre dos vueltas de `Injured_Walk`.
- En `eventos.json`, `herida` dice qué tiene cada uno, por si querés ponerle la sangre ahí.

## Pelea y cuchillo

- Si el golpe pega, pasá a la versión `_Impact` en el mismo cuadro: son idénticas hasta el contacto.
- El cuchillo va en `WeaponSocket_R`. Hay uno de prueba en `combate_y_capsula_h01/glb/`, en la otra rama.

## Respiración

`Idle`, `Idle_Alert`, `Scared_Idle` y `Cower_Idle` ya respiran. No les sumes `Breath_Calm` ni `Breath_Heavy` a peso entero.

## Caras nuevas

Son 19, que se usan igual que las otras `Face_*`, de a una por vez: `Face_Sad`, `Face_Sad_In`, `Face_Sad_Out`, `Face_Resigned`, `Face_Resigned_In`, `Face_Resigned_Out`, `Face_Anguish`, `Face_Anguish_In`, `Face_Anguish_Out`, `Face_Cry`, `Face_Cry_In`, `Face_Cry_Out`, `Face_Anxious`, `Face_Anxious_In`, `Face_Anxious_Out`, `Face_Despair`, `Face_Despair_In`, `Face_Despair_Out`, `Eyes_Closed`.

## Varios a la vez

Para que no se muevan en espejo, arrancá `Idle`, `Walk` y `Blink_Auto` de cada uno en un segundo distinto, con `seek` o con el `start_offset` del nodo.

## Peso

Cada archivo trae la malla completa. Si un personaje usa los tres, importá uno como escena y de los otros dos sacá solo la biblioteca de animaciones, para no repetir las texturas en memoria.
