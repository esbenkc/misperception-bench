#!/bin/sh
# Rebuilds every file in this folder. Run from analysis/v4.1/gap-slope.
set -e
python3 gapslope.py raw
python3 gapslope.py adj
for r in 1 2 3 4 5; do python3 gapslope.py reps $r; python3 gapslope.py sub $r; done
python3 gapslope.py qtype
python3 gapslope.py q37
python3 gapslope.py tables
