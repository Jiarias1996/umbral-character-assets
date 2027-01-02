# Puños y patadas en Godot 4

Todos los tiempos están en `datos/eventos.json`, bajo `punos_y_patadas`, en segundos dentro de cada movimiento. Esto **no se probó en Godot**.

## Estados

`Idle` → `Fight_Enter` → `Fight_Idle` → cualquier golpe → `Fight_Idle` → `Fight_Exit` → `Idle`.

- Los golpes en guardia empiezan y terminan exactos en el cuadro 0 de `Fight_Idle`. Si entrás en otro momento del bucle, usá 0,08 a 0,1 s de cruce.
- `Punch_Desperate` y `Kick_Shove` salen de `Idle` y vuelven a `Idle`, sin pasar por la guardia.
- `Fight_Enter`, `Fight_Exit` y `Punch_Desperate` avanzan con el hueso `Root`. Tienen versión `_InPlace`. Los demás no se mueven del lugar.

## Golpear

Para cada movimiento, `eventos.json` trae estos datos. Los cuatro primeros están en la lista `golpes`, que en `Punch_Combo` tiene tres entradas:

- `contacto_s`: cuándo llega.
- `ventana_s`: entre qué segundos tiene que estar prendida el área de daño.
- `hueso`: dónde colgarla, con un `BoneAttachment3D`.
- `alcance_m` y `altura_m`: hasta dónde llega, medido desde la cadera en guardia y desde el piso.
- `pausa_al_impacto_s`: cuánto frenar la animación si el golpe acierta. Poné la velocidad en 0 (o casi) durante ese tiempo en los dos personajes. Si falla, no pauses.

```gdscript
# EVENTOS es el bloque punos_y_patadas de eventos.json
func acerto(golpe: String) -> void:
	arbol.set("parameters/velocidad/scale", 0.02)   # un AnimationNodeTimeScale
	await get_tree().create_timer(EVENTOS[golpe].pausa_al_impacto_s).timeout
	arbol.set("parameters/velocidad/scale", 1.0)
```

## Encadenar

Desde `encadena_otro_desde_s` podés pasar a otro golpe en guardia con 0,1 s de cruce. Los pies están en las mismas marcas en todos, así que no patinan. En el video, izquierda, derecha y gancho están encadenados así.

`vuelve_el_control_s` dice desde cuándo el jugador puede moverse.

## Cara

`cara` dice qué animación facial va con cada uno. Va en su propio nodo, como las demás.

## Con quién combinan

Del lado del que recibe: `Hit_Front` para los directos, `Hit_Left` o `Hit_Right` para el gancho y la patada de costado, y `Stagger_Back` para la patada de frente y `Kick_Shove`. Empezalos en el cuadro del contacto.
