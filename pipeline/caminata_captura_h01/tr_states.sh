#!/bin/bash
# standing states: compose on Idle's feet, hands on the body, exact joins.   tr_states.sh
export OMP_NUM_THREADS=1;P=/home/claude/bpyenv/bin/python;S=/home/claude/scripts;B=/home/claude/work/TR;cd $B/src;$P $S/tr_stand.py ../st > st.log;O=$B/s2;mkdir -p $O;cd $B/st
H(){ $P $S/tr_hands.py $1.npz $O/$1.npz "$2"; }
( H Scared_Idle '{"cyc":1,"order":"RLr","step":6,"gmax":56,"shift":{"R":[-0.035,0,0.0,175,290,40]}}' > $O/a.log
  H Scared_Exit '{"order":"RLr","step":6,"gmax":56,"free":[1,0],"end_ease":30,"shift":{"R":[-0.035,0,0.0,-90,50,30]}}' >> $O/a.log
  H Scared_Enter '{"order":"RLr","step":6,"gmax":56,"free":[0,1],"end_ease":34}' >> $O/a.log
  $P $S/tr_pin.py $O/Scared_Exit.npz 0 $O/Scared_Idle.npz $($P -c "import numpy as np;print(int(np.load('Scared_Exit.npz')['sale_de']))") 30 >> $O/a.log
  $P $S/tr_pin.py $O/Scared_Enter.npz -1 $O/Scared_Idle.npz 0 30 >> $O/a.log ) &
C='"order":"RL","step":6,"surf":"head","near":[0.03,0.07],"pct":96,"off":0.003,"gmax":32,"it":6,"bias":[0,-1.2,0.2]'
H Cower_Idle "{\"cyc\":1,$C}" > $O/b.log;H Cower_Enter "{\"free\":[0,1],\"end_ease\":30,$C}" >> $O/b.log;H Cower_Exit "{\"free\":[1,0],\"end_ease\":30,$C}" >> $O/b.log
$P $S/tr_pin.py $O/Cower_Exit.npz 0 $O/Cower_Idle.npz $($P -c "import numpy as np;print(int(np.load('Cower_Exit.npz')['sale_de']))") 24 >> $O/b.log;$P $S/tr_pin.py $O/Cower_Enter.npz -1 $O/Cower_Idle.npz 0 24 >> $O/b.log
H Injured_Idle '{"cyc":1,"order":"RL","step":6,"shift":{"L":[0.10,0,-0.03],"R":[-0.05,0,0]}}' >> $O/b.log
wait
for k in Cower_Exit Scared_Exit Scared_Enter Cower_Enter;do cp $O/$k.npz $O/_$k.npz;$P $S/tr_hands.py $O/_$k.npz $O/$k.npz '{"step":4,"it":7,"end_ease":24}' fine >> $O/b.log;done
H Idle_Look_Around '{"order":"RL","step":6,"near":[0.0,0.012],"gmax":52,"end_ease":24}' >> $O/b.log
cp Idle_Alert_B.npz $O/Idle_Alert.npz;cat $O/a.log $O/b.log | cut -c1-330
