# Caminata desde captura real, humano 01

Python 3.13 con bpy 5.3.1, numpy, scipy y Pillow. Los scripts esperan esta disposición: `/home/claude/scripts` (estos archivos), `/home/claude/work` (trabajo) y `/home/claude/mocap/{cmu,100style}` (capturas).

1. `scan.py`, `gait.py`, `closure.py`, `xs_scan.py`: miden las tomas (velocidad, ángulos, ruido, cierre de bucle) y eligen la fuente.
2. `prep.py`, `dump_rig.py`: copia de trabajo del rig corregido y volcado de huesos, malla y pesos.
3. `full.sh c0702`: `retarget.py` (retargeting anatómico con contactos), `armclear.py` (despeje mínimo de brazos sobre la malla) y controles. `armclear2.py` da la segunda pasada.
4. `bake.py`, `deliver.py`: acción sobre el rig, `.blend` y `.glb`.
5. `compare.py`, `ground.py`, `collide.py`, `smoothchk.py`: comparación cuadro a cuadro, pies, choques y suavidad.
6. `abc.py`, `render_all.py`, `sheet8.py`: video de tres elementos y lámina de las ocho fases.

Los ajustes de esta entrega están en `caminata_captura_h01/datos/ajustes_retarget.json`.

## Carrera

`runscan.py` mide las corridas de CMU, `retarget.py r0907.json` las adapta (con fase de vuelo), `armclear3.py` despeja antebrazos girando el brazo hacia afuera antes que abriéndolo, `deliver2.py` arma el archivo con todos los clips y `loopchk.py` verifica el cierre del ciclo en el `.glb`. La caminata da exactamente el mismo resultado con esta versión de `retarget.py`.

## Carrera

`render_run.py` y `video_run.py` arman los cuadros y el video de `carrera_captura_h01`. El resto del proceso es el mismo de la caminata.

## Laterales y sigilo

`dirscan.py` mide los ciclos por dirección de avance, `one.sh` hace el proceso completo de un movimiento (`sl`, `sr`, `k136`; sus ajustes están en `laterales_sigilo_captura_h01/datos`), `glbcheck.py` reproduce el GLB sin Blender y `render_ls.py` con `video_ls.py` arman los videos.

## Quieto, arranque y frenada

`startscan.py` e `idlescan.py` buscan las tomas, `compose.py` arma los tres clips y sus empalmes (ajustes en `quieto_arranque_frenada_h01/datos`), `composechk.py` y `glbjoin.py` los miden, y `seq.py`, `render_sq.py` y `video_sq.py` arman el video.

## De caminar a correr, de correr a caminar y frenada

`transcan.py` busca las tomas, `stick3.py` las muestra en su esqueleto, `retarget.py` las adapta sin repetirlas (`open`, `mirror`, `gait_mix`, `vel_span`, `toe_h`; ajustes en `j55.json` y `j57.json`), `trans.py` arma los tres clips, `armpost.py` despeja los brazos, `transchk.py` mide los empalmes, y `seq2.py`, `render_wr.py` y `video_wr.py` arman el video.

## Giros

`turnscan.py` muestra rumbo y apoyos de cada toma, `retarget.py` las adapta con cambio de rumbo (`turn`; ajustes en `t17.json`, `t19.json`, `w19.json` y `w17.json`), `turns.py` arma los cuatro clips con el recorrido y el rumbo en el hueso `Root`, `turnchk.py` y `turncmp.py` los miden, y `seq3.py`, `render_tn.py` y `video_tn.py` arman el video.

## Medias vueltas

`uturnscan.py` busca las medias vueltas en toda la biblioteca, `uturnplot.py` y `ustick.py` muestran apoyos, rumbo y poses, `retarget.py` las adapta (ajustes en `u1l.json`, `u1r.json`, `v4l.json` y `v4r.json`), `turns180.py` arma los cuatro clips, `turnchk.py`, `turncmp.py` (con `180`) y `uknee.py` los miden, y `seq4.py`, `render_ut.py` y `video_ut.py` arman el video.

## Armas

`arma.py` lleva los diecinueve movimientos a pistola y escopeta (ajustes en `armas.json`), `arma_actions.py` arma levantar, bajar, disparar, bombear y recargar, `armshot.py` da láminas rápidas, `armcol.py`, `armjoin.py` y `armcmp.py` miden choques, empalmes, suavidad y parecido con la persona armada, `deliver3.py`, `glbcheck_armas.py` y `glbjoin_armas.py` arman y verifican los GLB, `props2.py` hace las armas de prueba, y `seqarm.py`, `render_am.py`, `video_am.py` y `sheet_am.py` arman el video y la lámina.

## Pulido

`pulido_fuentes.sh` y `pulido_clips.sh` rehacen todo: `polish.py` ajusta las rodillas de cada toma contra la captura, `spread.py` separa las piernas, `finish.py` suaviza el pie en el aire, `armclear4.py` con `armpost2.py` despejan los brazos, y después corren `compose.py`, `trans.py`, `turns.py` y `turns180.py`. `qa.py`, `slip.py` y `legcol.py` comparan antes y después. `seqpol.py`, `render_pol.py` y `video_pol.py` arman el video.

## Cara, retroceso, acciones en movimiento y salidas rápidas

- **Cara:** `fc_fix.py` corrige los pesos del rig (`base_2k.blend` a `base_2k_cara.blend`), `fc_head.py` limita la cabeza que mira al techo, y `fc_measure.py` y `fc_cheek.py` miden la deformación y la mejilla.
- **Retroceso y acciones en movimiento:** `bk_all.sh`, con los ajustes `bw.json` y `bss.json`.
- **Salidas rápidas:** `rs_take.sh rs3`, `rs_take.sh rs2`, `rs_build.sh`, `rs_armas.sh` y `rs_puntos.py`.
- **Todo junto:** los clips pasan por `fc_head.py` a una carpeta única, y ahí corren `arma.py`, `arma_actions.py`, `rs_arma.py`, `nn_bk_arma.py`, `nn_bk_actions.py` y `nn_bk_layers.py` con `W_` y `N_` apuntando a ella. `exportar_todo.sh` arma los tres archivos (`deliver4.py`) y los verifica (`glball.py`).
- **Video:** `seqtodo.py`, `render_todo.py` y `video_todo.py`.
- **Lista de movimientos:** `an_medir.py`, `an_tiras.py` y `an_lista.py`.

## Golpes y muertes, estados de terror y cara

- **Golpes, caídas y muertes:** `gp_build.py` (primero `Down_Front_pose` y `Knockdown_Back`, después el resto) y `gp_add.py` para las capas; `gp_check.py` mide piso, empalmes y choques. Las poses finales están en `golpes_terror_cara_h01/datos`.
- **Estados de terror:** `tr_cfg.py`, `tr_take.sh`, `tr_states.sh`, `tr_walk.sh`, `tr_layers.py`, `tr_final.py`, `tr_check.py`, con los ajustes de `ajustes_terror`.
- **Cara:** `ex_face.py` la pone en un `.blend`, `ex_export.py` en un `.glb` ya exportado y `ex_check.py` lo verifica. Los datos están en `golpes_terror_cara_h01/datos/cara_fuente` (variable `EXD`).
- **Todo junto:** `exportar_con_cara.sh`, con `deliver5.py` y `glball2.py`.
- **Video:** `seqter.py`, `render_ter.py` y `video_ter.py`.
