# Los 14 humanos en Godot 4

Nada de esto **se probó en Godot**.

Vale todo lo que explican las guías de la 01: `golpes_terror_cara_h01/COMO_USARLO_EN_GODOT.md` para las salidas, las armas, las capas y la cara, y la de `punos_patadas_h01`, en la rama `punos-patadas-h01`, para pelear. Acá va solo lo que cambia.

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

- En `eventos.json` de los humanos 02 a 14, todos los cuadros van a 60 por segundo, igual que los GLB. En el de la 01, `golpes_caidas_muertes`, `estados_de_terror` y `punos_y_patadas` siguen a 120.
- Si usás las versiones `_InPlace`, mové a cada uno con su `velocidad_m_s`. Con la velocidad de otro, patina.
- `alcance_m` y `altura_m` de cada golpe están medidos en ese cuerpo.

## Varios a la vez

Para que no se muevan en espejo, arrancá `Idle`, `Walk` y `Blink_Auto` de cada uno en un segundo distinto, con `seek` o con el `start_offset` del nodo.

## Peso

Cada archivo trae la malla completa. Si un personaje usa los tres, importá uno como escena y de los otros dos sacá solo la biblioteca de animaciones, para no repetir las texturas en memoria.
