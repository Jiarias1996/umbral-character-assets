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
