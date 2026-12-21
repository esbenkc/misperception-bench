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
</style>
<main><header><strong>LOST IN AVERAGE &nbsp; / &nbsp; SURVEY INVENTORY</strong><span id="status">Saved snapshot</span></header>
<h1>Studies</h1>
<nav><input type="search" id="search" aria-label="Search studies" placeholder="Search studies or sources">
<span id="count"></span><a href="studies.csv" download>Download CSV ↓</a></nav>
<div class="frame"><table><thead><tr><th>Study</th><th>Unique questions</th><th>Countries / states</th><th>Survey year</th><th>One-line description</th><th>Example question</th><th>Question type</th><th>Ground truth data type</th><th>Output data type</th><th>Closest to fieldwork</th><th>Latest available</th><th>Sources</th></tr></thead><tbody id="body"></tbody></table></div>
<p>Coverage includes approximate matches. Latest coverage excludes fixed events. Download the references to compare percentages, dates and source definitions.</p></main>
<script>
let rows=__ROWS__,version="__HASH__";
const layout="__LAYOUT__";
const el=id=>document.getElementById(id);
function refresh(){
 const body=el('body'),q=el('search').value.trim().toLowerCase();
 body.replaceChildren();
 for(const r of rows){
  if(!Object.values(r).join(' ').toLowerCase().includes(q))continue;
  const tr=body.insertRow();
  const add=(parent,tag,text)=>{const c=document.createElement(tag);c.textContent=text;parent.append(c);return c};
  tr.insertCell().textContent=r.study;
  tr.insertCell().textContent=r.unique_questions;
  const geo=tr.insertCell();geo.textContent=r.number_of_countries_states;
  add(geo,'small',r.country+' · '+r.countries+(r.countries==='1'?' country':' countries')+' · '+r.states_or_regions+' states/regions');
  tr.insertCell().textContent=r.survey_year;tr.insertCell().textContent=r.one_line_description;
  tr.insertCell().textContent=r.example_question;
  for(const key of ['question_type','ground_truth_data_type','output_data_type'])add(tr.insertCell(),'mark',r[key]);
  const field=tr.insertCell();field.style.minWidth='165px';
  field.textContent=r.fieldwork_coverage+' · '+r.fieldwork_dates;
  const detail=add(field,'details','');add(detail,'summary','Reference years');add(detail,'small',r.fieldwork_year_counts);
  const latest=tr.insertCell();latest.style.minWidth='150px';
  latest.textContent=r.latest_coverage+' · '+r.latest_reference_years;
  add(latest,'small',r.latest_breakdown);add(latest,'small','Checked '+r.as_of);
  const sources=tr.insertCell();sources.textContent=r.ground_truth_source;
  if(r.references_file){const link=add(sources,'a','Compare references ↓');link.href=r.references_file;link.download='';link.style.display='block'}
  if(r.source_url.startsWith('https://'))add(sources,'a','Archive ↗').href=r.source_url;
 }
 el('count').textContent=body.rows.length+(body.rows.length===1?' study':' studies');
}
el('search').oninput=refresh;refresh();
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


def revision(raw):
    return sha256(LAYOUT.encode() + raw).hexdigest()


def render():
    raw = CSV.read_bytes()
    version = revision(raw)
    rows = list(csv.DictReader(io.StringIO(raw.decode('utf-8')), strict=True))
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
                if self.path.split('=', 1)[1] == revision(CSV.read_bytes()):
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
