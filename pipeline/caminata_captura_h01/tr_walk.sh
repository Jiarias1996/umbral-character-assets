#!/bin/bash
# walking states: hands on the body, starts and stops, legs apart.   tr_walk.sh   (after tr_take.sh of iw, sw, lr and tr_states.sh)
export OMP_NUM_THREADS=1;P=/home/claude/bpyenv/bin/python;S=/home/claude/scripts;B=/home/claude/work/TR;O=$B/w;mkdir -p $O;cd $O;ID=/home/claude/work/N/cmp/Idle.npz;A=$B/src
H(){ $P $S/tr_hands.py $1 $2 "$3" $4; };LI='"order":"RL","step":6,"near":[0.0,0.012],"gmax":52'
$P $S/tr_run.py 120 $A/lr.npz lr120.npz;$P $S/tr_roll.py $A/sw.npz sw0.npz 52;$P $S/tr_roll.py lr120.npz lr0.npz 40;$P $S/tr_run.py sr0.npz
( H $A/iw.npz Injured_Walk.npz '{"cyc":1,"order":"RL","step":6,"sm":3.5,"it":2,"shift":{"L":[0.10,0,-0.03],"R":[-0.09,0,0.02]}}'
  $P $S/tr_bridge.py a1.npz start Injured_Walk.npz ../s2/Injured_Idle.npz 0;$P $S/tr_bridge.py a2.npz stop Injured_Walk.npz ../s2/Injured_Idle.npz 0
  H a1.npz Injured_Walk_Start.npz '{"step":5,"it":5}' fine;H a2.npz Injured_Walk_Stop.npz '{"step":5,"it":5}' fine ) > a.log 2>&1 &
( H sw0.npz Scared_Walk.npz "{\"cyc\":1,$LI}";H lr0.npz Limp_Run.npz "{\"cyc\":1,$LI}";H sr0.npz Scared_Run.npz "{\"cyc\":1,$LI,\"shift\":{\"R\":[-0.03,-0.06,0.02],\"L\":[0.02,-0.05,0.02]}}"
  $P $S/tr_bridge.py b1.npz start Scared_Walk.npz $ID 0;$P $S/tr_bridge.py b2.npz stop Scared_Walk.npz $ID 0;$P $S/tr_bridge.py b3.npz start Limp_Run.npz $ID 0;$P $S/tr_bridge.py b4.npz stop Limp_Run.npz $ID 0;$P $S/tr_runss.py Scared_Run.npz .
  for k in "b1 Scared_Walk_Start" "b2 Scared_Walk_Stop" "b3 Limp_Run_Start" "b4 Limp_Run_Stop" "Scared_Run_Start Scared_Run_Start" "Scared_Run_Stop Scared_Run_Stop";do set -- $k;H $1.npz $2.npz '{"step":5,"it":5}' fine;done ) > b.log 2>&1
wait;cp $B/s2/[A-Z]*.npz .
$P $S/rs_spread.py Injured_Walk_Start.npz Injured_Walk_Stop.npz Scared_Walk_Start.npz Scared_Walk_Stop.npz Limp_Run_Start.npz Limp_Run_Stop.npz cyc:Scared_Walk.npz cyc:Injured_Walk.npz cyc:Limp_Run.npz > s.log 2>&1
cat a.log b.log s.log | cut -c1-360
