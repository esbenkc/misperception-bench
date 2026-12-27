"""Render a standalone inventory. Use --live to watch data/studies.csv on localhost."""
import argparse
import csv
from hashlib import sha256
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import io
import json
import re
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / 'data'
CSV = DATA / 'studies.csv'
QUESTION_TYPES = {'Statistical belief', 'Factual knowledge', 'Second-order belief', 'Conspiracy belief'}
OUTPUT_TYPES = (
    'Percentage', 'Count out of N', 'Percentage allocation', 'Number', 'Binary',
    'Multiple choice', 'Ranking', 'Ordinal scale', 'Percentage bands',
)
FORMAT_TYPES = {
    **{label: label for label in OUTPUT_TYPES},
    'Count out of 10': 'Count out of N',
    'Count out of 100': 'Count out of N',
    'Integer': 'Number',
    'Single choice': 'Multiple choice',
    'Two linked questions': 'Multiple choice',
    'True / false': 'Binary',
    'Yes / No / Don’t know': 'Binary',
    'Four-point accuracy scale': 'Ordinal scale',
}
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
#detail table{border-collapse:separate;border-spacing:0;min-width:1420px}
#detail th{position:sticky;top:0;z-index:1}
#detail td{min-width:0;font-variant-numeric:tabular-nums}
#detail td:first-child{width:23%;font-weight:500}
#detail td:nth-child(2),#detail td:nth-child(3),#detail td:nth-child(5){width:12%;font-weight:650;font-size:16px}
#detail td:nth-child(3),#detail th:nth-child(3),#detail td:nth-child(5),#detail th:nth-child(5){border-left:1px solid #d6dfdb}
#detail td:nth-child(2){background:#eef6f1}
#detail th small{color:#cef2e5;font-weight:500}#detail td small{font-size:12px}
#detail summary{color:#526d6a;cursor:pointer;font-size:12px;margin-top:5px}
#detail select{background:white;border:1px solid #c4d2d0;border-radius:7px;padding:10px;font:inherit}
#detail input{min-width:150px}
#detail .regional{border-top:1px solid #bcd9ca;padding-top:6px;margin-top:8px}
#detail td a{font-weight:550}
#detail .source-type{display:block;width:fit-content;background:#e4f1ec;color:#145844;border-radius:4px;font-weight:550;padding:3px 7px;margin:6px 0}
#detail .source-type[data-kind="Survey estimate"]{background:#ebeffa;color:#344e83}
#detail .source-type[data-kind="YouGov chart only"]{background:#fdf0d9;color:#825310}
#body button{font:inherit;color:#006958;border:0;background:none;padding:0;text-align:left;cursor:pointer}
#body .child{background:#f6faf9}
#body .child td:first-child{padding-left:26px;border-left:4px solid #92cabb}
#body tr[data-group]{cursor:pointer;background:#eff7f4}
#body mark{display:inline-block}#body mark+mark{margin-top:4px}
#body small{line-height:1.4}
#detail td{overflow-wrap:anywhere}
#detail td:last-child,#detail th:last-child{width:10%}
#detail td details{font-size:13px;font-weight:400;overflow-wrap:anywhere}
#detail summary{color:#006958;font-weight:600}
#detail details small{border-top:1px solid #d6dfdb;padding:4px 0}
#questions>tr:has(button){cursor:pointer}
#questions>tr:not(.history)>td:nth-child(4){background:#eef6f1;font-weight:650}
#questions>tr:not(.history)>td:nth-child(2){background:none;width:9%}
#questions>tr:not(.history)>td:nth-child(3){width:6%}
#questions button{font:inherit;text-align:left;color:#125d54;background:none;border:none;cursor:pointer;padding:0}
#questions button:before{content:'▸ ';color:#08735f}
#questions button[aria-expanded=true]:before{content:'▾ '}
#questions .history>td{padding:12px;background:#e5efeb}
#detail .waves{background:white;min-width:0;table-layout:fixed}
#detail .waves th{position:static;background:#365d5e;width:auto}
#detail .waves td{font-size:13px;font-weight:400;width:auto;border-left:0;background:white}
#detail .waves th:nth-child(3){width:22%}
#detail .waves:has(.choices) th:nth-child(6){width:13%}
#detail .waves .choices{margin:6px 0;padding-left:1.6em}
#detail .waves .choices li{padding:2px 0}
#detail .waves th:nth-child(9){width:13%}
#detail .waves td:nth-child(6){background:#edf7f1;border-left:3px solid #7ebca3}
#detail .waves td strong{display:block;color:#104f41;font-size:15px}
#detail .waves .answer-label{margin:0 0 4px;color:#365d51;font-weight:600}
#detail #questions>tr:not(.history)>td:nth-child(5){font-size:13px;font-weight:500;width:8%}
#detail #questions>tr:not(.history)>td:nth-child(6){min-width:110px}
#detail #questions>tr:not(.history)>td:nth-child(9){width:13%}
#detail .waves td:nth-child(4){font-weight:650;background:#eef6f1}
#detail .waves td:nth-child(6){min-width:0}
#detail .paired>thead th,#detail .paired>#questions>tr:not(.history)>td{padding:12px 8px;overflow-wrap:normal}
#detail .paired>#questions>tr:not(.history)>td:is(:nth-child(2),:nth-child(3),:nth-child(5),:nth-child(9),:last-child){width:auto}
#detail .paired>#questions>tr:not(.history)>td:is(:nth-child(9),:nth-child(11)){width:11%;overflow-wrap:anywhere}
#detail .paired>#questions>tr:not(.history)>td:nth-child(7){background:#f1f6fc}
#detail table.statistical{min-width:1480px}
#detail table.statistical th:nth-child(3){width:18%}
#detail table.statistical th:nth-child(9),#detail table.statistical th:nth-child(11){width:10%}
#detail table.statistical td:nth-child(7){background:#f1f6fc}
#detail table.statistical td,#detail table.statistical th{padding:10px 7px}
</style>
<main><header><strong>LOST IN AVERAGE &nbsp; / &nbsp; SURVEY INVENTORY</strong><span id="status">Saved snapshot</span></header>
<section id="inventory"><h1>Studies</h1>
<nav><input type="search" id="search" aria-label="Search studies" placeholder="Search studies or sources">
<span id="count"></span><a id="download" download="survey-inventory.csv" title="All results across all studies, regardless of search filters">Download CSV ↓</a></nav>
<div class="frame"><table><thead><tr><th>Study</th><th>Unique questions</th><th>Countries / regions</th><th>Survey year</th><th>One-line description</th><th>Example question</th><th>Question type</th><th>Ground truth data type</th><th>Output data type</th><th>Human ground truth metric</th><th>Sources</th></tr></thead><tbody id="body"></tbody></table></div>
<p>Select a study or expand a collection to explore questions, survey responses and sources.</p></section>
<section id="detail" hidden>
<a id="back" href="#studies">← All studies</a>
<h1 id="studyTitle"></h1><p id="studyInfo"></p>
<nav><input type="search" id="find" aria-label="Search questions or sources" placeholder="Search questions or sources">
<select id="filter" aria-label="Latest reference"><option value="">All questions</option><option value="direct">Direct latest match</option><option value="approximate">Approximate latest match</option><option value="study_recent">Study GT recent enough</option><option value="unresolved">Missing latest</option><option value="fixed event">Fixed period or event</option></select>
<span id="shown"></span></nav>
<div class="frame" id="questionFrame"><table><thead><tr><th>Human question</th><th>Countries / regions</th><th>Waves</th><th>Latest human response</th><th>Human ground truth metric</th><th>Ground truth for this wave</th><th>Ground truth timing</th><th>Reference date</th><th>Ground truth source</th><th>Ground truth data type</th><th>Ground truth refreshable?</th></tr></thead>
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
 const host=new URL(url).hostname;if(host==='www.kcl.ac.uk')return 'KCL · p. '+url.split('page=').pop();
 const labels={'www.annenbergpublicpolicycenter.org':'Annenberg Public Policy Center','www2.census.gov':'Census Bureau · ACS','www.census.gov':'Census Bureau','news.gallup.com':'Gallup','www.pewresearch.org':'Pew Research Center','docs.cdn.yougov.com':'YouGov','today.yougov.com':'YouGov chart','www.bls.gov':'Bureau of Labor Statistics','www.airlines.org':'A4A / Ipsos','www.fhwa.dot.gov':'FHWA','www.cdc.gov':'CDC','data.cdc.gov':'CDC'};
 return labels[host]||host;
}
function waveReference(tr,item,expanded=false){
 const value=tr.insertCell(),source=tr.insertCell();
 const survey=!!item.survey_answer;
 const period=survey?'survey':'fieldwork';
 if(item.ground_truth_data_type==='N/A'&&!survey){
  value.textContent=source.textContent='N/A';
  return;
 }
 const answer=item[period+'_answer']||item.fieldwork_pct+'%';
 add(value,'strong',answer);
 const rates=item.fieldwork_notes?.match(/^Rates per 100,000: ([0-9.]+) in ([0-9]{4}) and ([0-9.]+) in ([0-9]{4})/);
 if(rates)add(value,'small',rates[2]+' · '+rates[1]+' → '+rates[4]+' · '+rates[3]+' per 100,000');
 if(item.index_type)add(source,'small',item.index_type);
 referenceSource(source,item,period);
}
function referenceSource(source,item,period){
 const url=item[period+'_source'];
 if(url.startsWith('https://')){
  const link=add(source,'a',(item.respondent_group&&item.report?item.report+' · p. '+url.split('page=')[1]:publisher(url))+' ↗');link.href=url;link.target='_blank';link.rel='noopener noreferrer';
  const kind=item[period+'_source_type'];
  if(kind){
   const badge=add(source,'small',kind);
   badge.className='source-type';badge.dataset.kind=kind;
  }
 }else source.textContent='No verified source';
 if(item.comparison_match==='approximate')add(source,'small','Approximate comparison');
 const notes=[item[period+'_source_detail'],item[period+'_notes'],item.source_table,item.sample_note].filter(Boolean).join(' ');
 if(notes){
  const d=add(source,'details','');add(d,'summary','Source notes');add(d,'small',notes);
 }
}
let csvURL;
function inventoryCSV(studies){
 const results=[];
 for(const study of studies){
  for(const view of study.children||[study]){
   for(const group of view.questions||[]){
    for(const sample of group.samples||[group]){
     const row={
      study:study.study,survey_id:study.survey_id,substudy:sample.substudy||'',
      question_id:sample.question_id,question:fullQuestion(sample.question),
      country:sample.country||(sample.population?'United Kingdom':study.country),
      population:sample.population||'',wave:sample.wave||'',
      survey_year:sample.survey_year||study.survey_year,
      fieldwork_start:sample.fieldwork_start,fieldwork_end:sample.fieldwork_end,
      question_type:sample.question_type||view.question_type,
      output_data_type:sample.output_data_type||view.output_data_type,
      response_format:sample.response_format||view.output_data_type,
      human_response_pct:sample.human_response_pct||sample.human_mean_pct,
      human_statistic:sample.human_statistic||view.human_ground_truth_metric,
      ground_truth_data_type:sample.ground_truth_data_type,
      fieldwork_answer:sample.fieldwork_answer,fieldwork_pct:sample.fieldwork_pct,
      fieldwork_year:sample.fieldwork_year,fieldwork_source:sample.fieldwork_source,
      latest_answer:sample.latest_answer,latest_pct:sample.latest_pct,
      latest_year:sample.latest_year,latest_source:sample.latest_source,
      survey_answer:sample.survey_answer,survey_source:sample.survey_source
     };
     // Keep study-specific details, including response distributions and source notes.
     for(const [key,value] of Object.entries(sample)){
      if(!(key in row))row[key]=value;
     }
     if(row.latest_status==='study_recent'){
      for(const key of ['pct','answer','year','source','source_type','match']){
       row['latest_'+key]=row['fieldwork_'+key];
      }
     }
     for(const key of ['fieldwork_dates','source_url','one_line_description','unique_questions',
         'number_of_countries_states','countries','states_or_regions','example_question',
         'ground_truth_source','publication_date','as_of']){
      row[key]=study[key];
     }
     results.push(row);
    }
   }
  }
 }
 const fields=[...new Set(results.flatMap(Object.keys))];
 const quote=value=>'"'+String(value??'').replaceAll('"','""')+'"';
 return [fields.join(','),...results.map(row=>fields.map(key=>quote(row[key])).join(','))].join('\\r\\n');
}
function updateDownload(){
 if(csvURL)URL.revokeObjectURL(csvURL);
 csvURL=URL.createObjectURL(new Blob(['\\uFEFF',inventoryCSV(rows)],{type:'text/csv;charset=utf-8'}));
 el('download').href=csvURL;
}
function sampleLabel(r,study){
 return r.population||r.country||study.country;
}
function completeColumns(tr,r,study,date){
 const survey=!!r.survey_answer;
 tr.insertCell(4).textContent=r.human_statistic||study.human_ground_truth_metric;
 const noKey=r.ground_truth_data_type==='N/A'&&!survey;
 tr.insertCell(6).textContent=survey||noKey||r.fieldwork_year==='N/A'?'N/A':'Study period';
 const year=tr.insertCell(7);
 year.textContent=noKey||study.survey_id==='oecd_infe'?'N/A':date||(survey?r.survey_year:r.fieldwork_year)||'Unknown';
 if(r.fieldwork_match==='study_reported')add(tr.cells[8],'small','Confirmed by study');
 if(r.fieldwork_match==='unknown')add(year,'small','Publication year only');
 if(r.fieldwork_match==='approximate')add(tr.cells[8],'small','Approximate');
 tr.insertCell().textContent=r.ground_truth_data_type;
 tr.insertCell().textContent=({true:'Yes',false:'No'})[r.ground_truth_refreshable] ?? 'N/A';
}
function surveyDetails(date,r,study){
  date.textContent=r.fieldwork_window||'';
  if(!r.fieldwork_window)date.textContent=r.fieldwork_start?r.fieldwork_start+' – '+r.fieldwork_end:study.fieldwork_dates;
  if(r.market_code||r.sample_basis){
   date.replaceChildren();
   const link=add(date,'a',r.survey_name+' ↗');link.href=r.survey_url;link.target='_blank';link.rel='noopener';
   add(date,'small',[...new Set([r.fieldwork_start,r.fieldwork_end])].join(' – '));
   if(r.fieldwork_precision==='Report window only')add(date,'small','Report window only');
   if(r.n)add(date,'small',(r.sample_basis?r.sample_basis+' · ':'')+'n = '+r.n);
  }
  if(r.question_template){
   date.textContent=[...new Set([r.fieldwork_start,r.fieldwork_end])].join(' – ');
   const link=add(date,'a',study.survey_id==='dhs_knowledge_2020plus'?'Questionnaire ↗':'Study ↗');link.href=r.study_source;
   if(study.survey_id==='dhs_knowledge_2020plus')add(date,'small',r.wave);
   if(study.survey_id==='conspiracy_2020')add(date,'small',r.source_table);link.target='_blank';link.rel='noopener';
   link.style.display='block';
   if(r.n)add(date,'small','n = '+r.n);
  }
  if(r.mode)add(date,'small',r.mode+' · n = '+r.n);
}
function questionDetails(q,r,study){
  if(r.response_option)add(q,'strong','Option · '+r.response_option).style.display='block';
  if(r.wording_status)add(q,'small',r.wording_status);
  if(r.derived_group==='yes')add(q,'small','Derived measure');
  if(r.output_data_type && r.output_data_type!==r.response_format)add(q,'small',r.output_data_type);
  if(r.response_format)add(q,'small',r.response_format);
  if(r.response_options && study.survey_id==='oecd_infe'){
   if(r.response_format==='Number and multiple choice')add(q,'small','Choices for the five-year balance');
   const list=add(q,'ol','');list.type='A';list.className='choices';
   for(const opt of JSON.parse(r.response_options))add(list,'li',opt);
   if(r.volunteered_option)add(q,'small','Accepted only if volunteered — '+r.volunteered_option);
  }else if(r.response_options){
   const d=add(q,'details','');add(d,'summary','Response options');
   for(const opt of JSON.parse(r.response_options))add(d,'small',opt);
  }
  if(r.option_shares_pct){
   const d=add(q,'details','');add(d,'summary','Response shares');
   for(const [k,v] of Object.entries(JSON.parse(r.option_shares_pct)))add(d,'small',k+' · '+v+'%');
   if(r.pct_dk)add(d,'small','Unsure / no answer · '+(r.pct_dk==='*'?'<1':r.pct_dk)+'%');
  }
  if(r.survey_answer&&r.fieldwork_notes)add(q,'small',r.fieldwork_notes);
}
function hasComparison(r){
 const latest=r.latest_answer||r.latest_pct;
 if(r.survey_answer||!latest||r.latest_status==='fixed event')return false;
 return latest!==(r.fieldwork_answer||r.fieldwork_pct) ||
        r.latest_year!==r.fieldwork_year || r.latest_source!==r.fieldwork_source;

}
function pairedHeaders(head){
 head.cells[5].textContent='Study-period GT';
 head.cells[6].textContent='Recent GT';
 head.cells[7].textContent='Study GT year';
 head.cells[8].textContent='Study GT source';
 for(const label of ['Recent GT source','Recent GT date']){
  const th=add(head,'th',label);
  th.className='recent';
  head.insertBefore(th,head.cells[9]);
 }
}
function showWaves(cell,samples,study){
 const table=add(cell,'table','');table.className='waves';
 const head=table.createTHead().insertRow();
 for(const name of ['Wave / mode','Country / region','Question wording','Human response','Human ground truth metric','Ground truth for this wave','Ground truth timing','Reference date','Reference source','Ground truth data type','Ground truth refreshable?'])add(head,'th',name);
 if(samples[0].respondent_group){
  head.cells[0].textContent='Fieldwork period';
  head.cells[3].textContent='Average guess';
  head.cells[5].textContent='Reported by target group';
 }
 if(samples[0].survey_answer&&!samples[0].respondent_group)head.cells[5].textContent='Measured survey response';
 if(samples[0].question_template&&samples[0].survey_answer)head.cells[5].textContent='Survey comparison';
 const paired=!!samples[0].analysis_role;
 if(paired){
  pairedHeaders(head);
  head.cells[0].textContent='Fieldwork';
  table.classList.add('statistical');
 }
 if(samples[0].market_code)head.cells[0].textContent='Survey / fieldwork';
 const body=table.createTBody();
 for(const r of samples){
  const tr=body.insertRow(),date=tr.insertCell();
  surveyDetails(date,r,study);
  const place=tr.insertCell();
  place.textContent=r.population==='London residents'?'London, UK':r.population?'UK':sampleLabel(r,study);
  if(r.population)add(place,'small',r.population);
  if(r.respondent_group){
   add(place,'small','Respondents · '+r.respondent_group);
   add(place,'small','Target · '+r.target_group);
  }
  const q=tr.insertCell();q.textContent=fullQuestion(r.question);
  questionDetails(q,r,study);
  const human=tr.insertCell();
  human.textContent=(r.human_response_pct||r.human_mean_pct)+'%';

  waveReference(tr,r,true);
  completeColumns(tr,r,study);
  if(paired)inlineComparison(tr,r);
 }
}
function inlineComparison(tr,r){
 const value=tr.cells[6],date=tr.insertCell(9),source=tr.insertCell(10);
 if(r.latest_status==='study_recent'){
  value.replaceChildren(...Array.from(tr.cells[5].childNodes,node=>node.cloneNode(true)));
  date.textContent='2024';
  source.textContent='Same source';
  return;
 }
 if(!hasComparison(r)){
  value.textContent=r.latest_status==='fixed event'?'N/A':r.latest_year?'Same reference':r.analysis_role?'Missing':'—';
  date.textContent=source.textContent='—';
  return;
 }
 value.replaceChildren();
 add(value,'strong',r.latest_answer||r.latest_pct+'%');
 date.textContent=r.latest_year;
 referenceSource(source,r,'latest');
 if(r.latest_status==='approximate')add(source,'small','Approximate');
}
function percentRange(records,key){
 const values=records.map(r=>parseFloat(r[key]));
 const lo=Math.min(...values),hi=Math.max(...values);
 return lo===hi?lo+'%':lo+'–'+hi+'%';
}
function statisticalSummary(tr,samples,study){
 const unique=key=>[...new Set(samples.map(r=>r[key]))];
 const item=samples[0],recent=samples.filter(hasComparison);
 const answer=item.fieldwork_answer?(unique('fieldwork_answer').length===1?item.fieldwork_answer:'Varies by country'):percentRange(samples,'fieldwork_pct');
 const summary={...item,fieldwork_year:unique('fieldwork_year').join(', '),latest_pct:'',latest_answer:'',latest_year:'',latest_source:'',latest_notes:'',source_table:''};
 if(recent.length){
  Object.assign(summary,{latest_pct:percentRange(recent,'latest_pct').slice(0,-1),latest_year:recent[0].latest_year,latest_source:recent[0].latest_source,latest_source_type:recent[0].latest_source_type,latest_status:'range'});
 }
 const covered=samples.filter(r=>r.latest_status==='study_recent').length;
 if(covered && covered<samples.length)summary.latest_status='partial';
 const human=tr.insertCell();human.textContent=percentRange(samples,'human_response_pct');
 const ref=tr.insertCell();ref.textContent=answer;
 const source=tr.insertCell();
 const byType=new Map(samples.map(r=>[r.fieldwork_source_type,r.fieldwork_source]));
 for(const [kind,url] of byType){
  const link=add(source,'a',kind+' ↗');link.href=url;link.target='_blank';link.rel='noopener';link.style.display='block';
 }
 completeColumns(tr,summary,study);
 inlineComparison(tr,summary);
 if(summary.latest_status==='partial'){
  tr.cells[6].textContent='Varies by country ('+covered+'/'+samples.length+')';
  add(tr.cells[6],'small','Missing for '+(samples.length-covered));
  tr.cells[9].textContent='2024';
  tr.cells[10].textContent='Same source where covered';
 }
 if(recent.length&&recent.length<samples.length)add(tr.cells[6],'small','Missing in '+samples.filter(r=>!hasComparison(r)).map(r=>r.country).join(', '));
}
function questionRow(body,study,group){
 const samples=group.samples||[group],item=samples[0];
 const london=samples.find(r=>r.population==='London residents');
 const waves=new Set(samples.map(r=>r.wave||r.fieldwork_start||study.fieldwork_dates));
 const dhs=study.survey_id==='dhs_knowledge_2020plus';
 const repeatedPlaces=dhs?[...new Set(samples.filter(r=>samples.some(s=>s.place_id===r.place_id&&s.wave!==r.wave)).map(r=>r.country))]:[];
 const repeats=dhs?(repeatedPlaces.length?Math.max(...samples.map(r=>samples.filter(s=>s.place_id===r.place_id).length)):1):waves.size;
 const tr=body.insertRow(),q=tr.insertCell();
 const single=samples.length===1;
 const expandable=!single;
 const title=single?fullQuestion(item.question):item.question_template?item.question_template:item.topic?item.question:item.market_code?study.example_question:fullQuestion(item.statement||item.question);
 const button=expandable?add(q,'button',title):null;
 if(button)button.setAttribute('aria-expanded','false');
 else q.textContent=title;
 if(study.question_type.includes(' / '))add(q,'small',item.question_type);
 if(!single && study.output_data_type.includes(' / '))
  add(q,'small',[...new Set(samples.map(r=>r.output_data_type))].join(' / '));
 if(item.topic)add(q,'small',item.topic);
 if(single){
  questionDetails(q,item,study);
  const info=add(q,'small','');
  surveyDetails(info,item,study);
 }else if(!item.question_template&&item.respondent_group&&item.wording_status.startsWith('Reconstructed')){
  add(q,'small','Estimation prompt reconstructed');
 }
 const prompt=item.analysis_role?'View '+samples.length+' places and sources':item.question_template?'View '+samples.length+' estimates and sources':item.market_code?'View '+samples.length+' results and wording':item.respondent_group?'View '+samples.length+' group estimates and wording':'View responses and sources';
 const hint=expandable?add(q,'small',prompt):null;
 const geo=tr.insertCell();geo.textContent=item.market_code?new Set(samples.map(r=>r.market_code)).size:london?'2':'1';
 add(geo,'small',single?sampleLabel(item,study):item.market_code?'Markets':london?'UK + London':item.population?'UK':study.country);
 if(item.question_template&&!single){
  geo.textContent=new Set(samples.map(r=>r.place_id)).size;
  add(geo,'small',item.question_id==='women_share_state_legislature'?'States':study.countries==='1'?'US geographies':'Countries / regions');
 }
 const waveCell=tr.insertCell();
 waveCell.textContent=!item.topic&&repeats>1?(dhs?repeats+' in '+repeatedPlaces.join(', '):repeats):'—';
 waveCell.title=item.topic?'Latest result per market':repeats>1?'Repeated survey results':'No repeat results available';
 const metrics=[...new Set(samples.map(r=>r.human_statistic))];
 if(single){
  const human=tr.insertCell();
  human.textContent=(item.human_response_pct||item.human_mean_pct)+'%';
  if(item.respondent_group)add(human,'small',item.respondent_group+' estimating '+item.target_group);
  waveReference(tr,item);
  if(item.target_group)add(tr.cells[4],'small',item.target_group);
 }else if(item.analysis_role){
  statisticalSummary(tr,samples,study);
 }else if(groupedResponses(study)){
  tr.insertCell().textContent=percentRange(samples,'human_response_pct');
  waveReference(tr,item);
 }else if(item.question_template){
  const human=tr.insertCell(),comparison=tr.insertCell(),source=tr.insertCell();
  const range=(rows,key)=>{
   const values=rows.map(r=>parseFloat(r[key]));
   const lo=Math.min(...values),hi=Math.max(...values);
   return lo===hi?lo+'%':lo+'–'+hi+'%';
  };
  for(const option of new Set(samples.map(r=>r.response_option))){
   const records=samples.filter(r=>r.response_option===option);
   if(option){
    add(human,'small',option);
    add(comparison,'small',option);
   }
   add(human,'div',range(records,'human_response_pct'));
   add(comparison,'div',range(records,'survey_answer'));
  }
  const link=add(source,'a',study.ground_truth_source+' ↗');
  link.href=study.source_url;link.target='_blank';link.rel='noopener';
  add(source,'small',[...new Set(samples.map(r=>r.survey_source_type))].join(' / '));
 }else if(item.topic){
  const human=tr.insertCell(),answer=tr.insertCell(),source=tr.insertCell();
  for(const metric of metrics){
   const subset=samples.filter(r=>r.human_statistic===metric);
   const rates=subset.map(r=>Number(r.human_response_pct));
   const lo=Math.min(...rates),hi=Math.max(...rates);
   add(human,'div',lo===hi?lo+'%':lo+'% to '+hi+'%');
   add(answer,'div',subset[0].fieldwork_answer);
   if(metrics.length>1){
    const years=[...new Set(subset.map(r=>r.publication_year))].sort().join(' / ');
    add(human,'small',years);add(answer,'small',years);
   }
  }
  for(const url of new Set(samples.map(r=>r.fieldwork_source))){
   const link=add(source,'a',url.includes('web.archive')?'2018 Toolkit ↗':'2023 Annex C ↗');
   link.href=url;link.target='_blank';link.rel='noopener';link.style.display='block';
  }
 }else if(item.market_code){
  const range=key=>{
   const values=samples.map(r=>Number(r[key]));
   const low=Math.min(...values),high=Math.max(...values);
   return low===high?low+'%':low+'% to '+high+'%';
  };
  const human=tr.insertCell();human.textContent=range('human_response_pct');

  const actual=tr.insertCell();actual.textContent=range('fieldwork_pct');

  tr.insertCell().textContent='CPI / HICP by market';
 }else if(item.respondent_group){
  const human=tr.insertCell(),comparison=tr.insertCell(),source=tr.insertCell();
  for(const r of samples){
   add(human,'div',r.human_response_pct+'%');
   add(human,'small',r.respondent_group+' estimating '+r.target_group);
  }
  for(const target of new Set(samples.map(r=>r.target_group))){
   const r=samples.find(s=>s.target_group===target);
   add(comparison,'div',r.survey_answer);add(comparison,'small',target);
  }
  for(const url of new Set(samples.map(r=>r.survey_source))){
   const link=add(source,'a',item.report+' · p. '+url.split('page=')[1]+' ↗');
   link.href=url;link.target='_blank';link.rel='noopener noreferrer';link.style.display='block';
  }
 }else{
 const human=tr.insertCell();human.textContent=(item.human_response_pct||item.human_mean_pct)+'%';
 if(london)add(human,'small',item.population);
 if(item.wave)add(q,'small',item.fieldwork_start.slice(0,4)+' · '+item.mode);
 if(london){
  add(human,'div',london.human_response_pct+'%').className='regional';
  add(human,'small',london.population);
 }
 waveReference(tr,item);
 }
 const dates=study.survey_id==='inflation_perceived_2025'?[...new Set(samples.map(r=>r.fieldwork_year))].sort():[];
 if(single||!item.analysis_role)completeColumns(tr,item,study,dates.join(', '));
 if(item.question_template&&metrics.length>1)tr.cells[4].textContent=metrics.join(' / ');
 if((single||!item.analysis_role)&&body.closest('table').classList.contains('paired'))inlineComparison(tr,item);
 if(!expandable)return;
 const panel=body.insertRow();panel.hidden=true;panel.className='history';
 const cell=panel.insertCell();cell.colSpan=tr.cells.length;
 button.onclick=()=>{
  if(!cell.children.length)showWaves(cell,samples,study);
  panel.hidden=!panel.hidden;
  button.setAttribute('aria-expanded',String(!panel.hidden));
  hint.textContent=panel.hidden?prompt:'Hide responses';
 };
 tr.onclick=e=>{if(!e.target.closest('a,button,details')&&!window.getSelection().toString())button.click()};
 return button;
}
function groupedResponses(study){
 return ['meta_yale_climate_2022_2023','unicef_changing_childhood_2022_2023','climate_attitudes_nber30265','eib_climate_2023_knowledge','eb516_volume_a','eb522_volume_a','eb104_volume_a','conspiracy_2020','dhs_knowledge_2020plus','gapminder_refugee_2023_report'].includes(study.survey_id);
}
function showStudy(study){
 el('studyTitle').textContent=(study.parent?study.parent+' / ':'')+study.study;

 const financial=study.survey_id==='oecd_infe';
 const inflation=study.survey_id==='inflation_perceived_2025';
 const grouped=!!study.questions[0]?.samples?.[0]?.question_template;
 const beliefs=grouped&&study.question_type==='Second-order belief';
 const statistics=grouped&&!beliefs&&!groupedResponses(study);
 const mic=study.survey_id==='moreincommon';
 const survey=study.question_type==='Second-order belief';
 const table=el('questions').closest('table'),head=table.tHead.rows[0];
 head.querySelectorAll('.recent').forEach(th=>th.remove());
 const headings=head.cells;
 const paired=statistics||study.questions.some(g=>(g.samples||[g]).some(hasComparison));
 table.classList.toggle('paired',paired);
 headings[2].textContent=inflation?'Surveys':'Waves';
 headings[0].textContent=financial?'OECD question':inflation?'Example question':mic?'Statement':'Human question';
 headings[3].firstChild.textContent=statistics?'Human response (%)':beliefs?'Average guess (%)':financial||groupedResponses(study)?'Human response range':inflation?'Perceived inflation':mic?'Average guess':'Latest human response';
 headings[5].textContent=beliefs?'Survey comparison (%)':mic?'Reported by target group':survey?'Measured survey response':'Ground truth for this wave';
 headings[8].textContent=survey?'Survey source':'Ground truth source';
 headings[6].textContent='Ground truth timing';
 headings[7].textContent='Reference date';
 if(paired){
  pairedHeaders(head);
 }
 el('filter').querySelector('[value="study_recent"]').hidden=!statistics;
 el('filter').hidden=groupedResponses(study)||survey||study.latest_coverage==='N/A';
 el('studyInfo').textContent=[study.country,study.fieldwork_dates,study.questions.length+' questions','References reviewed '+study.as_of].join('  ·  ');
 el('caption').textContent='Score the model’s public-guess prediction against the average percentage estimated by respondents. The main reference is the closest available to fieldwork. Recent GT shows a later reference where available. Questions join the published stem and chart label. The CSV retains the original punctuation. Publication year indicates an unknown measurement date.';
 if(study.parent)el('caption').textContent=survey?'The median is the public prediction target. The separate survey measures the attitude or intention itself. Factual ground truth is inapplicable.':'For the 2026 study we use KCL’s original references. A separate latest comparison is N/A. Expand response details for available subgroups. Original answers follow KCL’s report, including fixed dates and combined measures.';
 if(study.survey_id.startsWith('annenberg_'))el('caption').textContent='Each wave retains the archived wording and answer key. The 2022 phone and online samples are separate. The latest Court statistic is an approximate comparison.';
 if(study.survey_id==='esri_2025_ireland'){
  el('caption').textContent='Estimates are weighted means after excluding the highest 5% of guesses. Counts out of 100 are shown as percentages. The seven reference statistics are approximate. See the source notes for differences in population and definitions. No newer comparable figures have been verified.';
 }
 if(statistics){
  const notes={
   ipsos_perils_2020_causes_of_death_deck:'WHO death shares are for 2019 and 2023. Hong Kong has separate references. Five of its six measurement dates are unknown.',
   ipsos_ageing_2025:'UN projections use 1 January of each year. The older age bands are 65+ and 75+. The younger band includes age 18.',
   ipsos_perils_2024_report:'Ipsos published rounded Muslim shares on page 20. Source notes show them alongside the consistent 2020 Pew benchmark. Wealth uses personal wealth as a proxy for household wealth.',
   burden_ono_2020:'The federal question has one US response. The state question has a separate response from each of the 50 states.',
   eb_sp519_immigrant_share:'The non-EU-born share uses 1 January 2022, the closest measurement to late 2021 fieldwork.',
  };
  el('studyInfo').textContent=study.fieldwork_dates+' · '+study.unique_questions+(study.unique_questions==='1'?' question · ':' questions · ')+study.latest_coverage+' records with recent GT';
  el('caption').textContent='Ranges cover the displayed places. Study references from 2024 onward count as recent. “Missing” means no newer comparison was verified. '+notes[study.survey_id];
 }
 if(beliefs){
  const notes={
   sparkman_2022_climate:'National comparisons use 2020 polls. State comparisons use modelled Yale estimates with an inferred 2020 vintage. The state and national targets are separate.',
   bursztyn_2024_gender_norms:'Each of two statements is asked about men and women separately. The comparison is the share of that group agreeing.',
   meta_gender_equality_2020_2021:'Guesses out of ten are shown as percentages. The comparison is agreement among online respondents, an approximation for neighbours.',
   andre_2024_climate_wtp:'The comparison measures stated willingness to contribute 1% of household income each month. Actual donations were not measured.',
   geiger_2025_pluralistic_ignorance:'One question has five response options per country. The 2022 estimates are compared with a separate 2020 YouGov survey.'
  };
  el('studyInfo').textContent=[study.fieldwork_dates,study.unique_questions+(study.unique_questions==='1'?' question':' questions'),study.number_of_countries_states+' places',study.questions.reduce((n,g)=>n+g.samples.length,0)+' estimates'].join(' · ');
  el('caption').textContent='The human benchmark is the average guess. Ranges show the lowest and highest values across the displayed results. '+notes[study.survey_id];
 }
 if(mic){
  el('studyInfo').textContent+=' · '+study.questions.reduce((n,g)=>n+g.samples.length,0)+' group estimates';
  el('caption').textContent='A dash means no repeat results are available. Several groups can estimate the same answer. The reports do not identify the exact survey round for every question.';
 }
 if(inflation){
  el('studyInfo').textContent='2025 · 1 question · 36 markets · 5 surveys · 45 results';
  el('caption').textContent='Nine markets appear in two surveys. The ranges summarize the displayed results. Each median is paired with inflation for the listed reference month. The UK survey uses percentage bands.';
 }
 if(financial){
  const count=study.questions.reduce((n,g)=>n+g.samples.length,0);
  el('studyInfo').textContent=[study.survey_year,study.questions.length+' questions',study.number_of_countries_states+' markets',count+' results'].join(' · ');
  el('caption').textContent='Each question uses the latest available fieldwork per market. Compound interest covers 39 markets where the five-year answer was scored separately. The other questions cover 48 markets each. Wording follows OECD English templates. Expand for fieldwork dates, scoring and sample notes.';
 }
 if(groupedResponses(study)){
  const captions={
   conspiracy_2020:'Unweighted share answering probably or definitely true, calculated before rounding. Factual GT is N/A. Five countries per statement, 17 countries across the public subset.',
   gapminder_refugee_2023_report:'Share choosing the published answer from three options. The date describes the reference statistic. The report gives a combined sample of 1,632. No recent comparison has been verified for the undated host-country ranking.',
   dhs_knowledge_2020plus:'Women aged 15–49 (ever-married women in Jordan). Only English model questionnaires are used. The DHS phase is inferred for each survey. Kenya has two fertility waves. HIV results provide the share correct only. Sample sizes are weighted bases.'
  };
  el('caption').textContent=captions[study.survey_id] ||
   (study.study.includes('Climate')||study.study.includes('Childhood')?'For multi-select items the human response is the share selecting the named option. Other items show the share correct. Expand for the choices and study scoring key.':'') ||
   'Share correct includes all respondents in the denominator. Expand a country result to see the true, false and don’t know shares. Answers are keyed to the survey period.';
  el('studyInfo').textContent=[study.fieldwork_dates,study.unique_questions+' questions',study.countries+' countries',study.questions.reduce((n,g)=>n+g.samples.length,0)+' results'].join(' · ');
 }
 if(study.london_count)el('studyInfo').textContent+=' · London residents are a subgroup of the UK sample ('+study.london_count+' of '+study.unique_questions+' questions).';
 const query=el('find').value.trim().toLowerCase(),filter=el('filter').value;
 const body=el('questions');body.replaceChildren();
 for(const group of study.questions){
  if(financial||grouped){
   const samples=group.samples.filter(r=>(!statistics||!filter||r.latest_status===filter)&&[r.country,r.market_code,r.survey_name,r.question,r.topic,r.response_format,r.publication_year,r.response_option,r.respondent_group,r.target_group,r.fieldwork_start].join(' ').toLowerCase().includes(query));
   if(samples.length){
    const toggle=questionRow(body,study,{samples});
    if(query)toggle?.click();
   }
   continue;
  }
  if(inflation){
   const samples=group.samples.filter(r=>[r.country,r.market_code,r.survey_name,r.question,r.fieldwork_source_detail,r.index_type,publisher(r.fieldwork_source)].join(' ').toLowerCase().includes(query));
   if(samples.length){
    const toggle=questionRow(body,study,{samples});
    if(query)toggle?.click();
   }
   el('shown').textContent=samples.length+' of '+group.samples.length+' results';
   return;
  }
  const item=group.samples?group.samples[0]:group;
  if(!el('filter').hidden&&filter&&item.latest_status!==filter)continue;
  if(query&&!JSON.stringify(group).toLowerCase().includes(query)&&![fullQuestion(item.question),...Object.values(item),publisher(item.fieldwork_source),publisher(item.latest_source)].join(' ').toLowerCase().includes(query))continue;
  questionRow(body,study,group);
 }
 el('shown').textContent=body.querySelectorAll(':scope > tr:not(.history)').length+' of '+study.questions.length;
}
const expanded=new Set();
function refresh(){
 const selected=rows.flatMap(r=>r.children||[r]).find(r=>r.questions&&location.hash==='#study/'+encodeURIComponent(r.survey_id));
 el('inventory').hidden=!!selected;el('detail').hidden=!selected;
 if(selected){if(selected.parent)expanded.add(selected.parent);showStudy(selected);return}
 const body=el('body'),q=el('search').value.trim().toLowerCase();
 body.replaceChildren();
 let total=0;
 for(const root of rows){
  const matches=r=>Object.values(r).some(v=>typeof v==='string'&&v.toLowerCase().includes(q));
  const children=root.children||[];
  if(!matches(root)&&!children.some(matches))continue;
  total++;
  const open=expanded.has(root.study);
  for(const r of [root,...(open?children:[])]){
  const tr=body.insertRow();
  const name=tr.insertCell();
  if(r.parent)tr.className='child';
  if(r.children){
   tr.dataset.group=r.survey_id;
   const button=add(name,'button',(open?'▾ ':'▸ ')+r.study);
   button.setAttribute('aria-expanded',String(open));
   add(name,'small',r.children.length+' substudies · '+(open?'Collapse':'Expand'));
   tr.onclick=e=>{
    if(e.target.closest('a'))return;
    if(open)expanded.delete(r.study);else expanded.add(r.study);
    refresh();body.querySelector('[data-group="'+r.survey_id+'"] button').focus({preventScroll:true});
   };
  }else if(r.questions){
   const link=add(name,'a',r.study);link.href='#study/'+encodeURIComponent(r.survey_id);
   add(name,'small','View questions →');tr.dataset.link=link.hash;
   tr.onclick=e=>{if(!e.target.closest('a,button,details')&&!window.getSelection().toString())location.hash=link.hash};
  }else name.textContent=r.study;
  tr.insertCell().textContent=r.unique_questions;
  const geo=tr.insertCell();geo.textContent=r.number_of_countries_states;
  add(geo,'small',r.parent?r.country:r.country+' · '+r.countries+(r.countries==='1'?' country':' countries')+' · '+r.states_or_regions+' states/regions');
  if(r.london_count)add(geo,'small','London breakdown for '+r.london_count+' of '+r.unique_questions);
  tr.insertCell().textContent=r.survey_year;tr.insertCell().textContent=r.one_line_description;
  tr.insertCell().textContent=fullQuestion(r.example_question);
  const types=tr.insertCell();
  for(const label of r.question_type.split(' / '))add(types,'mark',label);
  add(tr.insertCell(),'mark',r.ground_truth_data_type);
  const outputs=tr.insertCell();
  for(const label of r.output_data_type.split(' / '))add(outputs,'mark',label);
  add(tr.insertCell(),'mark',r.human_ground_truth_metric);
  const sources=tr.insertCell();sources.textContent=r.ground_truth_source;
  if(r.source_url.startsWith('https://'))add(sources,'a',r.source_url.includes('github.com/')?'Archive ↗':'Study ↗').href=r.source_url;
 }
 }
 el('count').textContent=total+(total===1?' study':' studies');
}
el('search').oninput=refresh;
el('find').oninput=el('filter').onchange=()=>{el('questionFrame').scrollTop=0;refresh()};
window.onhashchange=()=>{el('find').value='';el('filter').value='';el('questionFrame').scrollTop=0;refresh();window.scrollTo(0,0)};
updateDownload();
refresh();
if(location.protocol==='http:'){
 async function poll(){
  try{
   const res=await fetch('/updates?v='+version,{cache:'no-store'});
   if(res.status===200){const data=await res.json();if(data.layout!==layout){location.reload();return}rows=data.rows;version=data.version;updateDownload();refresh()}
   else if(res.status!==204)throw Error();
   el('status').textContent='● Live · checks every 2 seconds';
  }catch{el('status').textContent='Disconnected · showing last saved data'}
  setTimeout(poll,2000);
 }poll();
}
</script></html>"""


LAYOUT = sha256(PAGE.encode()).hexdigest()


SUBSTUDIES = {
    'estimates': ('Statistical beliefs', 'Respondents estimated population shares as percentages.'),
    'allocation': ('Statistical beliefs · allocation', 'Respondents divided 100% among groups.'),
    'bands': ('Statistical beliefs · bands', 'Respondents selected a percentage band for births to foreign-born parents.'),
    'second-order': ('Second-order beliefs', 'Respondents estimated other people’s attitudes and intentions.'),
    'ranking': ('First choice', 'Respondents selected the place with the highest value. Only their first choice is scored.'),
    'comparisons': ('Comparisons', 'Respondents compared representation or relative group sizes.'),
    'claims': ('Factual claims', 'Respondents judged statements about London finances and UK asylum policy.'),
    'closest': ('Numerical knowledge', 'Respondents chose the closest value for a London statistic.'),
}


def output_labels(records):
    observed = {r['output_data_type'] for r in records}
    return ' / '.join(label for label in OUTPUT_TYPES if label in observed)


def assign_output_types(study, records):
    for row in records:
        # KCL records distinguish several tasks with the same fixed-choice format.
        label = row.get('output_data_type')
        if not label:
            fmt = row.get('response_format') or study['output_data_type']
            label = FORMAT_TYPES.get(fmt)
            if study['survey_id'] == 'conspiracy_2020' and fmt == 'Five response options':
                label = 'Ordinal scale'
        if label not in OUTPUT_TYPES:
            raise ValueError(f"Unknown output type for {row['question_id']}")
        row['output_data_type'] = label
    if study['output_data_type'] != output_labels(records):
        raise ValueError(f"Unexpected output types for {study['survey_id']}: {output_labels(records)}")


def substudies(study, records):
    result = []
    for key, (title, description) in SUBSTUDIES.items():
        groups = {}
        for r in records:
            if r['substudy'] == key:
                groups.setdefault(r['question_id'], []).append(r)
        questions = [{'samples': group} for group in groups.values()]
        items = [g[0] for g in groups.values()]
        first = items[0]
        def labels(field):
            return ' / '.join(dict.fromkeys(item[field] for item in items))
        # unit_id describes the subject of the question, not where respondents live.
        london_count = sum(any(r['population'] == 'London residents' for r in group)
                           for group in groups.values())
        dates = sorted({(i['fieldwork_start'], i['fieldwork_end']) for i in items})
        result.append(dict(study, study=title, parent=study['study'],
            survey_id=study['survey_id']+'-'+key, questions=questions,
            unique_questions=len(groups), example_question=first['question'],
            one_line_description=description, question_type=labels('question_type'),
            ground_truth_data_type=labels('ground_truth_data_type'),
            human_ground_truth_metric=labels('human_statistic'), output_data_type=output_labels(r for g in groups.values() for r in g),
            country='UK + London' if london_count else 'UK', london_count=london_count,
            countries='1', states_or_regions=str(int(bool(london_count))),
            number_of_countries_states=2 if london_count else 1,
            fieldwork_dates=', '.join(a+' – '+b for a,b in dates)))
    if sum(c['unique_questions'] for c in result) != int(study['unique_questions']):
        raise ValueError('Unexpected KCL question count')
    study['london_count'] = sum(child['london_count'] for child in result)
    return result


def annenberg_children(study, records):
    sections = [
        ('civic', 'Civic knowledge', 'Constitutional fact', 'How do US government institutions work?'),
        ('misconceptions', 'Constitutional misconceptions', 'Legal fact', 'Respondents rated claims about rights and government powers.'),
        ('political', 'Political knowledge', 'Government records', 'Which party controlled each chamber of Congress?'),
        ('statistic', 'Statistical beliefs', 'Statistic', 'How often did Supreme Court justices agree or split 8–1?'),
    ]
    children = []
    for key, title, truth, description in sections:
        groups = {}
        for r in sorted(records, key=lambda r: r['fieldwork_end'], reverse=True):
            if r['substudy'] == key:
                groups.setdefault(r['question_id'], []).append(r)
        samples = [r for group in groups.values() for r in group]
        years = sorted({r['fieldwork_start'][:4] for r in samples})
        dates = '–'.join(dict.fromkeys([years[0], years[-1]]))
        children.append(dict(study, parent=study['study'], study=title,
            survey_id=study['survey_id']+'-'+key, survey_year=dates, fieldwork_dates=dates,
            questions=[{'samples': group} for group in groups.values()],
            unique_questions=len(groups), example_question=samples[0]['question'],
            one_line_description=description, question_type=samples[0]['question_type'], ground_truth_data_type=truth,
            human_ground_truth_metric=samples[0]['human_statistic'], output_data_type=output_labels(samples),
            latest_coverage='N/A' if key in ('civic', 'misconceptions') else 'Available'))
    if sum(c['unique_questions'] for c in children) != int(study['unique_questions']):
        raise ValueError('Unexpected Annenberg question count')
    return children


def validate_wave_references(study, questions):
    """Reject missing references and future-dated replacements before rendering."""
    for row in questions:
        key = f"{study['survey_id']}/{row['question_id']}"
        if study['survey_id'] == 'conspiracy_2020':
            if (row['ground_truth_data_type'] != 'N/A' or row.get('fieldwork_answer')
                    or row.get('fieldwork_source') or not row.get('study_source')
                    or not row.get('human_response_pct')):
                raise ValueError(f'{key}: expected a survey response without a factual key')
            continue
        survey = row['ground_truth_data_type'] == 'N/A'
        prefix = 'survey' if survey else 'fieldwork'
        if survey != bool(row.get('survey_answer')):
            raise ValueError(f'{key}: inconsistent survey comparison')
        value = row.get(prefix + '_answer') or (not survey and row.get('fieldwork_pct'))
        if not value or not row.get(prefix + '_source'):
            raise ValueError(f'{key}: missing wave answer or source')
        # Earlier historical targets and ranges spanning fieldwork are valid.
        year = row.get(prefix + '_year', '')
        first = re.search(r'\b(?:19|20)\d{2}\b', year)
        end = row.get('fieldwork_end') or study['survey_year']
        nearest_january = (study['survey_id'] == 'eb_sp519_immigrant_share' and
                           row['question_id'] == 'immigrant_share_non_eu_born' and
                           end == '2021-12-03' and year == '2022')
        if first and int(first[0]) > int(end[:4]) and not nearest_january:
            raise ValueError(f'{key}: reference {year} starts after fieldwork {end}')
        if row.get('wave') and row.get('substudy') == 'political' and year != end[:4]:
            raise ValueError(f'{key}: party control must match the survey year')


def latest_oecd_results(rows):
    latest = {}
    for row in rows:
        key = row['question_id'], row['market_code']
        if key not in latest or row['fieldwork_end'] > latest[key]['fieldwork_end']:
            latest[key] = row
    return list(latest.values())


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
        required = {'question_id', 'question', 'ground_truth_data_type', 'ground_truth_refreshable',
                    'fieldwork_source', 'latest_source', 'latest_status'}
        missing = required.difference(questions[0])
        if missing:
            raise ValueError(f'{path.name} missing columns {sorted(missing)}')
        if any(not q['ground_truth_data_type'].strip() for q in questions):
            raise ValueError(f'{path.name} missing ground truth type')
        declared = set(study['question_type'].split(' / '))
        observed = {q.get('question_type') or study['question_type'] for q in questions}
        if observed != declared or not observed <= QUESTION_TYPES:
            raise ValueError(f'{path.name} has inconsistent question types: {observed}, expected {declared}')
        validate_wave_references(study, questions)
        if study['survey_id'] == 'oecd_infe':
            questions = latest_oecd_results(questions)
        assign_output_types(study, questions)
        if study['survey_id'] == 'kcl_mistaken_britain_2026':
            study['children'] = substudies(study, questions)
        elif study['survey_id'] == 'annenberg_civics':
            study['children'] = annenberg_children(study, questions)
        elif study['survey_id'] == 'inflation_perceived_2025':
            study['questions'] = [{'samples': questions}]
        elif study['survey_id'] in ('moreincommon', 'oecd_infe') or 'question_template' in questions[0]:
            groups = {}
            for sample in questions:
                groups.setdefault(sample['question_id'], []).append(sample)
            study['questions'] = [{'samples': group} for group in groups.values()]
            if len(groups) != int(study['unique_questions']):
                raise ValueError(f'Unexpected question count for {path.name}')
        else:
            study['questions'] = questions
    return rows, digest.hexdigest()


def render(*, return_page=False):
    rows, version = inventory()
    if not rows or any(None in r or None in r.values() or not r.get('survey_id') for r in rows):
        raise ValueError('Incomplete CSV')
    if len({r['survey_id'] for r in rows}) != len(rows):
        raise ValueError('Expected one row per study')
    page = PAGE.replace('__LAYOUT__', LAYOUT).replace('__HASH__', version).replace('__ROWS__', json.dumps(rows).replace('<', r'\u003c'))
    HTML.write_text(page, encoding='utf-8')
    if return_page:
        return page
    return {'version': version, 'layout': LAYOUT, 'rows': rows}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            if self.path == '/':
                payload, mime = HTML.read_bytes(), 'text/html'
            elif self.path.startswith('/references/') and self.path in {
                    '/' + row['references_file'] for row in csv.DictReader(io.StringIO(CSV.read_text()))}:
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
