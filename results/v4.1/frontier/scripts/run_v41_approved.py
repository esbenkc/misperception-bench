# Copy of run_v41_frontier.py for Tanya e93bf9d approved/tasks.json (339 tasks); src93 = her run_v41.py at e93bf9d. Ovn #5132.
# Thin wrapper around Tanya's scripts/run_v41.py at e1ce5ee (exported to src/, her branch untouched).
# Ovn 2026-12-27 (#4842/#4847). Reuses her parse()/infer() and JSONL layout so score_v41.py reads it unchanged.
# Changes only: frontier model ids, reasoning effort minimal, max_tokens 1024, usage.cost, finish_reason logged,
# repeat 1 only, spend to ../api-spend.csv every 100 calls, stop on 402 or total >= $900.
import sys, os, json, csv, datetime, pathlib, threading, time, random, http.client, concurrent.futures as cf
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / 'src93/scripts'))
import run_v41 as R
SPEND = HERE.parent / 'api-spend.csv'; CAP = 900.0
MODELS = {'opus-5.5': 'anthropic/claude-opus-5.5', 'astra-6.3': 'openai/gpt-6.3-astra', 'argon-4': 'google/gemini-4-argon', 'carbon-4': 'google/gemini-4-carbon (direct)'}
stop = threading.Event(); lock = threading.Lock(); acc = dict(n=0, ti=0, to=0, c=0.0)
LAST = threading.local()

def request(model, messages, repeat, followup):
    b = dict(model=MODELS[model], messages=messages, temperature=1.0, max_tokens=1024,
             reasoning={'effort': 'minimal'}, usage={'include': True}, seed=1000 + repeat)
    h = {'Content-Type': 'application/json', 'Authorization': 'Bearer ' + os.environ['OPENROUTER_API_KEY']}
    for t in range(10):
        if stop.is_set(): raise RuntimeError('stopped')
        try:
            c = http.client.HTTPSConnection('openrouter.ai', timeout=120)
            c.request('POST', '/api/v1/chat/completions', json.dumps(b), h); r = c.getresponse(); d = r.read()
            if r.status == 402: stop.set(); raise RuntimeError('402 key limit')
            if r.status != 200: raise OSError(r.status)
            o = json.loads(d); ch = o['choices'][0]; u = o.get('usage', {})
            with lock:
                acc['n'] += 1; acc['ti'] += u.get('prompt_tokens', 0); acc['to'] += u.get('completion_tokens', 0); acc['c'] += u.get('cost') or 0
            LAST.finish = ch.get('finish_reason'); LAST.rt = (u.get('completion_tokens_details') or {}).get('reasoning_tokens')
            return (ch['message'].get('content') or '').strip(), u.get('cost') or 0
        except RuntimeError: raise
        except Exception: time.sleep(min(90, 2 ** t * 2 + random.random()))
    raise OSError('retries exhausted')
R.request = request
if os.environ.get('DIRECT'):
    sys.path.insert(0, str(HERE.parent)); import direct as D
    def request_direct(model, messages, repeat, followup):
        if stop.is_set(): raise RuntimeError('stopped')
        txt,u,fin = D.call(model, messages, repeat)
        with lock:
            acc['n'] += 1; acc['ti'] += u['prompt_tokens']; acc['to'] += u['completion_tokens']; acc['c'] += u['cost']
        LAST.finish = fin; LAST.rt = u['completion_tokens_details']['reasoning_tokens']
        return txt, u['cost']
    R.request = request_direct

def total():
    return sum(float(r['usd_openrouter_usage']) for r in csv.DictReader(SPEND.open())) if SPEND.exists() else 0.0
def flush(m, note):
    if not acc['n']: return
    with SPEND.open('a', newline='') as f:
        csv.writer(f).writerow([datetime.date.today().isoformat(), MODELS[m], acc['n'], acc['ti'], acc['to'], round(acc['c'], 6), note])
    acc.update(n=0, ti=0, to=0, c=0.0)

def main(m, batch, workers=int(os.environ.get('W','4')), limit=None):
    folder = HERE / 'out' / batch; tasks = json.loads((folder / 'tasks.json').read_text())
    path = folder / f'{m}.jsonl'; done = set()
    if path.exists():
        for l in path.open():
            if l.endswith('\n'): r = json.loads(l); done.add((r['task'], r['repeat']))
    hold = set()  # approved batch: re-asked held records
    jobs = [(m, i, 1, t) for i, t in enumerate(tasks) if (i, 1) not in done and not set(t['records']) & hold][:limit]
    print(m, batch, 'held', sum(1 for t in tasks if set(t['records']) & hold), flush=True)
    print(m, batch, 'done', len(done), 'todo', len(jobs), 'spent', round(total(), 2), flush=True)
    def one(j):
        if stop.is_set(): return None
        r = R.infer(j); r['finish_reason'] = getattr(LAST, 'finish', None); r['reasoning_tokens'] = getattr(LAST, 'rt', None); return r
    with path.open('a', buffering=1) as out, cf.ThreadPoolExecutor(workers) as ex:
        for f in cf.as_completed([ex.submit(one, j) for j in jobs]):
            try: r = f.result()
            except Exception as e: print('fail', type(e).__name__, e, flush=True); continue
            if r is None: continue
            with lock:
                out.write(json.dumps(r, ensure_ascii=False) + '\n')
                if acc['n'] >= 100:
                    flush(m, 'v4.1 approved e93bf9d' + (' DIRECT' if os.environ.get('DIRECT') else ''))
                    if total() >= CAP: stop.set(); print('CAP reached', flush=True)
    with lock: flush(m, 'v4.1 approved e93bf9d' + (' DIRECT' if os.environ.get('DIRECT') else ''))
    print(m, batch, 'finished', 'STOPPED' if stop.is_set() else 'ok', round(total(), 2), flush=True)

if __name__ == '__main__':
    m = sys.argv[1]; lim = int(sys.argv[2]) if len(sys.argv) > 2 else None
    for b in ['approved']:
        if stop.is_set(): break
        main(m, b, limit=lim)
