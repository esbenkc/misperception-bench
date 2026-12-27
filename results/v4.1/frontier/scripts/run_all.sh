#!/bin/zsh
# one rep per model in parallel (separate providers); further reps only after Esben raises the key limit
cd ${0:A:h}
for m in opus-5.5 astra-6.3 argon-4; do
  ( for rep in ${=REPS:-0}; do /usr/bin/python3 run_frontier.py $m $rep; done ) >> run-$m.log 2>&1 &
done
wait
