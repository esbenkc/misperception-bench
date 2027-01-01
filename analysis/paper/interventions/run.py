"""Intervention runner (record of how out/ was made; calls paid model APIs, needs keys in the environment). usage: run.py MODEL ARM [limit]. Stops at a $900 spend cap."""
import sys, os, json, csv, datetime, pathlib, threading, time, random, http.client, concurrent.futures as cf
HERE = pathlib.Path(__file__).resolve().parent; W = HERE.parents[2]
sys.path.insert(0, str(W / 'scripts')); sys.path.insert(0, str(W / 'results/v4.1/frontier/scripts')); sys.path.insert(0, str(HERE))
import run_v41 as R, direct as D, base as B
SPEND = HERE / 'api-spend.csv'; CAP = 900.0
OR = {'argon-4': 'google/gemini-4-argon', **R.REMOTE}
lock = threading.Lock(); acc = dict(n=0, ti=0, to=0, c=0.0); stop = threading.Event(); EFF = 'low'
def or_call(model, messages, repeat, followup):
    b = dict(model=OR[model], messages=messages, temperature=1.0, usage={'include': True})
    if model == 'argon-4': b.update(max_tokens=1024 if EFF == 'low' else 8192, reasoning={'effort': 'minimal' if EFF == 'low' else 'high'}, seed=1000 + repeat)
    else: b.update(max_tokens=1024 if followup or 'gpt' in model or 'glm' in model else 128, reasoning={'enabled': False} if 'deepseek' in model else {'effort': 'low'})
    h = {'Content-Type': 'application/json', 'Authorization': 'Bearer ' + os.environ['OPENROUTER_API_KEY']}
    for t in range(10):
        if stop.is_set(): raise RuntimeError('stopped')
        try:
            c = http.client.HTTPSConnection('openrouter.ai', timeout=180); c.request('POST', '/api/v1/chat/completions', json.dumps(b), h); r = c.getresponse(); d = r.read()
            if r.status == 402: stop.set(); raise RuntimeError('402 key limit')
            if r.status != 200: raise OSError(r.status)
            o = json.loads(d); u = o.get('usage', {}); ch = o['choices'][0]
            return (ch['message'].get('content') or '').strip(), u.get('prompt_tokens', 0), u.get('completion_tokens', 0), u.get('cost') or 0
        except RuntimeError: raise
        except Exception: time.sleep(min(90, 2 ** t * 2 + random.random()))
    raise OSError('retries exhausted')
def high_call(m, messages, repeat):
    for t in range(8):
        try:
            if m == 'opus-5.5':
                s, d = D._post('api.anthropic.com', '/v1/messages', dict(model='claude-opus-5-5', max_tokens=8192, output_config={'effort': 'high'}, messages=messages), {'x-api-key': os.environ['ANTHROPIC_API_KEY'], 'anthropic-version': '2023-06-01'})
                if s != 200: raise OSError(s, d[:200])
                o = json.loads(d); u = o['usage']; return ''.join(b.get('text', '') for b in o['content'] if b.get('type') == 'text').strip(), u['input_tokens'], u['output_tokens']
            if m == 'carbon-4':
                s, d = D._post('generativelanguage.googleapis.com', '/v1beta/models/gemini-4-carbon:generateContent', dict(contents=[dict(role='user' if x['role'] == 'user' else 'model', parts=[dict(text=x['content'])]) for x in messages], generationConfig=dict(temperature=1.0, maxOutputTokens=8192, seed=1000 + repeat, thinkingConfig={'thinkingLevel': 'high'})), {'x-goog-api-key': os.environ['GEMINI_API_KEY']})
                if s != 200: raise OSError(s, d[:200])
                o = json.loads(d); u = o['usageMetadata']; ch = o['candidates'][0]
                return ''.join(q.get('text', '') for q in (ch.get('content') or {}).get('parts', []) if not q.get('thought')).strip(), u['promptTokenCount'], u.get('candidatesTokenCount', 0) + u.get('thoughtsTokenCount', 0)
            s, d = D._post('api.openai.com', '/v1/chat/completions', dict(model='gpt-6.3-astra', max_completion_tokens=8192, reasoning_effort='high', seed=1000 + repeat, messages=messages), {'Authorization': 'Bearer ' + os.environ['OPENAI_API_KEY']})
            if s != 200: raise OSError(s, d[:200])
            o = json.loads(d); u = o['usage']; return (o['choices'][0]['message'].get('content') or '').strip(), u['prompt_tokens'], u['completion_tokens']
        except Exception as e: last = e; time.sleep(min(30, 2 ** t) * (0.5 + random.random()))
    raise OSError('retries exhausted', last)
def request(model, messages, repeat, followup):
    if stop.is_set(): raise RuntimeError('stopped')
    if model in OR: txt, ti, to, c = or_call(model, messages, repeat, followup)
    elif EFF == 'high': txt, ti, to = high_call(model, messages, repeat); pi, po = D.PRICE[model]; c = ti * pi + to * po
    else: txt, u, _ = D.call(model, messages, repeat); ti, to, c = u['prompt_tokens'], u['completion_tokens'], u['cost']
    with lock: acc['n'] += 1; acc['ti'] += ti; acc['to'] += to; acc['c'] += c
    return txt, c
R.request = request
def total(): return 0.0 if not SPEND.exists() else sum(float(r['usd_openrouter_usage']) for r in csv.DictReader(SPEND.open()))
def flush(m, note):
    if not acc['n']: return
    with SPEND.open('a', newline='') as f: csv.writer(f).writerow([datetime.date.today().isoformat(), OR.get(m, m + ' (direct)'), acc['n'], acc['ti'], acc['to'], round(acc['c'], 6), note])
    acc.update(n=0, ti=0, to=0, c=0.0)
def main(m, arm, limit=None):
    global EFF
    rows = B.ROWS
    if arm.startswith('reason'):
        EFF = 'high'; rr = random.Random(8083); by = {}
        for k in rows: by.setdefault(B.unit_of(k), []).append(k)
        rows = [k for u in sorted(by) for k in rr.sample(by[u], min(3, len(by[u])))]
        base_arm = arm.split('-')[1]   # reason-plain / reason-people
    else: base_arm = arm
    path = HERE / 'out' / f'{m}.{arm}.jsonl'; path.parent.mkdir(exist_ok=True); done = set()
    if path.exists(): done = {json.loads(l)['record'] for l in path.open() if l.endswith('\n')}
    jobs = [k for k in rows if k not in done][:limit]
    print(m, arm, 'done', len(done), 'todo', len(jobs), 'spent', round(total(), 2), flush=True)
    def one(k):
        if stop.is_set(): return None
        r = R.infer((m, k, 1, dict(records=[k], text=B.text(k, base_arm)))); r['record'] = k; return r
    note = f'interv8083 {arm}'
    with path.open('a', buffering=1) as out, cf.ThreadPoolExecutor(int(os.environ.get('W', 4 if m == 'argon-4' else 16))) as ex:
        for f in cf.as_completed([ex.submit(one, k) for k in jobs]):
            try: r = f.result()
            except Exception as e: print('fail', type(e).__name__, str(e)[:200], flush=True); continue
            if r is None: continue
            with lock:
                out.write(json.dumps(r, ensure_ascii=False) + '\n')
                if acc['n'] >= 100:
                    flush(m, note)
                    if total() >= CAP: stop.set(); print('CAP reached', flush=True)
    with lock: flush(m, note)
    print(m, arm, 'finished', 'STOPPED' if stop.is_set() else 'ok', round(total(), 2), flush=True)
if __name__ == '__main__': main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else None)
