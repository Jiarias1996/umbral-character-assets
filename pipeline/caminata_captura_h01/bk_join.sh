# finishing of the start and the stop, as in pulido_clips.sh
cd /home/claude/work/BK;export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 W_=/home/claude/work/P/;P="/home/claude/bpyenv/bin/python"
$P ../../scripts/bk_compose.py cmp
one(){ k=cmp/$1.npz;$P ../../scripts/finish.py $k;$P ../../scripts/spread.py $k;for t in 8 6; do $P ../../scripts/armclear4.py $k /tmp/bk_ac_$1.npz 3 $W_/rig.npz $t >/tmp/bk_ac_$1.txt && $P ../../scripts/armpost2.py $k /tmp/bk_ac_$1.npz open;done; }
one Walk_Back_Start & one Walk_Back_Stop; wait
