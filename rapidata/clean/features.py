""" : per-answer and per-person features from raw Rapidata files. Stays on the mini (has userId)."""
import json, glob, os, collections
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAIN={'US':'en','GB':'en','DE':'de','BR':'pt','IN':'en'}  # IN: English, per memory (99% en)
def rows():
    for f in sorted(glob.glob(W+'/full/raw_*_*.json'))+sorted(glob.glob(W+'/block2/raw_*_*_[AB].json')):
        b='b1' if '/full/' in f else 'b2'
        parts=os.path.basename(f)[4:-5].split('_'); cc=parts[0]; order=parts[1]; side=parts[2] if b=='b2' else ''
        d=json.load(open(f))
        for it in d['results']:
            opts=list(it['aggregatedResults'])
            for a in it['detailedResults']:
                u=a['userDetails']
                yield dict(block=b,side=side,job_cc=cc,order=order,unit=it['privateMetadata']['unit_id'],
                    nopt=len(opts),pos=opts.index(a['selectedCategory']),choice=a['selectedCategory'],
                    uid=u['userId'],country=u.get('country'),lang=u.get('language'),
                    score=(u.get('userScores') or {}).get('global'),)
def people(R):
    P=collections.defaultdict(lambda:dict(n=0,job_ccs=set(),countries=set(),langs=set(),scores=[],first=0,last=0,units=collections.Counter(),blocks=set()))
    for r in R:
        p=P[r['uid']]; p['n']+=1; p['job_ccs'].add(r['job_cc']); p['countries'].add(r['country']); p['langs'].add(r['lang'])
        if r['score'] is not None: p['scores'].append(r['score'])
        p['first']+=r['pos']==0; p['last']+=r['pos']==r['nopt']-1; p['units'][r['unit']]+=1; p['blocks'].add(r['block'])
    return P
