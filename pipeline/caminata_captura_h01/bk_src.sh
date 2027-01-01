# bk_src.sh : walking backwards, loop (bw) and whole take (bss), from CMU 113_01: retarget, knees against the capture, legs apart, arms clear
cd /home/claude/work/BK;export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 W_=/home/claude/work/P/;P="/home/claude/bpyenv/bin/python"
one(){ $P ../../scripts/bk_retarget.py $1.json $1.npz > $1.log && $P ../../scripts/polish.py $1.npz $1.npz "$2" > $1_pl.txt; }
one bw '{}' & one bss '{"cyc":0,"hold":[60,60]}' ; wait
$P ../../scripts/bk_head.py cyc:bw.npz bss.npz
$P ../../scripts/finish.py cyc:bw.npz > bw_fin.txt; $P ../../scripts/spread.py cyc:bw.npz >> bw_fin.txt
for t in 6 4; do $P ../../scripts/armclear4.py bw.npz /tmp/bk_ac.npz 3 $W_/rig.npz $t > /tmp/bk_ac.txt && $P ../../scripts/armpost2.py bw.npz /tmp/bk_ac.npz cyc; done
cp bw.npz cmp/Walk_Back.npz
$P ../../scripts/bk_compose.py cmp
cat *_pl.txt bw_fin.txt
