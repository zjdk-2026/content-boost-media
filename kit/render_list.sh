cd /home/claude
run(){ g=$1; n=$(python3 -c "import json;print(json.load(open('$g/plan.json'))['name'])"); (cd $g && python3 /home/claude/kit/render.py $n.json > render.log 2>&1); echo "done $g $(grep -c rendered $g/render.log)" >> kit/render_b45.log; }
A="$1"; B="$2"
(for g in $A; do run $g; done) &
(for g in $B; do run $g; done) &
wait; echo BATCHDONE >> kit/render_b45.log
