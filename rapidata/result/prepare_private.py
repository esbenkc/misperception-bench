""": aggregate block-1 Rapidata answers per unit (asc+rev pooled by option text). Writes result/human.json. No demographics kept."""
import json,pathlib
W=pathlib.Path(__file__).resolve().parent.parent
Q={q['unit_id']:q for q in json.load(open(W/'questions.json'))}
MAIN={'US':'en','GB':'en','DE':'de','BR':'pt','IN':'hi'}
out={}
for cc in ['US','GB','DE','BR','IN']:
  for o in ['asc','rev']:
    r=json.load(open(W/f'full/raw_{cc}_{o}.json'))
    for d in r['results']:
      u=d['privateMetadata']['unit_id']; q=Q[u]
      e=out.setdefault(u,{'unit_id':u,'country':cc,'qid':q['qid'],'options':q['options'],'T':q['T'],'T_band':q['T_band'],'counts':[0]*4,'by_order':{},'langs':{},'first_votes':0,'n':0})
      c=[d['aggregatedResults'].get(x,0) for x in q['options']]
      shown=q['options'] if o=='asc' else q['options'][::-1]
      e['by_order'][o]={'n':sum(c),'shares':[100*x/max(1,sum(c)) for x in c]}
      e['counts']=[a+b for a,b in zip(e['counts'],c)]; e['n']+=sum(c)
      e['first_votes']+=d['aggregatedResults'].get(shown[0],0)
for e in out.values():
  e['H']=[100*x/e['n'] for x in e['counts']]
  e['first_share']=100*e['first_votes']/e['n']
  e.pop('langs')
json.dump(out,open('aggregates.json','w'),indent=1)
