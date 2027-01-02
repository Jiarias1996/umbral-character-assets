cd /home/claude/work/V2/armas; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1;P=/home/claude/bpyenv/bin/python
for n in 02 03 04 05 06 07 08 09 10 11 12 13 14; do $P sc/ar_todo.py $n cmp "Fight|Punch|Kick|Knee"; $P sc/ar_todo.py $n arm,capas ".*(Reload|Load)$"; done
$P sc/ar_herido.py 02 03 04 05 06 07 08 09 10 11 12 13 14
