#!/bin/bash
export OMP_NUM_THREADS=1;cd /home/claude/work/V2/estados/scr
while pgrep -f "es_todo.py gestos todos|es_estado.py todos|es_todo.py idle todos" >/dev/null;do sleep 5;done
/home/claude/bpyenv/bin/python es_todo.py idle 04
/home/claude/bpyenv/bin/python es_todo.py gestos todos lava,mosca,habla,discute,menton,senala,frio2,jarras2,panza
/home/claude/bpyenv/bin/python es_todo.py mirar todos
cd ../w;/home/claude/bpyenv/bin/python ../scr/es_andar.py fuente pasar todos
echo FIN
 es_todo.py idle 05
