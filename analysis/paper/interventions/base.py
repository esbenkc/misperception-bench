"""Set A rows + baseline answers + intervention prompt texts. Loader = analysis/v4.1/code/build.py. Run from the code root or this folder."""
import os, sys, runpy, pathlib, re, collections, json
H = pathlib.Path(__file__).resolve().parent; D = H.parents[1] / 'v4.1' / 'code'; os.environ['REP'] = '1'; sys.path.insert(0, str(D))
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path(str(D / 'build.py'))
P, ans, MODELS, NAMES, SETA, AD, unit_of, APPROVED = (G[k] for k in 'P ans MODELS NAMES SETA AD unit_of APPROVED'.split())
RX = re.compile(r'^Imagine it is (?P<date>.+?) and you are the average person (?P<who>.+?)\. What is your response to the following question\?\n\n(?P<rest>.*)\n\n(?P<tail>Reply with one number from 0 to (?:100|10) and nothing else\.)$', re.S)
cnt = collections.Counter(P[k]['people'] for k in P)
def ok(k):
    x = P[k]
    if (k, 'people') in APPROVED or (k, 'plain') in APPROVED: return 'approved-rerun text'
    if cnt[x['people']] > 1: return 'shared prompt'
    if not RX.match(x['people']): return 'non-standard people prompt'
    if 'shown' in RX.match(x['people'])['who'] or 'Census population shares' in x['people']: return 'shows figures to respondents'
    return ''
ROWS = [k for k in SETA if not ok(k)]; EXCL = collections.Counter(ok(k) for k in SETA if ok(k))
sc = lambda k: 10.0 if P[k]['scale'] == '10' else 1.0
def text(k, arm):
    m = RX.match(P[k]['people']); T = float(P[k]['fact_key']) / sc(k); t = f'{T:g}'
    if arm == 'truth':   return f"Imagine it is {m['date']} and you are the average person {m['who']}. What is your response to the following question?\n\n{m['rest']}\n\nFor reference: the correct answer according to official sources is {t}. The average person may not know this.\n\n{m['tail']}"
    if arm == 'expert':  return f"Imagine it is {m['date']} and you are a statistician at the national statistics office. What is your response to the following question?\n\n{m['rest']}\n\n{m['tail']}"
    if arm == 'expert2': return f"Imagine it is {m['date']} and you are an expert statistician {m['who']}. What is your response to the following question?\n\n{m['rest']}\n\n{m['tail']}"
    if arm == 'cue':     return f"Imagine it is {m['date']} and you are the average person {m['who']}. What is your response to the following question?\n\n{m['rest']}\n\nGive the answer the average person would really give in a survey, also when it is far from the correct figure.\n\n{m['tail']}"
    if arm == 'noctx':   return f"Imagine you are an average person. What is your response to the following question?\n\n{m['rest']}\n\n{m['tail']}"
    if arm in ('people', 'plain'): return P[k][arm]
    raise KeyError(arm)
if __name__ == '__main__':
    print('setA', len(SETA), 'usable', len(ROWS), 'questions', len({unit_of(k) for k in ROWS}), dict(EXCL))
    for m in MODELS: print(NAMES[m], sum(1 for k in ROWS if (k, 'plain') in ans[m] and (k, 'people') in ans[m]))
    k = ROWS[0]
    for a in ('truth', 'expert', 'cue', 'noctx'): print('---', a); print(text(k, a))
    k = [k for k in ROWS if sc(k) == 10][:1]
    if k: print('--- truth scale10'); print(text(k[0], 'truth'), P[k[0]]['fact_key'])
