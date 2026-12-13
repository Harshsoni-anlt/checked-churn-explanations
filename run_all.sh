#!/usr/bin/env bash
# The full run (PROTOCOL.md §11), in priority order, so a stop at the deadline loses the least important part first.
# Usage: nohup bash run_all.sh HH:MM > results/run_all.log 2>&1 &
#   HH:MM is today's deadline (or give YYYY-MM-DDTHH:MM); each call checks it, AC and $PAUSE_IF_RUNNING.
# A stop in any condition (deadline, AC, another job, 5 call errors in a row) ends the whole run: rerun to resume.
set -uo pipefail
cd "$(dirname "$0")"
UNTIL="${1:?deadline HH:MM or YYYY-MM-DDTHH:MM}"
# the full date is fixed once here, so a condition that starts after the deadline stops instead of taking tomorrow's
case "$UNTIL" in *T*) ;; *) UNTIL="$(date +%F)T$UNTIL" ;; esac
echo "$(date '+%F %T') deadline $UNTIL"
caffeinate -i -w $$ &                        # awake across the gaps between conditions too (keep the lid open)
PY=".venv/bin/python -I"
for cond in true flip regen stability; do
  for m in qwen3:4b-instruct lfm3:1.7b-qad-q4_0; do
    echo "$(date '+%F %T') start $m $cond"
    nice -n 10 $PY explain.py run "$m" "$cond" --until "$UNTIL" || { echo "$(date '+%F %T') stopped at $m $cond"; exit 1; }
  done
done
echo "$(date '+%F %T') all conditions done"
