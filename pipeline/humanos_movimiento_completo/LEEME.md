Programas que llevan los movimientos de la 01 a otro cuerpo. Las rutas son las de la máquina donde se hicieron.

- `rig/` y `h_build.sh NN`: esqueleto y pesos desde `humanos/NN.glb`. `h_base.py`, `h_rig2.py`, `hf_weights.py`: articulaciones, manos y cuello.
- `h_estilos.py`: la manera de cada uno y su ritmo. **Para cambiar cómo se mueve alguien, se toca acá.**
- `h_rt.py`: el pase de un cuerpo a otro. `h_todo.py NN`: sin arma. `h_arm.py NN`: con arma. `h_capas.py NN`: capas. `h_ancho.py NN`: ancho del paso.
- `hf_todo.sh NN`: la cara. `h_base_glb.py NN`: la malla.
- `h_export.sh NN`: los tres GLB, con sus comprobaciones. `h_datos.py`: tiempos y golpes de cada uno.
- `h_acel.py`: busca saltos. `MED=1 h_todo.py NN`: mide pies, piso, piernas y brazos.
- `h_video.py`: dibuja el video leyendo los GLB entregados.
