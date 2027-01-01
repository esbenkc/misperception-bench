set -eu
cd "$(dirname "$0")"
for file in stance memory newset year cut; do
    python3 "$file.py"
done
