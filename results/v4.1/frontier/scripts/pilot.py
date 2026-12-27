# Pilot: 200 random v4 jobs x 1 rep per frontier model, lowest reasoning effort. Ovn 2026-12-27 (#4531/#4541/#4548).
import time,sys,os,json,random,csv,datetime,pathlib,concurrent.futures as cf
P=pathlib.Path.home()/'odin-context/kontor/agents/odin/work/predict2642';OUT=pathlib.Path(__file__).resolve().parent
os.chdir(P);sys.path.insert(0,str(P))
from api import call
from prepare import tasks,score
jobs=list(tasks());random.seed(4531);S=random.sample(jobs,200)
MODELS={'opus-5.5':'anthropic/claude-opus-5.5','astra-6.3':'openai/gpt-6.3-astra','argon-4':'google/gemini-4-argon'}
EFF=sys.argv[1] if len(sys.argv)>1 else 'minimal'
def one(m,j):
  b=dict(model=MODELS[m],messages=[dict(role='user',content=j['prompt'])],max_tokens=1024,reasoning={'effort':EFF},usage={'include':True},seed=1000)
  if 'gemini' in MODELS[m]:b['temperature']=1.0
  for t in range(8):
    try:
      d=call(b);c=(d['choices'][0]['message'].get('content') or '').strip();u=d['usage']
      return dict(custom_id=f"{m}:{j['id']}:0",answer=c,score=score(j,c),usage=u)
    except Exception as e:
      err=str(e);time.sleep(min(60,2**t*2))
  return dict(custom_id=f"{m}:{j['id']}:0",error=err)
spend=pathlib.Path.home()/'odin-context/kontor/agents/ovn/work/api-spend.csv'
new=not spend.exists()
for m in (sys.argv[2:] or MODELS):
  fp=OUT/f'pilot-{m}-{EFF}.jsonl';old=[json.loads(l) for l in fp.open()] if fp.exists() else []
  done={r['custom_id']:r for r in old if 'usage' in r}
  todo=[j for j in S if f"{m}:{j['id']}:0" not in done]
  with cf.ThreadPoolExecutor(4) as ex:res=list(ex.map(lambda j:one(m,j),todo))
  allr=list(done.values())+res
  fp.write_text(''.join(json.dumps(r)+'\n' for r in allr))
  print(m,'all ok',sum('usage' in r for r in allr),'errors',sum('error' in r for r in allr),flush=True)
  ok=[r for r in res if 'usage' in r]
  ti=sum(r['usage']['prompt_tokens'] for r in ok);to=sum(r['usage']['completion_tokens'] for r in ok);cost=sum(r['usage']['cost'] for r in ok)
  rt=sum((r['usage'].get('completion_tokens_details') or {}).get('reasoning_tokens',0) or 0 for r in ok)
  valid=sum(r['score'] is not None for r in ok)
  print(m,EFF,'ok',len(ok),'valid',valid,'tin',ti,'tout',to,'reason',rt,'cost',round(cost,4),'per_call',round(cost/max(1,len(ok)),5),flush=True)
  with spend.open('a',newline='') as f:
    w=csv.writer(f)
    if new:w.writerow(['date','model','calls','tokens_in','tokens_out','usd_openrouter_usage','note']);new=False
    w.writerow([datetime.date.today().isoformat(),MODELS[m],len(ok),ti,to,round(cost,6),f'pilot 200 v4 jobs, reasoning {EFF}'])
