# armed versions of everything in RS/cmp
mkdir -p /home/claude/work/RS/W/cmp;cd /home/claude/work/RS/W;for f in rig.npz armas.json c0702.npz r0907.npz sl.npz sr.npz k136.npz id.npz;do ln -sf /home/claude/work/P/$f .;done;for f in /home/claude/work/P/cmp/*.npz /home/claude/work/RS/cmp/*.npz;do ln -sf $f cmp/;done
W_=/home/claude/work/RS/W/ OMP_NUM_THREADS=1 /home/claude/bpyenv/bin/python /home/claude/scripts/rs_arma.py /home/claude/work/RS/arm $1
