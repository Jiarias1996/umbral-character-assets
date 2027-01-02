#!/bin/bash
export OMP_NUM_THREADS=1;cd /home/claude/work/V2/estados/scr;P=/home/claude/bpyenv/bin/python
while pgrep -f "cola.sh$|es_andar.py|es_todo.py|es_estado.py" >/dev/null;do sleep 5;done
grep -q "05 Idle 05" ../tmp/cola.log || $P es_todo.py idle 05
$P es_estado.py ovillo,tapa,arrodillado
echo FIN2
