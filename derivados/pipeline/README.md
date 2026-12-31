# Pipeline del piloto (Blender sin pantalla)

Scripts usados para el piloto de rig y animación del humano 01 y el robot 04. Corren con el paquete `bpy` de PyPI (Blender 5.3.1) en Python 3.13, sin interfaz y sin GPU.

```bash
python3.13 -m venv bpyenv && ./bpyenv/bin/pip install bpy numpy scipy pillow
# Humano: esqueleto + pesos -> animaciones -> GLB
./bpyenv/bin/python rig_human.py ../../humanos/01.glb work/h01_rig
./bpyenv/bin/python anim_human.py work/h01_rig.blend work/h01_anim work/h01_rig_landmarks.json
./bpyenv/bin/python export_glb.py work/h01_anim.blend ../humanos/01_rig.glb
# Robot 04 (rig rígido con articulaciones ubicadas a mano)
./bpyenv/bin/python rig_robot04.py ../../robots/04.glb work/r04_rig
./bpyenv/bin/python anim_robot.py work/r04_rig.blend work/r04_anim work/r04_rig_landmarks.json
./bpyenv/bin/python export_glb.py work/r04_anim.blend ../robots/04_rig.glb
# Validación
./bpyenv/bin/python validate.py work/h01_rig.blend renders/h01          # poses de prueba, estiramientos, intersecciones, renders
./bpyenv/bin/python val_anim.py work/h01_anim.blend renders/h01a work/h01_rig_landmarks.json   # patinaje de pies
./bpyenv/bin/python val_anim_mesh.py work/h01_anim.blend renders/h01     # estiramientos e intersecciones durante la animación
python3 check_glb.py ../humanos/01_rig.glb                               # integridad del GLB exportado
```

Archivos clave: `landmarks.py` (articulaciones del humano a partir de la malla en T-pose), `fingers2.py` (dedos), `voxel_weights.py` (pesos geodésicos en vóxeles), `posing.py` (poses de prueba), `anim_human.py` / `anim_robot.py` (IK analítica de piernas con pies bloqueados).

## Set completo de movimientos (tercera etapa)

```bash
# Humanos: primero el rig (build_human.sh NN) y después el set completo
./build_human.sh 01 && ./build_human2.sh 01
# El humano 13 trae las piernas pegadas en la malla original: se separan y se fija la entrepierna
CUT_LEGS=1 CROTCH_FIX=0.76 ./build_human.sh 13 && ./build_human2.sh 13
# Robots: rig de la etapa anterior + movimientos y ataques definidos en reportes/robots/NN/moves.json
./bpyenv/bin/python anim_legged2.py work/r01_rig.blend work/r01_anim2 work/r01_rig_landmarks.json ../reportes/robots/01/moves.json
./bpyenv/bin/python anim_robot2.py  work/r04_rig.blend work/r04_anim2 work/r04_rig_landmarks.json
./bpyenv/bin/python anim_tank2.py   work/r05_rig.blend work/r05_anim2 work/r05_rig_landmarks.json
# Revisión visual
./bpyenv/bin/python montage.py work/h01/anim2.blend renders/m_h01 '{"seq":[["Run_InPlace",90,1],["Shotgun_Aim",30,10]]}'
python3 montage_gif.py renders/m_h01 h01.gif
```

Archivos nuevos: `anim_human2.py` (todas las acciones humanas, IK de brazos y piernas, anclajes de armas), `estilos_humanos.json` (estilo de cada humano), `anim_legged2.py` (robots con patas: direcciones, giros y ataques por pistas de poses), `anim_robot2.py` (robot 04), `anim_tank2.py` (tanque), `val_depth.py` (cuánto se mete un brazo o una pierna en el cuerpo), `props.py` (armas de referencia solo para los renders).
