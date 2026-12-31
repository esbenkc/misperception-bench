# Loads v4.1 answers exactly as analysis/v4.1/code/build.py does (its loading part only, no outputs written).
import pathlib, sys, os
D = pathlib.Path(__file__).resolve().parents[2] / 'v4.1/code'
src = (D / 'build.py').read_text()
head = src.split("# ---------- universe for the woke tab")[0]
sys.path.insert(0, str(D))
ns = {'__file__': str(D / 'build.py'), '__name__': 'load41'}
os.environ.setdefault('REP', '1')
exec(compile(head, 'build_head', 'exec'), ns)
