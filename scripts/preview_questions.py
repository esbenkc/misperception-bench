"""Render a standalone inventory. Use --live to watch data/questions.csv on localhost."""
import argparse
import csv
from hashlib import sha256
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import io
import json
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / 'data'
CSV = DATA / 'questions.csv'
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
nav{margin:18px 0 12px}input,select,nav a{border:1px solid #c4d2d0;padding:10px 13px;background:white;color:#183439;font:inherit;border-radius:7px;text-decoration:none;max-width:100%}
input{flex:1;min-width:190px}#count{font-variant-numeric:tabular-nums;font-size:14px}
.frame{overflow:auto;max-height:65vh;border:1px solid #d6dfdb;border-radius:10px;background:white}
table{border-collapse:separate;border-spacing:0;width:100%;font-size:14px}
td,th{padding:14px 12px;text-align:left;border-bottom:1px solid #e2e9e6}
th{position:sticky;top:0;background:#193e40;color:white;font-size:12px;z-index:1}
td:first-child{min-width:310px;width:35%}td:nth-child(5),td:nth-child(6),th:nth-child(5),th:nth-child(6){text-align:right;font-variant-numeric:tabular-nums}
tbody tr:hover{background:#f3f8f7}td:nth-child(6){font-weight:650}
small{display:block;color:#5d7475;margin-top:4px}summary{cursor:pointer}
mark{background:#def3e9;color:#155b48;border-radius:5px;padding:3px 7px;font-size:13px}
.approximate{background:#fff0ce;color:#805812}.unknown{background:#eceef2;color:#47515d}
footer{font-size:13px;color:#50666a;margin:16px 0}details div{max-width:480px;padding-top:10px;color:#4d6669}
</style>
<main><header><strong>LOST IN AVERAGE &nbsp; / &nbsp; SURVEY INVENTORY</strong><span id="status">Saved snapshot</span></header>
<h1 id="title"></h1><p id="meta"></p>
<nav><select aria-label="Study" id="study"></select><input type="search" id="search" placeholder="Search questions or sources" aria-label="Search questions or sources">
<select aria-label="Reference definition match" id="match"></select><span id="count"></span><a href="questions.csv" download>CSV ↓</a></nav>
<div class="frame"><table><thead><tr><th>Human question ▾</th><th>Question type</th><th>Ground truth data type</th><th>Output data type</th><th>Human mean</th><th>Ground truth</th><th>Definition match</th></tr></thead><tbody id="body"></tbody></table></div>
<footer>Expand a question to see the source and definition notes. “Match” indicates whether the reference measures the population and concept in the question. <span id="note"></span></footer></main>
<script>
let rows=__ROWS__,version="__HASH__";
const el=id=>document.getElementById(id), study=el('study'), match=el('match'), search=el('search');
function refresh(){
 const current=study.value;
 const studies=[...new Map(rows.map(r=>[r.survey_id,r.study])).entries()];
 study.replaceChildren(...studies.map(([id,label])=>new Option(label,id)));
 if(studies.some(([id])=>id===current))study.value=current;
 study.hidden=studies.length<2; changeStudy();
}
const names={yes:'Exact',approximate:'Approximate',unknown:'Unknown'};
function changeStudy(){
 const data=rows.filter(r=>r.survey_id===study.value), selected=match.value;
 el('title').textContent=data[0]?.study||'No records';
 const geos=[...new Set(data.map(r=>r.country+' · '+r.geography))];
 el('meta').textContent=[[...new Set(data.map(r=>r.survey_year))].join(', '),geos.length===1?geos[0]:geos.length+' geographies',new Set(data.map(r=>r.question_id)).size+' questions'].join('  /  ');
 el('note').textContent=study.value==='yougov_2022_group_shares'?'These US estimates are national, with no state breakdowns. Question text combines the published stem and chart label.':'';
 match.replaceChildren(new Option('All definition matches',''));
 for(const [value,label] of Object.entries(names)){
   const n=data.filter(r=>r.definition_match===value).length;
   if(n)match.add(new Option(label+' ('+n+')',value));
 }
 match.value=selected;draw();
}
function draw(){
 const body=el('body'),q=search.value.trim().toLowerCase();
 const open=new Set([...body.querySelectorAll('details[open]')].map(d=>d.dataset.key));
 body.replaceChildren();
 for(const r of rows){
  if(r.survey_id!==study.value||(match.value&&r.definition_match!==match.value)||!Object.values(r).join(' ').toLowerCase().includes(q))continue;
  const tr=body.insertRow(), d=document.createElement('details');tr.insertCell().append(d);
  d.dataset.key=r.question_id;d.open=open.has(r.question_id);
  const add=(parent,tag,text)=>{const c=document.createElement(tag);c.textContent=text;parent.append(c);return c};
  add(d,'summary',r.human_question);add(d,'div',r.ground_truth_source);add(d,'div',r.definition_note);add(d,'small',r.question_id);
  for(const k of ['question_type','ground_truth_data_type','output_data_type'])tr.insertCell().textContent=r[k];
  for(const k of ['human_mean','ground_truth'])tr.insertCell().textContent=r[k]?r[k]+(r.output_data_type==='percentage'?'%':''):'—';
  add(tr.cells[5],'small',r.ground_truth_year||'Undated');
  add(tr.insertCell(),'mark',names[r.definition_match]||r.definition_match).className=r.definition_match;
 }
 el('count').textContent=body.rows.length+' rows';
}
study.onchange=changeStudy;match.onchange=search.oninput=draw;refresh();
if(location.protocol==='http:'){
 async function poll(){
  try{
   const res=await fetch('/updates?v='+version,{cache:'no-store'});
   if(res.status===200){const data=await res.json();rows=data.rows;version=data.version;refresh()}
   else if(res.status!==204)throw Error();
   el('status').textContent='● Live · checks every 2 seconds';
  }catch{el('status').textContent='Disconnected · showing last saved data'}
  setTimeout(poll,2000);
 }poll();
}
</script></html>"""


def render():
    raw = CSV.read_bytes()
    version = sha256(raw).hexdigest()
    rows = list(csv.DictReader(io.StringIO(raw.decode('utf-8')), strict=True))
    if not rows or any(None in r or None in r.values() or not r.get('question_id') for r in rows):
        raise ValueError('Incomplete CSV')
    page = PAGE.replace('__HASH__', version).replace('__ROWS__', json.dumps(rows).replace('<', r'\u003c'))
    HTML.write_text(page, encoding='utf-8')
    return {'version': version, 'rows': rows}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            if self.path == '/':
                payload, mime = HTML.read_bytes(), 'text/html'
            elif self.path == '/questions.csv':
                payload, mime = CSV.read_bytes(), 'text/csv'
            elif self.path.startswith('/updates?v='):
                if self.path.split('=', 1)[1] == sha256(CSV.read_bytes()).hexdigest():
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
