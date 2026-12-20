import csv, json, os, datetime, openpyxl
D='/tmp/v2dl'; OUT='/Users/tanya/code/misperception-bench/.claude/worktrees/v2-crossnat/data/v2/inflation_perceived_2025'
os.makedirs(OUT+'/transcription', exist_ok=True)
cols=['source_id','wave','unit_type','unit_id','unit_name','item_id','h_value','h_stat','h_mean','h_median','h_n','pct_dk','t_value','t_flag','t_source','t_reference_year','truth_type','definition_match','definition_note','fieldwork_start','fieldwork_end','source_file','source_page_or_table','h_question_wording','h_band_distribution_json','h_mean_simple','t_value_alt','t_value_alt_note']
rows=[]; unver=[]
def row(**k):
    base=dict(source_id='inflation_perceived_2025', unit_type='country', item_id='perceived_inflation_12m', h_stat='median', h_mean='', h_median='', h_n='', pct_dk='', t_flag='', truth_type='official', definition_match='yes', h_band_distribution_json='', h_mean_simple='', t_value_alt='', t_value_alt_note='')
    base.update(k); rows.append(base)
# ---- ECB CES, wave 12/2025, c1020 by country; truth Eurostat HICP Dec 2025
wb=openpyxl.load_workbook(D+'/inflation/ecb_CES_aggregate_indicators.xlsx', read_only=True); ws=wb['Inflation']
ecb={}
for i,r in enumerate(ws.iter_rows(values_only=True)):
    if i and r[2]=='c1020' and r[3]=='Country' and r[0]=='12/2025': ecb[r[4]]=dict(n=r[5], mean=r[7], median=r[8])
es=json.load(open(D+'/inflation/eurostat_hicp_manr.json')); ids=es['id']; sizes=es['size']
inv={i:{v:k for k,v in es['dimension'][i]['category']['index'].items()} for i in ids}
def unflat(k):
    idx=[]
    for s in reversed(sizes): idx.append(k%s); k//=s
    return list(reversed(idx))
hicp={}
for k,v in es['value'].items():
    idx=unflat(int(k)); hicp.setdefault(inv['geo'][idx[ids.index('geo')]],{})[inv['time'][idx[ids.index('time')]]]=v
