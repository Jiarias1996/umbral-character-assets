# KN: cuchillo del humano 01
16 clips en cmp/ (120 Hz), captura alineada en ref/ (todos menos Knife_Idle), check.json, eventos.json.

## Cuchillo y socket
- kn_prop.py: `make(socket=True)` devuelve el objeto listo para emparentar a WeaponSocket_R sin más transformación; `make()` lo devuelve en sus ejes: origen en el medio del mango, +Z punta, +Y filo, +X costado. Hoja 15 cm x 3 cm, mango 11,2 cm x 1,6 x 2,2 cm; punta a 21 cm del origen.
- La matriz cuchillo -> WeaponSocket_R está en src/grip.npz, `KNIFE` (4x4). `L` = rotaciones locales de los dedos. El socket conserva su convención (X+ dorso, Y+ hacia los dedos, Z+ lado del pulgar). OJO: el cañón de la pistola va en Y; la hoja sale por el lado del pulgar, a unos 52 grados del antebrazo.
- cmp/*.npz trae además `hits` y `knife` (bool por cuadro: cuchillo visible). Enter: aparece en la cadera. Exit: desaparece ahí.

## Regenerar
PY="/home/claude/bpyenv/bin/python -I /home/claude/scripts"
1. $PY/kn_grip2.py (agarre)   2. $PY/kn_build.py guard (Knife_Idle y la pose de guardia src/KGUARD.npz)
3. $PY/kn_build.py Knife_Slash ... (nombres de funciones de kn_moves.py)   4. $PY/kn_check.py   5. $PY/kn_eventos.py
Láminas: python3 kn_sheet.py out.png ancho columnas Clip:vista:cuadros; kn_abc.py = nn_abc.py con el cuchillo (prop 'none'), respeta `knife`. kn_hand.py = mano de cerca.

## Cómo está hecho
- Mismo método que pk_moves.py: toma + claves de tiempo + huellas de la guardia de los puños (mismas marcas: se encadenan con ellas si se mezcla el tronco).
- Captura: cadera, tronco, piernas en el aire, ritmo y brazos. Toma y cuadros de cada clip en eventos.json.
- A mano: dedos, muñeca (ángulos dentro de rango: giro -85/80, flexión -42/36, desvío -32/16), muñeca llevada a un punto en cargas y contactos (codo de la captura salvo Stab_Up, Stab_Grab, Down_Stab, Enter y Exit, con dirección de codo fija), mirada, pies.
- kn_build.py: `slc` evita el salto de 360 grados en las mezclas; `skink` mete la hoja (1 cm más gorda) en el despeje contra cuerpo y brazo izquierdo.

## Flojo
- No hay ninguna captura de cuchillo de verdad: las espadas de CMU 02_07 a 02_09 son una rutina lenta a dos manos y no sirvieron. Son golpes al aire, sin freno en el impacto: usar la pausa sugerida.
- Agarre: por dentro del puño el mango se mete hasta 5,9 mm en la base del mayor y flota hasta 8 mm en la punta del índice; no se ve de afuera.
- Los pasos: tronco de boxeo, pies a marcas hechas a mano. Lunge: el segundo paso es a mano. Combo: el tercer golpe está muy retocado. Stab_Grab: la segunda puñalada repite la captura ida y vuelta. Down_Stab: la cadera baja a mano, no apoya rodilla.
- Enter y Exit: el viaje de la mano a la cadera es a mano; no hay funda en el modelo.
- Revés: la punta llega a 7 m/s, más lento que el tajo (12).
- En Lunge el brazo izquierdo y en Desperate el izquierdo rozan el traje 5 y 8 mm.
- Revisado en láminas y mediciones, no en movimiento ni en Godot.
