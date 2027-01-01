# Salidas rápidas en Godot 4

Los datos están en `puntos_de_salida.json`. Todos los tiempos son segundos dentro de cada clip, a velocidad 1. Esto **no se probó en Godot**.

## La idea

`Walk` dura 2,1667 s y tiene cuatro salidas: 0 / 0,5 / 1,05 / 1,6 s. `Run` dura 0,75 s y tiene dos: 0 / 0,3833 s. Cada una es el momento justo antes de un apoyo. Cuando llega una orden:

1. Mirá en qué segundo va el ciclo (`AnimationNodeStateMachinePlayback.get_current_play_position()`).
2. Buscá la próxima salida.
3. Al llegar, pasá al clip de esa salida: sin sufijo o `_R1` en 0, `_L1`, `_R2` o `_L2`. `R` y `L` dicen qué pie apoya enseguida.
4. Cuando el clip termina, entrá al ciclo en `entrada_s`, que no siempre es 0.

## En un AnimationTree

- Raíz `AnimationNodeStateMachine`, con un estado por clip. Las transiciones exactas van con `xfade_time = 0`.
- Para entrar a `Walk` en 0,5 s, poné el ciclo en un `AnimationNodeBlendTree` con `AnimationNodeTimeSeek`, y pedí el salto en el mismo cuadro del cambio. Otra forma es duplicar el ciclo en cuatro estados y usar `start_offset` en `AnimationNodeAnimation` con `use_custom_timeline`.
- `Idle` sale en cualquier momento con 0,15 s de cruce: los pies están en el mismo lugar durante todo el ciclo.
- Movimiento: usá el hueso `Root` como `root_motion_track`. Con las versiones `_InPlace`, el juego tiene que mover al personaje.
- Actualizá el árbol en física (`callback_mode_process = PHYSICS`) para no pasarte de la salida.

```gdscript
const SALIDAS := {"Walk": [0.0, 0.5, 1.05, 1.6], "Run": [0.0, 0.3833]}
const SUFIJO := {"Walk": ["", "_L1", "_R2", "_L2"], "Run": ["", "_L1"]}
const LARGO := {"Walk": 2.1667, "Run": 0.75}

# Devuelve [segundos que faltan, sufijo del clip]
func proxima_salida(ciclo: String, t: float) -> Array:
	for i in SALIDAS[ciclo].size():
		if SALIDAS[ciclo][i] >= t:
			return [SALIDAS[ciclo][i] - t, SUFIJO[ciclo][i]]
	return [LARGO[ciclo] - t, SUFIJO[ciclo][0]]
```

Los clips `Walk_Stop_Quick` y `Run_Stop_Quick` también llevan `_R1` en la salida 0.

## Cortar un clip antes de que termine

`durante_el_clip` dice dos cosas:

- `libre_desde_s`, en los que terminan en `Idle`: desde ahí los pies ya no se mueven, así que se puede pasar a cualquier cosa que salga de `Idle` con 0,3 s de cruce.
- `pases_anticipados`, en los que terminan caminando: desde ahí el clip ya se parece a la caminata en un punto de salida. No es exacto: trae la diferencia de pose y el cruce que conviene.

## Con armas

La misma tabla vale con `Pistol_Low_`, `Shotgun_Low_`, `Pistol_Aim_` y `Shotgun_Aim_`. Apuntando no hay carrera.

## Retroceder

`Walk_Back_Start`, `Walk_Back` y `Walk_Back_Stop` empalman en 0, con `Idle` en las puntas. No hay pase directo de avanzar a retroceder: pasa por `Idle`.

## Disparar y recargar en movimiento

Hay dos formas:

- **Capas** (`Add_Pistol_Aim_Fire`, `Add_Pistol_Aim_Reload`, `Add_Shotgun_Aim_Fire`, `Add_Shotgun_Aim_Pump`, `Add_Shotgun_Aim_Load`): responden en el momento. Mueven solo los 49 huesos de la columna para arriba y guardan la diferencia con la pose de apuntar, sobre la pose de reposo. Van en un `AnimationNodeAdd2` o en un `AnimationNodeOneShot` con `mix_mode` en suma, encima del ciclo `_Aim_`. No las uses como reemplazo del tronco: tienen que sumarse.
- **Clips enteros** (`Pistol_Aim_Walk_Reload` y similares): empiezan y terminan en el cuadro 0 del ciclo. Sirven para el NPC y para recargar agachada, donde la capa deja la mano entre 3 y 7 cm corrida.

En `eventos.json` está cuándo sale el tiro, cuándo aparece el cargador o el cartucho y dónde va en la mano.
