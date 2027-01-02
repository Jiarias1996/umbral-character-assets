Programas de la segunda entrega. Las rutas son las de la máquina donde se hicieron, y usan también los de la carpeta de arriba.

- `heridos/`: `hr_*.py`, de las tomas de CMU y 100STYLE a cada persona.
- `muertes/`: el comienzo desde la captura y la caída simulada con MuJoCo sobre el cuerpo de cada uno.
- `estados/`: quietos, gestos, alerta, miedo y acurrucarse. `final.sh` rehace todo.
- `armas/`: la marcha con otro torso y las armas. **La manera de cada uno está en `ar_manera.py`.**
- `pelea/`: puños, patadas y cuchillo de la 01 llevados a los otros 13.
- `junta/`: `junta.py NN` une todo y fija los empalmes, `lima.py NN` saca saltos, `alza.py NN` saca manos y pies del piso, `entrada.py NN` alarga el arranque de golpes y muertes, `mano.py`, `latigo.py` y `latigo_fix.py` buscan y corrigen muñecas y brazos que pegan un latigazo, `exporta.sh NN` escribe los tres GLB y los comprueba, `datos.py` y `datoschk.py` escriben y comprueban los tiempos, `h_video.py` y `h_video_junta.py` hacen el video leyendo los GLB.
