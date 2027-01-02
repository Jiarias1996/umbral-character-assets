#!/bin/bash
export OMP_NUM_THREADS=1;cd /home/claude/work/V2/estados/scr;P=/home/claude/bpyenv/bin/python
$P es_todo.py idle todos
$P es_estado.py tapa,ovillo,arrodillado,abrazo,mira,adelante,firme
$P es_todo.py gestos todos
$P es_todo.py mirar todos
$P es_estado.py tensa,media,escucha
cd ../w;$P ../scr/es_andar.py fuente pasar todos
echo FIN
cd ../scr;$P es_estado.py guardia
echo FIN3
