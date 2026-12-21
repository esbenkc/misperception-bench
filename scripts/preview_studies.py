"""Render a standalone inventory. Use --live to watch data/studies.csv on localhost."""
import argparse
import csv
from hashlib import sha256
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import io
import json
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / 'data'
CSV = DATA / 'studies.csv'
HTML = DATA / 'index.html'

PAGE = """<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Survey inventory · Lost in Average</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f6f7f4;color:#183439;font:15px/1.5 system-ui,sans-serif}
main{max-width:1530px;margin:auto;padding:32px 4vw}header,nav{display:flex;align-items:center;gap:12px;flex-wrap:wrap}
header{justify-content:space-between;border-bottom:1px solid #cad7d3;padding-bottom:16px}
header strong{letter-spacing:.14em;font-size:12px}#status{color:#08735f;font-size:13px}
h1{font-size:clamp(25px,3vw,40px);letter-spacing:-.04em;margin:28px 0 0;line-height:1.2}
p{color:#4e686c;margin:8px 0 22px}a{color:#006958}
nav{margin:18px 0 12px}input{font:inherit;padding:10px;border:1px solid #cad7d3;border-radius:6px;flex:1}a{color:#006958}
.frame{overflow:auto;border:1px solid #d6dfdb;border-radius:10px;background:white}
table{border-collapse:collapse;width:100%;font-size:14px}
td,th{padding:14px 12px;text-align:left;border-bottom:1px solid #e2e9e6;vertical-align:top}
th{background:#193e40;color:white;font-size:12px}td:first-child{min-width:145px;font-weight:650}
td:nth-child(5),td:nth-child(6){min-width:190px}td:last-child{min-width:210px}small{display:block;color:#526d6a;margin:6px 0;font-weight:400}
tbody tr:hover{background:#f3f8f7}mark{background:#def3e9;color:#155b48;border-radius:5px;padding:3px 7px}
[hidden]{display:none!important}
#body tr[data-link]{cursor:pointer}
#body tr[data-link]:hover{background:#e6f4ed}
#back{display:inline-block;margin-top:22px}
#detail h1{margin-top:8px;font-size:clamp(23px,3vw,32px)}
#detail .frame{max-height:65vh}
#detail table{border-collapse:separate;border-spacing:0;min-width:1030px}
#detail th{position:sticky;top:0;z-index:1}
#detail td{min-width:0;font-variant-numeric:tabular-nums}
#detail td:first-child{width:31%;font-weight:500}
#detail td:nth-child(2),#detail td:nth-child(3),#detail td:nth-child(5){width:12%;font-weight:650;font-size:16px}
#detail td:nth-child(3),#detail th:nth-child(3),#detail td:nth-child(5),#detail th:nth-child(5){border-left:1px solid #d6dfdb}
#detail td:nth-child(2){background:#eef6f1}
#detail th small{color:#cef2e5;font-weight:500}#detail td small{font-size:12px}
#detail summary{color:#526d6a;cursor:pointer;font-size:12px;margin-top:5px}
#detail select{background:white;border:1px solid #c4d2d0;border-radius:7px;padding:10px;font:inherit}
#detail input{min-width:150px}
#detail td a{font-weight:550}
#detail .source-type{display:block;width:fit-content;background:#e4f1ec;color:#145844;border-radius:4px;font-weight:550;padding:3px 7px;margin:6px 0}
#detail .source-type[data-kind="Survey estimate"]{background:#ebeffa;color:#344e83}
#detail .source-type[data-kind="YouGov chart only"]{background:#fdf0d9;color:#825310}
</style>
<main><header><strong>LOST IN AVERAGE &nbsp; / &nbsp; SURVEY INVENTORY</strong><span id="status">Saved snapshot</span></header>
<section id="inventory"><h1>Studies</h1>
<nav><input type="search" id="search" aria-label="Search studies" placeholder="Search studies or sources">
<span id="count"></span><a href="studies.csv" download>Download CSV ↓</a></nav>
<div class="frame"><table><thead><tr><th>Study</th><th>Unique questions</th><th>Countries / states</th><th>Survey year</th><th>One-line description</th><th>Example question</th><th>Question type</th><th>Ground truth data type</th><th>Output data type</th><th>Human ground truth metric</th><th>Sources</th></tr></thead><tbody id="body"></tbody></table></div>
<p>Select a study to compare average human responses with factual references for each question.</p></section>
<section id="detail" hidden>
<a id="back" href="#studies">← All studies</a>
<h1 id="studyTitle"></h1><p id="studyInfo"></p>
<nav><input type="search" id="find" aria-label="Search questions or sources" placeholder="Search questions or sources">
<select id="filter" aria-label="Latest reference"><option value="">All questions</option><option value="direct">Direct latest match</option><option value="approximate">Approximate latest match</option><option value="unresolved">Missing latest</option><option value="fixed event">Fixed event</option></select>
<span id="shown"></span><a id="download" download>Question CSV ↓</a></nav>
<div class="frame" id="questionFrame"><table><thead><tr><th>Human question</th><th>Average human response<small>Public-guess ground truth</small></th><th>Latest factual ground truth</th><th>Latest source</th><th>Factual ground truth closest to study</th><th>Study-period source</th><th>Ground truth refreshable?</th></tr></thead>
<tbody id="questions"></tbody></table></div>
<p id="caption"></p></section></main>
<script>
let rows=__ROWS__,version="__HASH__";
const layout="__LAYOUT__";
const el=id=>document.getElementById(id);
const add=(parent,tag,text)=>{const c=document.createElement(tag);c.textContent=text;parent.append(c);return c};
function fullQuestion(text){
 return text.replace('American adults... ', 'American adults ');
}
function publisher(url){
 if(!url)return '';
 const host=new URL(url).hostname;
 const labels={'www2.census.gov':'Census Bureau · ACS','www.census.gov':'Census Bureau','news.gallup.com':'Gallup','www.pewresearch.org':'Pew Research Center','docs.cdn.yougov.com':'YouGov','today.yougov.com':'YouGov chart','www.bls.gov':'Bureau of Labor Statistics','www.airlines.org':'A4A / Ipsos','www.fhwa.dot.gov':'FHWA','www.cdc.gov':'CDC','data.cdc.gov':'CDC'};
 return labels[host]||host;
}
function reference(tr,item,period){
 const value=tr.insertCell(),source=tr.insertCell(),pct=item[period+'_pct'],url=item[period+'_source'];
 const fixed=period==='latest'&&item.latest_status==='fixed event';
 value.textContent=pct?pct+'%':'Unavailable';
 if(pct){
  const match=item[period+'_match'];
  const tag=fixed?'Fixed event':match==='unknown'?'Publication year':match==='approximate'?'Approximate':'';
  add(value,'small',[item[period+'_year'],tag].filter(Boolean).join(' · '));
 }
 if(url.startsWith('https://')){
  const link=add(source,'a',publisher(url)+' ↗');link.href=url;link.target='_blank';link.rel='noopener noreferrer';
  const kind=item[period+'_source_type'];
  if(kind){
   const badge=add(source,'small',kind);
   badge.className='source-type';badge.dataset.kind=kind;
  }
 }else source.textContent='No verified source';
 if(item[period+'_notes']){
  const d=add(source,'details','');add(d,'summary',pct?'Source notes':'Why missing?');add(d,'small',item[period+'_notes']);
 }
}
function showStudy(study){
 el('studyTitle').textContent=study.study;
 el('studyInfo').textContent=[study.country,study.fieldwork_dates,study.questions.length+' questions','References reviewed '+study.as_of].join('  ·  ');
 el('download').href=study.references_file;
 el('caption').textContent='Score the model’s public-guess prediction against the average percentage estimated by respondents. The two factual references measure the actual group share. Questions join the published stem and chart label. The CSV retains the original punctuation. Publication year indicates an unknown measurement date.';
 const query=el('find').value.trim().toLowerCase(),filter=el('filter').value;
 const body=el('questions');body.replaceChildren();
 for(const item of study.questions){
  if(filter&&item.latest_status!==filter)continue;
  if(query&&![fullQuestion(item.question),...Object.values(item),publisher(item.fieldwork_source),publisher(item.latest_source)].join(' ').toLowerCase().includes(query))continue;
  const tr=body.insertRow();tr.insertCell().textContent=fullQuestion(item.question);
  tr.insertCell().textContent=item.human_mean_pct?item.human_mean_pct+'%':'Unavailable';
  reference(tr,item,'latest');reference(tr,item,'fieldwork');
  tr.insertCell().textContent=({true:'Yes',false:'No'})[item.ground_truth_refreshable] ?? 'N/A';
 }
 el('shown').textContent=body.rows.length+' of '+study.questions.length;
}
function refresh(){
 const selected=rows.find(r=>r.questions&&location.hash==='#study/'+encodeURIComponent(r.survey_id));
 el('inventory').hidden=!!selected;el('detail').hidden=!selected;
 if(selected){showStudy(selected);return}
 const body=el('body'),q=el('search').value.trim().toLowerCase();
 body.replaceChildren();
 for(const r of rows){
  if(![fullQuestion(r.example_question),...Object.values(r)].join(' ').toLowerCase().includes(q))continue;
  const tr=body.insertRow();
  const name=tr.insertCell();
  if(r.questions){
   const link=add(name,'a',r.study);link.href='#study/'+encodeURIComponent(r.survey_id);
   add(name,'small','View questions →');tr.dataset.link=link.hash;
   tr.onclick=e=>{if(!e.target.closest('a,button,details')&&!window.getSelection().toString())location.hash=link.hash};
  }else name.textContent=r.study;
  tr.insertCell().textContent=r.unique_questions;
  const geo=tr.insertCell();geo.textContent=r.number_of_countries_states;
  add(geo,'small',r.country+' · '+r.countries+(r.countries==='1'?' country':' countries')+' · '+r.states_or_regions+' states/regions');
  tr.insertCell().textContent=r.survey_year;tr.insertCell().textContent=r.one_line_description;
  tr.insertCell().textContent=fullQuestion(r.example_question);
  for(const key of ['question_type','ground_truth_data_type','output_data_type','human_ground_truth_metric'])add(tr.insertCell(),'mark',r[key]);
  const sources=tr.insertCell();sources.textContent=r.ground_truth_source;
  if(r.references_file){const link=add(sources,'a','Compare references ↓');link.href=r.references_file;link.download='';link.style.display='block'}
  if(r.source_url.startsWith('https://'))add(sources,'a','Archive ↗').href=r.source_url;
 }
 el('count').textContent=body.rows.length+(body.rows.length===1?' study':' studies');
}
el('search').oninput=refresh;
el('find').oninput=el('filter').onchange=()=>{el('questionFrame').scrollTop=0;refresh()};
window.onhashchange=()=>{el('find').value='';el('filter').value='';el('questionFrame').scrollTop=0;refresh();window.scrollTo(0,0)};
refresh();
if(location.protocol==='http:'){
 async function poll(){
  try{
   const res=await fetch('/updates?v='+version,{cache:'no-store'});
   if(res.status===200){const data=await res.json();if(data.layout!==layout){location.reload();return}rows=data.rows;version=data.version;refresh()}
   else if(res.status!==204)throw Error();
   el('status').textContent='● Live · checks every 2 seconds';
  }catch{el('status').textContent='Disconnected · showing last saved data'}
  setTimeout(poll,2000);
 }poll();
}
</script></html>"""


