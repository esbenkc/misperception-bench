set -e
cd "$(dirname "$0")"
python3 all.py noalloc
python3 all.py
python3 zero.py
python3 write.py
python3 rev.py
python3 swap.py