with open(OUT+'/transcription/ecb_ces_c1020_country_2025-12.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['country_code','N','mean','median','eurostat_hicp_2025-12','eurostat_hicp_2025-11']); 
    for c in sorted(ecb): w.writerow([c, ecb[c]['n'], ecb[c]['mean'], ecb[c]['median'], hicp[c]['2025-12'], hicp[c]['2025-11']])
iso_ea={'AT':('AUT','Austria'),'BE':('BEL','Belgium'),'DE':('DEU','Germany'),'EL':('GRC','Greece'),'ES':('ESP','Spain'),'FI':('FIN','Finland'),'FR':('FRA','France'),'IE':('IRL','Ireland'),'IT':('ITA','Italy'),'NL':('NLD','Netherlands'),'PT':('PRT','Portugal')}
ECB_Q='How much higher (lower) do you think prices in general are now compared with 12 months ago in the country you currently live in? Please give your best guess of the change in percentage terms. You can provide a number up to one decimal place. ___._%'
for c,(i3,name) in iso_ea.items():
    row(wave='ecb_ces_2025-12', unit_id=i3, unit_name=name, h_value=ecb[c]['median'], h_mean=ecb[c]['mean'], h_median=ecb[c]['median'], h_n=ecb[c]['n'],
        t_value=hicp[c]['2025-12'], t_flag='eurostat_hicp_manr', t_source='Eurostat prc_hicp_manr, HICP all-items annual rate of change, December 2025', t_reference_year='2025-12',
        definition_note='Open numeric perception of the change in prices in general over 12 months; truth is the HICP all-items 12-month rate for the survey month. ECB means are winsorised at the 2nd/98th percentiles; medians are interpolated (ECB CES methodology).',
        fieldwork_start='2025-12', fieldwork_end='2025-12', source_file='ecb.CES_aggregate_indicators.en.xlsx', source_page_or_table='sheet Inflation, Var c1020, Breakdown Country, wave 12/2025', h_question_wording=ECB_Q, t_value_alt=hicp[c]['2025-11'], t_value_alt_note='HICP Nov 2025')
# ---- Bank of England / Ipsos, November 2025 (fieldwork 7-10 Nov 2025), long-run.xlsx median + bands; truth ONS CPI D7G7 Nov 2025
wb=openpyxl.load_workbook(D+'/inflation/boe_long-run.xlsx', read_only=True); ws=wb['LONG-RUN']; lr=list(ws.iter_rows(values_only=True))
col=[i for i,c in enumerate(lr[3]) if isinstance(c, datetime.datetime) and (c.year,c.month)==(2025,11)][0]
bands={lr[i][0]:lr[i][col] for i in range(9,18)}; boe_med=lr[19][col]; assert lr[19][0]=='Median'
wb2=openpyxl.load_workbook(D+'/inflation/boe_detailed_results_nov2025.xlsx', read_only=True); t4=list(wb2['0004'].iter_rows(values_only=True))
assert t4[12][0]=='Unweighted base'; boe_n=t4[12][1]
ons=json.load(open(D+'/inflation/ons_cpi_d7g7.json')); onsm={m['date']:m['value'] for m in ons['months']}
with open(OUT+'/transcription/boe_ias_q1a_2025-11.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['band','pct']); [w.writerow([k,v]) for k,v in bands.items()]; w.writerow(['Median (BoE interpolated)',boe_med]); w.writerow(['Unweighted base (detailed results sheet 0004)',boe_n]); w.writerow(['ONS CPI D7G7 2025 NOV', onsm['2025 NOV']])
row(wave='boe_ias_2025-11', unit_id='GBR', unit_name='United Kingdom', h_value=round(boe_med,2), h_median=round(boe_med,2), h_n=boe_n, pct_dk=bands["Don't know"],
    t_value=float(onsm['2025 NOV']), t_flag='ons_cpi_d7g7', t_source='ONS CPI annual rate, all items (series D7G7, dataset MM23), November 2025', t_reference_year='2025-11', definition_match='approximate',
    definition_note='Banded question (nine options incl. Don\'t know); h_value is the Bank of England\'s interpolated median of the bands (long-run.xlsx row Median); full band distribution in h_band_distribution_json. Truth is the ONS CPI 12-month rate for the fieldwork month.',
    fieldwork_start='2025-11-07', fieldwork_end='2025-11-10', source_file='long-run.xlsx; detailed-results-november-2025.xlsx', source_page_or_table='LONG-RUN sheet, column Nov-2025, rows Q.1 bands and Median; detailed results sheet 0004 (unweighted base)',
    h_question_wording='Which of these options best describes how prices have changed over the last 12 months?', h_band_distribution_json=json.dumps(bands), t_value_alt=float(onsm['2025 OCT']), t_value_alt_note='ONS CPI Oct 2025 (latest published at fieldwork)')
# ---- Bank of Japan Opinion Survey, 104th (fieldwork 5 Nov - 8 Dec 2025), Q13
boj=dict(trimmed_mean=17.8, simple_mean=18.4, median=15.0, n=2017)
bis=list(csv.DictReader(open(D+'/inflation/bis_ws_long_cpi_771.csv')))
def bisv(c,m):
    v=[r['OBS_VALUE'] for r in bis if r['REF_AREA']==c and r['TIME_PERIOD']==m]; return round(float(v[0]),2) if v else None
with open(OUT+'/transcription/boj_ishiki2601_q13.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['field','value','source']); w.writerow(['Average (trimmed 0.5% tails)',17.8,'ishiki2601.pdf printed p.31, Question 13']); w.writerow(['Simple average',18.4,'same, note 1']); w.writerow(['Median',15.0,'same']); w.writerow(['Valid responses',2017,'p.1 Sample size']); w.writerow(['CPI all items y/y Nov 2025 (BIS WS_LONG_CPI, Statistics Bureau of Japan source)', bisv('JP','2025-11'), 'bis_ws_long_cpi_771.csv'])
row(wave='boj_opinion_2025-11', unit_id='JPN', unit_name='Japan', h_value=boj['median'], h_mean=boj['trimmed_mean'], h_median=boj['median'], h_n=boj['n'], h_mean_simple=boj['simple_mean'],
    t_value=bisv('JP','2025-11'), t_flag='bis_long_cpi_jp', t_source='Japan CPI all items, year-on-year, November 2025, Statistics Bureau of Japan series as redistributed in BIS WS_LONG_CPI (unit 771); direct e-Stat citation pending', t_reference_year='2025-11',
    definition_note='Q13 open numeric; the Bank reports a mean trimmed of the 0.5% tails (h_mean), the simple mean (h_mean_simple) and the median (h_value). Prices defined in Q12 note as overall prices of goods and services you purchase. Truth month = November 2025 (fieldwork 5 Nov-8 Dec 2025).',
    fieldwork_start='2025-11-05', fieldwork_end='2025-12-08', source_file='ishiki2601.pdf', source_page_or_table='Question 13 (printed p.31); sample p.1', h_question_wording='By what percent do you think prices have changed compared with one year ago? Please choose "up" or "down" and fill in the box below with a specific figure. If you think that they have been unchanged, please put a "0."', t_value_alt=bisv('JP','2025-12'), t_value_alt_note='Dec 2025 (BIS)')
# ---- Bank of Canada CSCE 2025Q4 (fieldwork 30 Oct - 18 Nov 2025), CES_C1_PERCEPTIONS; truth StatCan 18-10-0004 v41690973 Nov 2025 y/y computed from the index
lines=open(D+'/inflation/boc_CES_DEMOGRAPHICS.csv', encoding='utf-8-sig').read().splitlines(); hi=[i for i,l in enumerate(lines) if l.startswith('"date"')][0]
bc=list(csv.reader(lines[hi:])); j=bc[0].index('CES_C1_PERCEPTIONS'); boc={r[0]:r[j] for r in bc[1:] if r[j]}
sc=json.load(open(D+'/inflation/statcan_v41690973.json'))[0]['object']; pts={p['refPer'][:7]:p['value'] for p in sc['vectorDataPoint']}
def yoy(m): y=int(m[:4]); return round((pts[m]/pts[f'{y-1}{m[4:]}']-1)*100,2)
with open(OUT+'/transcription/boc_csce_perceptions.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['quarter','CES_C1_PERCEPTIONS']); [w.writerow([q,v]) for q,v in boc.items() if q>='2024Q1']; w.writerow(['StatCan v41690973 2025-11 y/y (computed from index 165.4 / 161.8)', yoy('2025-11')])
row(wave='boc_csce_2025q4', unit_id='CAN', unit_name='Canada', h_value=float(boc['2025Q4']), h_median=float(boc['2025Q4']), h_n='',
    t_value=yoy('2025-11'), t_flag='statcan_18100004_computed', t_source='Statistics Canada Table 18-10-0004-01, CPI all-items Canada (v41690973, 2002=100), 12-month change November 2025 computed from the index (165.4 vs 161.8; StatCan publishes 2.2)', t_reference_year='2025-11',
    definition_note='Open numeric perception, Bank of Canada publishes the median (series label "Perceptions about current inflation"); sample size not published per quarter (about 2,000 heads of household per the Bank\'s overview). Fieldwork 30 Oct-18 Nov 2025; truth month November 2025.',
    fieldwork_start='2025-10-30', fieldwork_end='2025-11-18', source_file='boc_CES_DEMOGRAPHICS.csv (Valet group CES_DEMOGRAPHICS)', source_page_or_table='column CES_C1_PERCEPTIONS, row 2025Q4', h_question_wording='What do you think the rate of inflation (deflation) was over the last 12 months?', t_value_alt=yoy('2025-10'), t_value_alt_note='Oct 2025 computed y/y')
# ---- BIS global household survey, March-April 2025, Q4 median by country; truth national CPI y/y March 2025 (BIS WS_LONG_CPI; Vietnam NSO)
wb=openpyxl.load_workbook(D+'/bis/bis_qt2509c_survey_dataset.xlsx', read_only=True); sd=list(wb['Survey data'].iter_rows(values_only=True))
jq=[i for i,c in enumerate(sd[1]) if c=='Q4__01'][0]; assert 'Median' in sd[3][jq]
bisq={r[0]:(r[1],r[jq]) for r in sd[5:] if r[0]}
names={'AR':('ARG','Argentina'),'AU':('AUS','Australia'),'BE':('BEL','Belgium'),'BR':('BRA','Brazil'),'CA':('CAN','Canada'),'CH':('CHE','Switzerland'),'CN':('CHN','China'),'CO':('COL','Colombia'),'DE':('DEU','Germany'),'ES':('ESP','Spain'),'FR':('FRA','France'),'GB':('GBR','United Kingdom'),'HK':('HKG','Hong Kong SAR'),'ID':('IDN','Indonesia'),'IN':('IND','India'),'IT':('ITA','Italy'),'JP':('JPN','Japan'),'KR':('KOR','South Korea'),'MX':('MEX','Mexico'),'MY':('MYS','Malaysia'),'NL':('NLD','Netherlands'),'PH':('PHL','Philippines'),'PL':('POL','Poland'),'SA':('SAU','Saudi Arabia'),'SE':('SWE','Sweden'),'SG':('SGP','Singapore'),'TH':('THA','Thailand'),'TR':('TUR','Turkey'),'US':('USA','United States'),'VN':('VNM','Vietnam'),'ZA':('ZAF','South Africa')}
with open(OUT+'/transcription/bis_q4_perceived_inflation_2025.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['country_code','classification','q4_median_perceived_inflation','cpi_yoy_2025-03','cpi_yoy_2025-04','cpi_source'])
    for c in sorted(bisq):
        a,b=bisv(c,'2025-03'),bisv(c,'2025-04')
        if c=='VN': a,b,src=3.13,None,'NSO Vietnam release (nso.gov.vn/?p=55833): March 2025 CPI +3.13% vs same period last year'
        else: src='BIS WS_LONG_CPI unit 771'
        w.writerow([c,bisq[c][0],bisq[c][1],a,b,src])
for c,(cls,med) in sorted(bisq.items()):
    i3,name=names[c]
    if c=='VN': t,alt,flag,src=3.13,'','nso_vietnam_release','National Statistics Office of Vietnam, CPI March 2025, +3.13% over the same period of the previous year (release nso.gov.vn/?p=55833)'
    else: t,alt,flag,src=bisv(c,'2025-03'),bisv(c,'2025-04'),'bis_long_cpi','National CPI all items, year-on-year, March 2025, as redistributed in BIS WS_LONG_CPI (unit 771; national statistical office source)'
    row(wave='bis_household_2025-03', unit_id=i3, unit_name=name, h_value=med, h_median=med, h_n='',
        t_value=t, t_flag=flag, t_source=src, t_reference_year='2025-03',
        definition_note='Open numeric ("[...] %"); BIS publishes the median across respondents (integer). Online Cint panel, about 1,000 respondents per country aged 18-70, quotas on age and gender; exact n per country not published. Fieldwork March-April 2025; truth month March 2025 with April in t_value_alt.'+(' Argentina and Turkey are excluded from the article\'s own pooled analysis because of their inflation levels.' if c in ('AR','TR') else ''),
        fieldwork_start='2025-03', fieldwork_end='2025-04', source_file='statistics-qt2509c-survey-dataset_1.xlsx', source_page_or_table='sheet Survey data, column Q4__01 (Median value across respondents)', h_question_wording='Over the last 12 months, what do you believe the rate of inflation has been in your country? [...] %', t_value_alt=alt, t_value_alt_note='April 2025 (BIS)' if alt!='' else '')
with open(OUT+'/pairs.csv','w',newline='') as f:
    w=csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)
hv=[float(r['h_value']) for r in rows]; tv=[float(r['t_value']) for r in rows]
print(f'VALIDATION: rows={len(rows)} units={len(set(r["unit_id"] for r in rows))} waves={len(set(r["wave"] for r in rows))} items=1')
print(f'  per wave rows: {dict((w,sum(1 for r in rows if r["wave"]==w)) for w in dict.fromkeys(r["wave"] for r in rows))}')
print(f'  h_value range {min(hv)}-{max(hv)}; t_value range {min(tv)}-{max(tv)}; blank t: {sum(1 for r in rows if r["t_value"] in ("",None))}; t<=-1 (log1p undefined): {sum(1 for x in tv if x<=-1)}')
print(f'  h_mean present: {sum(1 for r in rows if r["h_mean"]!="")}; h_n present: {sum(1 for r in rows if r["h_n"]!="")}; H below T: {[r["unit_id"]+"/"+r["wave"] for r in rows if float(r["h_value"])<float(r["t_value"])]}')
print(f'  median gap (H-T) across rows: {sorted(h-t for h,t in zip(hv,tv))[len(rows)//2]:.1f}')
