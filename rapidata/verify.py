"""Offline replay from aggregate inputs. Requires Python 3 and NumPy."""
from pathlib import Path
import json, math, os, shutil, subprocess, sys, tempfile

root = Path(__file__).resolve().parent
def load(path):
    return json.loads(path.read_text())

def compare(a,b,key):
    if isinstance(a,dict):
        assert a.keys()==b.keys(),key
        for t in a: compare(a[t],b[t],key+'/'+str(t))
    elif isinstance(a,list):
        assert len(a)==len(b),key
        for i,(x,y) in enumerate(zip(a,b)):compare(x,y,key+'/'+str(i))
    elif isinstance(a,float):
        assert math.isclose(a,b,abs_tol=1e-9),key
    else:
        assert a==b,key

if not __debug__: raise RuntimeError('Enable assertions')
for folder,n in load(root/'counts.json').items():
    keys=set()
    for f in (root/folder).glob('*.jsonl'):
        for line in f.read_text().splitlines():
            row=json.loads(line)
            key=f.name,row['id'],row.get('rep',1)
            assert key not in keys,key
            keys.add(key)
    assert len(keys)==n,folder
    print(folder,n,flush=True)

with tempfile.TemporaryDirectory() as tmp:
    work=Path(tmp)/'replay'
    shutil.copytree(root,work)
    def run(folder,script,file,output=None):
        target=work/folder/(output or file)
        if target.exists():target.unlink()
        subprocess.run([sys.executable,script],cwd=work/folder,check=True,
                       env=dict(os.environ,SET='all',MINCOV='0.95',PYTHONHASHSEED='0'),stdout=subprocess.DEVNULL)
        compare(load(root/folder/file),load(target),file)
        print(file,'OK',flush=True)
    run('numfull','analyze.py','results_cut.json','recomputed.json')
    for stem in ('paired_cc_all47','paired_cc'):
        run('numfull',stem+'.py',stem+'.json','recomputed_'+stem+'.json')
    run('result','score.py','results_all.json')
    run('block2','models.py','models_all.json')
    run('models/p3','score_p3.py','results_p3.json')
