cd /home/claude/work/V2/armas; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
for n in $1; do nice /home/claude/bpyenv/bin/python sc/ar_todo.py $n ${2:-cmp,arm,capas} ${3:-.}; done
