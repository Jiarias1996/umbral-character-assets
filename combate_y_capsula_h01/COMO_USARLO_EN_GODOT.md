# Golpes, cuchillo y cápsula en Godot 4

Esto **no se probó en Godot**. Los tiempos están en `datos/eventos.json` (bloques `punos_y_patadas` y `cuchillo`) y en `datos/eventos_capsula.json`, en segundos dentro de cada movimiento. Los puntos están en metros y en ejes de Blender: ella mira a -Y, su izquierda es +X y la altura es Z. En Godot, el punto (x, y, z) es (x, z, -y).

## Golpes: qué pasa si acierta

Cada golpe tiene su versión `_Impact`, idéntica hasta el contacto. Arrancá siempre la común y cambiá solo si pega:

```gdscript
# jugador: AnimationPlayer
func acerto(golpe: String) -> void:
	var t := jugador.current_animation_position
	jugador.play(golpe + "_Impact", 0.0)
	jugador.seek(t, true)
```

Con las versiones `_Impact` ya no hace falta la pausa larga que te había sugerido. Si querés más peso, sumá una pausa de 0,03 a 0,05 s.

- `contactos`: cuándo, con qué parte y en qué punto llega.
- `encadena_otro_desde_s`: desde ahí podés pasar a otro golpe con 0,1 s de cruce.
- Estados: `Idle` → `Fight_Enter` → `Fight_Idle` → cualquier golpe o paso → `Fight_Idle` → `Fight_Exit` → `Idle`. `Punch_Desperate` y `Kick_Shove` van de `Idle` a `Idle`.
- Los pasos, `Fight_Enter`, `Fight_Exit` y `Punch_Desperate` avanzan con `Root`, y tienen versión `_InPlace`.

## Cuchillo

1. Agregá un `BoneAttachment3D` en `WeaponSocket_R`.
2. Poné `cuchillo_de_prueba.glb` adentro, sin moverlo ni girarlo. Si usás tu modelo, copiá su posición y su orientación.
3. Mostralo a los 0,30 s de `Knife_Enter` y escondelo a los 0,66 s de `Knife_Exit`.

Estados: `Idle` → `Knife_Enter` → `Knife_Idle` → cualquier ataque → `Knife_Idle` → `Knife_Exit` → `Idle`. En `contactos` están la ventana de daño, la punta, el alcance y la pausa de impacto. Acá la pausa sí hace falta, porque no hay versiones `_Impact`.

## Cápsula

Está en `humano_01_capsula.glb`. Cada movimiento **ya trae su cara**: no le pongas otra encima. Si querés cambiarla, desactivá las pistas de `UMBRAL_Face`, `Eye_L` y `Eye_R` de ese movimiento.

### Dónde pararla

Medidas supuestas: 1 m de radio interior y 2,3 m de alto.

- `cap0` en `eventos_capsula.json` dice dónde va `Root` dentro de la cápsula al empezar cada movimiento de la resignada y la inquieta.
- En la desesperada, `Root` va a 0,48 m del centro, hacia el vidrio que golpea. Solo `Enter` y `Exit` lo mueven.
- Algunos movimientos terminan con el cuerpo girado y `Root` sin girar. Al encadenar, girá el personaje lo que dice `giro_fin`, y restá `giro_inicio` del que sigue.

### Lo más simple: los bucles armados

`Capsule_Desp_Loop_A` (25 s), `Capsule_Desp_Loop_B` (27 s), `Capsule_Sad_Loop_A` (40 s) y `Capsule_Rest_Loop_A` (33 s). Cierran exactos. Si hay varias cápsulas juntas, arrancá cada una en otro segundo y a una velocidad de entre 0,94 y 1,06.

### Para que no se repita nunca: sorteo

Los pesos están en `sorteo`. La regla:

1. Poné el bucle base un rato al azar: 6 a 14 s sentada, 4 a 9 s parada, 2 a 6 s inquieta. La desesperada casi no espera.
2. Elegí una variante por peso, sin repetir las últimas dos (tres en la desesperada, y nunca dos seguidas de la misma familia).
3. Reproducila a una velocidad al azar entre 0,94 y 1,06, y volvé a la base.

```gdscript
var ultimas: Array[String] = []

func sortear(pesos: Dictionary, memoria := 2) -> String:
	var total := 0.0
	for k in pesos:
		if not ultimas.has(k): total += pesos[k]
	var r := randf() * total
	for k in pesos:
		if ultimas.has(k): continue
		r -= pesos[k]
		if r <= 0.0:
			ultimas.push_back(k)
			if ultimas.size() > memoria: ultimas.pop_front()
			return k
	return pesos.keys()[0]
```

Para la desesperada conviene sumar cansancio: cada golpe suma 0,1 y cada pausa resta 0,25. Con mucho cansancio, bajá el peso de los golpes y subí el de `Surrender`, `Search` y `Retreat`. Después de rendirse, volvé con un golpe fuerte.

### Sonidos, grietas y vibración

Cada golpe al vidrio está en `contactos`, con el segundo, la parte del cuerpo, el punto y la fuerza de 0 a 1. Usalos para el sonido, para sacudir el vidrio y para ir sumando grietas donde pega.
