# Full v4 run for the 3 frontier models, one rep at a time, resume-safe. Ovn 2026-12-27 (#4531/#4541/#4548).
# Logs spend from OpenRouter usage.cost to ../api-spend.csv every 250 calls. Stops on 402 (key limit) or total >= $900.
import time,sys,os,json,csv,datetime,pathlib,threading,concurrent.futures as cf
P=pathlib.Path.home()/'odin-context/kontor/agents/odin/work/predict2642';OUT=pathlib.Path(__file__).resolve().parent
SPEND=OUT.parent/'api-spend.csv'
os.chdir(P);sys.path.insert(0,str(P))
sys.path.insert(0,str(OUT.parent));import direct as D
from prepare import tasks,score
import urllib.error
MODELS={'opus-5.5':'anthropic/claude-opus-5.5','astra-6.3':'openai/gpt-6.3-astra','argon-4':'google/gemini-4-argon', 'carbon-4': 'google/gemini-4-carbon (direct)'}
m=sys.argv[1];rep=int(sys.argv[2]);CAP=900.0
lock=threading.Lock();stop=threading.Event()
fp=OUT/f'{m}.rep{rep}.jsonl'; MAIN=OUT/f'{m}.jsonl'
done=set()
for _p in (MAIN,fp):
 if _p.exists():
  for l in _p.open():
    if l.endswith('\n'):
      x=json.loads(l)
      if 'usage' in x:done.add(x['custom_id'])
SKIP=set(json.load((OUT/'skip-reps1-4.json').open())['ids']) if rep>=1 else set()  # #4881
todo=[j for j in tasks() if f"{m}:{j['id']}:{rep}" not in done and j['id'] not in SKIP]
def total():
  if not SPEND.exists():return 0.0
  return sum(float(r['usd_openrouter_usage']) for r in csv.DictReader(SPEND.open()))
acc=dict(n=0,ti=0,to=0,c=0.0)
def flush(note):
  if not acc['n']:return
  with SPEND.open('a',newline='') as f:
    csv.writer(f).writerow([datetime.date.today().isoformat(),MODELS[m],acc['n'],acc['ti'],acc['to'],round(acc['c'],6),note])
  acc.update(n=0,ti=0,to=0,c=0.0)
def one(j):
  if stop.is_set():return
  cid=f"{m}:{j['id']}:{rep}"
  b=dict(model=MODELS[m],messages=[dict(role='user',content=j['prompt'])],max_tokens=1024,reasoning={'effort':'minimal'},usage={'include':True},seed=1000+rep)
  if 'gemini' in MODELS[m]:b['temperature']=1.0
  for t in range(10):
    if stop.is_set():return
    try:
      c,u,_f=D.call(m,b['messages'],rep);break
    except urllib.error.HTTPError as e:
      if e.code==402:stop.set();print('402 key limit',flush=True);return
      time.sleep(min(30,2**t)*(0.5+__import__('random').random()))
    except Exception:time.sleep(min(30,2**t)*(0.5+__import__('random').random()))
  else:return
  with lock:
    with fp.open('a') as f:f.write(json.dumps(dict(custom_id=cid,answer=c,score=score(j,c),usage=u))+'\n')
    acc['n']+=1;acc['ti']+=u['prompt_tokens'];acc['to']+=u['completion_tokens'];acc['c']+=u['cost']
    if acc['n']>=250:
      flush(f'full run rep {rep} DIRECT')
      if total()>=CAP:stop.set();print('CAP reached',flush=True)
print(m,'rep',rep,'todo',len(todo),'spent so far',round(total(),2),flush=True)
with cf.ThreadPoolExecutor(int(os.environ.get('W','64'))) as ex:list(ex.map(one,todo))
with lock:flush(f'full run rep {rep} DIRECT')
print(m,'rep',rep,'finished; stop' if stop.is_set() else 'finished',round(total(),2),flush=True)