LAYOUT = sha256(PAGE.encode()).hexdigest()


def inventory():
    raw = CSV.read_bytes()
    rows = list(csv.DictReader(io.StringIO(raw.decode('utf-8')), strict=True))
    digest = sha256(LAYOUT.encode() + raw)
    for study in rows:
        if not study.get('references_file'):
            continue
        path = (DATA / study['references_file']).resolve()
        if path.parent != DATA / 'references' or path.suffix != '.csv':
            raise ValueError('Invalid reference file')
        content = path.read_bytes()
        digest.update(content)
        questions = list(csv.DictReader(io.StringIO(content.decode('utf-8')), strict=True))
        if not questions or any(None in q or None in q.values() for q in questions):
            raise ValueError('Incomplete question data')
        study['questions'] = questions
    return rows, digest.hexdigest()


def render():
    rows, version = inventory()
    if not rows or any(None in r or None in r.values() or not r.get('survey_id') for r in rows):
        raise ValueError('Incomplete CSV')
    if len({r['survey_id'] for r in rows}) != len(rows):
        raise ValueError('Expected one row per study')
    page = PAGE.replace('__LAYOUT__', LAYOUT).replace('__HASH__', version).replace('__ROWS__', json.dumps(rows).replace('<', r'\u003c'))
    HTML.write_text(page, encoding='utf-8')
    return {'version': version, 'layout': LAYOUT, 'rows': rows}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            if self.path == '/':
                payload, mime = HTML.read_bytes(), 'text/html'
            elif self.path == '/references/yougov_2022_group_shares.csv':
                payload, mime = (DATA / self.path[1:]).read_bytes(), 'text/csv'
            elif self.path == '/studies.csv':
                payload, mime = CSV.read_bytes(), 'text/csv'
            elif self.path.startswith('/updates?v='):
                if self.path.split('=', 1)[1] == inventory()[1]:
                    self.send_response(204)
                    self.end_headers()
                    return
                payload, mime = json.dumps(render()).encode(), 'application/json'
            else:
                return self.send_error(404)
        except (ValueError, OSError, csv.Error):
            return self.send_error(503)
        self.send_response(200)
        self.send_header('Content-Type', mime + '; charset=utf-8')
        self.send_header('Content-Length', str(len(payload)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, *args):
        pass


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--live', action='store_true')
    args = parser.parse_args()
    render()
    if args.live:
        ThreadingHTTPServer(('127.0.0.1', 8764), Handler).serve_forever()
