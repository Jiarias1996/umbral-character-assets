# Scripts de la reconstrucción del humano 01

Corren con Blender 5.3 sin interfaz (paquete `bpy`, Python 3.13) y los módulos de `pipeline/` y `pipeline/overhaul/`.

| Script | Qué hace |
|---|---|
| `audit_skeleton.py rig.blend out.json` | auditoría del esqueleto: jerarquía, pose de reposo, centros articulares contra la malla, proporciones, ejes locales y bisagras, simetría, escala, restricciones y pesos |
| `fix_skeleton.py rig_h.blend out.blend informe.json` | corrige hombro, codo y muñeca sobre una copia, unifica los ejes locales de los brazos y realinea los huesos de apoyo |
| `arm_kinematics.py anim.blend out.json Run,Walk` | ángulos anatómicos del brazo cuadro a cuadro (hombro, separación, codo, antebrazo, posición de la mano) |
| `anim_human4.py rig_fix.blend salida landmarks.json 01 estilos.json` | brazos por cinemática anatómica con separación mínima contra el cuerpo, carrera por poses clave, caminata, reposo, arranques y frenadas |
| `dump_joints.py anim.blend out.json Run,Walk` | reproducción en Blender: posición de cada hueso por cuadro y chequeo de capas que agreguen movimiento |
| `gltf_eval.py archivo.glb clip out.json` | reproductor glTF independiente (solo numpy) para comparar con Blender |
| `gltf_validator_run.js archivo.glb` | validador oficial de Khronos (paquete npm `gltf-validator`, Apache 2.0) |
| `render_views.py anim.blend carpeta spec.json` | renders con varias cámaras, primeros planos, esqueleto superpuesto y cámara lenta |
| `travel_render.py anim.blend carpeta spec.json` | el personaje recorriendo un pasillo con la cámara siguiéndolo |
| `skel_overlay.py`, `export_glb_t.py` | vista ortográfica de huesos sobre la malla; exportación GLB con tangentes |
