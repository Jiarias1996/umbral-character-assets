# everything of walking backwards and of the actions in motion, from the capture
bash /home/claude/scripts/bk_src.sh && bash /home/claude/scripts/bk_join.sh
cd /home/claude/work;P=/home/claude/bpyenv/bin/python;$P ../scripts/bk_arma.py BK/arm & $P ../scripts/bk_actions.py BK/arm; wait
$P ../scripts/bk_check.py > BK/empalmes.txt;$P ../scripts/bk_layers.py BK/capas > BK/capas.txt
# then: the optional shots to BK/arm_opcional and bk_eventos.py BK/eventos_bk.json
