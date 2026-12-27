#!/bin/zsh
# Ovn #5589: Gemini 4 Carbon direct (Google API), model no. 12. Approved 339 + v4.1 delta, and v4 reps 0-4, all in parallel. Resume-safe. Stops at $900 total.
cd ${0:A:h}
( cd v41 && DIRECT=1 W=16 /usr/bin/python3 run_v41_approved.py carbon-4 && W=16 /usr/bin/python3 run_v41_direct.py carbon-4 ) > v41/direct-carbon-4.log 2>&1 &
for r in 0 1 2 3 4; do ( cd v5 && W=16 /usr/bin/python3 run_frontier_direct.py carbon-4 $r > direct-carbon-4-rep$r.log 2>&1 ) & done
wait
