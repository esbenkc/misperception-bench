#!/bin/zsh
# Doc numbers on v4.1 with all models in results/v4.1/frontier. Mixed model per cell first, then repeats 2-5, then repeat 1 + tables + figure.
set -e; cd "$(dirname "$0")/../code" && uv run -q --with pandas,statsmodels python cells.py >/dev/null
cd ../code && for r in 2 3 4 5; do REP=$r python3 build.py | tail -1; done
cd ../acl-draft && uv run -q --with matplotlib python acl41.py
