# builds every fast exit in /home/claude/work/RS (2 processes); reads P/, writes only RS/
cd /home/claude/work;P="/home/claude/bpyenv/bin/python";export PYTHONPATH= W_=/home/claude/work/P/ OMP_NUM_THREADS=1 P
F=${1:-}
[ -z "$NOGEN" ] && $P ../scripts/rs_fast.py RS/cmp $F > /tmp/rs_gen.txt
L=$( [ -n "$F" ] && echo $F | tr , '\n' | sed 's#^#RS/cmp/#;s#$#.npz#' || ls RS/cmp/*.npz )
ac(){ b=$(basename $1 .npz); $P ../scripts/armclear4.py $1 /tmp/rs_ac_$b.npz 3 rig.npz $3 > /tmp/rs_ac_$b.txt && $P ../scripts/armpost2.py $1 /tmp/rs_ac_$b.npz $2 >> /tmp/rs_ac_$b.txt; }; export -f ac
echo $L | xargs -P 2 -n 4 $P ../scripts/finish.py > /tmp/rs_fin.txt
echo $L | xargs -P 2 -n 1 $P ../scripts/rs_spread.py > /tmp/rs_spr.txt
echo $L | xargs -P 2 -n 1 bash -c 'ac $0 open 8; ac $0 open 6'
