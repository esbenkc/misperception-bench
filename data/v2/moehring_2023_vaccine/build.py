import csv, json, collections, os
SD='/tmp/v2dl/moehring/sd/Source Data'
OUT='/Users/tanya/code/misperception-bench/.claude/worktrees/v2-crossnat/data/v2/moehring_2023_vaccine'
os.makedirs(OUT+'/transcription', exist_ok=True)
def num(s): return float(s.replace(',','.'))
# pass 1: mapping recorded in data/candidates/search/domain_demography_health.md (earlier session, read from the figure pages)
# (Fig.1 panel order as that session's table implies: Malaysia, Colombia, Pakistan, Argentina in panels 12-15)
fig1_pass1=['France','Poland','United States','Romania','Philippines','Japan','Indonesia','Egypt','Turkey','Germany','Nigeria','Malaysia','Colombia','Pakistan','Argentina','Italy','Bangladesh','United Kingdom','Brazil','Mexico','Thailand','India','Vietnam']
# pass 2: this session's reading of the rendered page 2 (300 dpi crop), left to right
fig1_pass2=['France','Poland','United States','Romania','Philippines','Japan','Indonesia','Egypt','Turkey','Germany','Nigeria','Argentina','Malaysia','Colombia','Pakistan','Italy','Bangladesh','United Kingdom','Brazil','Mexico','Thailand','India','Vietnam']
# Fig. 2 ridgelines, y=1 (bottom) .. y=23 (top); pass 1 from the search note, pass 2 from the rendered page 3
fig2_pass1=['France','Philippines','Egypt','Turkey','Poland','Romania','Japan','Indonesia','Nigeria','United States','Argentina','Colombia','Germany','Pakistan','Malaysia','India','Thailand','Italy','Mexico','Brazil','Bangladesh','United Kingdom','Vietnam']
fig2_pass2=list(fig2_pass1)  # independent reading agreed on all 23 positions
# --- FigureS3a (shares shown to respondents), version 11
s3=list(csv.DictReader(open(SD+'/Supplementary Information/FigureS3a.csv')))
shown={}
for r in s3:
    if r['behavior']=='vaccine' and r['survey_response_information_version']=='11':
        shown.setdefault(r['country_pre'],{})[r['group']]=int(r['value'])
assert len(shown)==23
with open(OUT+'/transcription/figS3a_vaccine_version11.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['country','narrow_yes_pct','broad_yes_plus_dk_pct'])
    for c in sorted(shown): w.writerow([c, shown[c]['Narrow'], shown[c]['Broad']])
# --- Figure 1: per panel, wave-19 No/DK/Yes shares and the Oct 2020-Mar 2021 (waves 7-19) mean
f1=list(csv.DictReader(open(SD+'/Figure1.txt', encoding='utf-8'), delimiter=';'))
byp=collections.defaultdict(dict)
for r in f1: byp[(int(r['PANEL']), int(r['x']))][int(r['group'])]=num(r['ymax'])-num(r['ymin'])
fig1={}
with open(OUT+'/transcription/fig1_panel_shares.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['panel','country_pass1','country_pass2','wave','no_pct','dk_pct','yes_pct'])
    for p in range(1,24):
        for x in range(1,20):
            g=byp[(p,x)]; w.writerow([p, fig1_pass1[p-1], fig1_pass2[p-1], x]+[round(100*g[k],2) for k in (1,2,3)])
        w19=byp[(p,19)]; per=[byp[(p,x)] for x in range(7,20)]
        fig1[fig1_pass2[p-1]]=dict(yes19=round(100*w19[3],1), dk19=round(100*w19[2],1), no19=round(100*w19[1],1),
            yes_mean_w7_19=round(100*sum(g[3] for g in per)/len(per),1), dk_mean_w7_19=round(100*sum(g[2] for g in per)/len(per),1))
# --- Figure 2: belief histograms (5-point bins), dedup the ridgeline's duplicated bin rows
f2=list(csv.DictReader(open(SD+'/Figure2.txt', encoding='utf-8'), delimiter=';'))
bins=collections.defaultdict(dict)
for r in f2:
    if r['x']=='NA' or r['count']=='0': continue
    bins[int(r['y'])][(num(r['xmin']),num(r['xmax']))]=num(r['count'])
fig2={}
with open(OUT+'/transcription/fig2_belief_bins.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['y','country_pass1','country_pass2','bin_lower','bin_upper','weighted_count'])
    for y in range(1,24):
        b=bins[y]; tot=sum(b.values())
        for (lo,hi),c in sorted(b.items()): w.writerow([y, fig2_pass1[y-1], fig2_pass2[y-1], lo, hi, round(c,3)])
        mean=sum(((lo+hi)/2)*c for (lo,hi),c in b.items())/tot
        # bin-interpolated median
        cum=0; med=None
        for (lo,hi),c in sorted(b.items()):
            if cum+c>=tot/2: med=lo+(hi-lo)*((tot/2-cum)/c); break
            cum+=c
        fig2[fig2_pass2[y-1]]=dict(mean=round(mean,1), median=round(med,1), n=round(tot))
# mapping record
with open(OUT+'/transcription/figure_country_mapping_two_pass.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['figure','position','pass1_search_note','pass2_rendered_page','agree','resolution'])
    for i,(a,b) in enumerate(zip(fig1_pass1,fig1_pass2),1):
        w.writerow(['Fig1_panel',i,a,b,a==b,'' if a==b else 'pass2 (label order on the rendered page; FigureS3a v11 narrow shares consistent with pass2 only)'])
    for i,(a,b) in enumerate(zip(fig2_pass1,fig2_pass2),1): w.writerow(['Fig2_y',i,a,b,a==b,''])
iso={'Argentina':'ARG','Bangladesh':'BGD','Brazil':'BRA','Colombia':'COL','Egypt':'EGY','France':'FRA','Germany':'DEU','India':'IND','Indonesia':'IDN','Italy':'ITA','Japan':'JPN','Malaysia':'MYS','Mexico':'MEX','Nigeria':'NGA','Pakistan':'PAK','Philippines':'PHL','Poland':'POL','Romania':'ROU','Thailand':'THA','Turkey':'TUR','United Kingdom':'GBR','United States':'USA','Vietnam':'VNM'}
cols=['source_id','wave','unit_type','unit_id','unit_name','item_id','h_value','h_stat','h_mean','h_median','h_n','pct_dk','t_value','t_flag','t_source','t_reference_year','truth_type','definition_match','definition_note','fieldwork_start','fieldwork_end','source_file','source_page_or_table','t_value_broad_yes_plus_dk','t_value_fig1_wave19_yes','pct_dk_truth_question_wave19','t_value_fig1_waves7_19_mean_yes']
rows=[]
for c in sorted(iso, key=lambda c: iso[c]):
    rows.append(dict(source_id='moehring_2023_vaccine', wave='mit_fb_covid_2020_21', unit_type='country', unit_id=iso[c], unit_name=c,
        item_id='covid_vaccine_community_acceptance_perceived', h_value=fig2[c]['mean'], h_stat='mean', h_mean=fig2[c]['mean'], h_median=fig2[c]['median'], h_n=fig2[c]['n'], pct_dk='',
        t_value=shown[c]['Narrow'], t_flag='figS3a_v11_narrow_yes', t_source='Same survey: weighted share answering Yes to "If a vaccine for COVID-19 becomes available, would you choose to get vaccinated?" as shown to respondents in the last information version (FigureS3a.csv, version 11)',
        t_reference_year='2021', truth_type='same_survey', definition_match='approximate',
        definition_note='Belief item asks about "100 people in your community"; truth is the country-wide weighted Yes share of the same survey (narrow definition). Broad definition (Yes plus Don\'t know) kept in t_value_broad_yes_plus_dk; Figure 1 wave-19 (March 2021) Yes share and the mean over waves 7-19 (Oct 2020-Mar 2021) kept for comparison. h_mean is computed from Figure 2\'s 5-point bins at bin midpoints (approximation; heaping at round numbers makes the true mean slightly lower). h_n is the weighted count behind the histogram.',
        fieldwork_start='2020-10', fieldwork_end='2021-03', source_file='41467_2022_35052_MOESM4_ESM.zip (Source Data/Figure2.txt; Supplementary Information/FigureS3a.csv; Figure1.txt)', source_page_or_table='Fig. 2 (paper p.3) histogram data; Supplementary Fig. S3a version 11; Fig. 1 (paper p.2)',
        t_value_broad_yes_plus_dk=shown[c]['Broad'], t_value_fig1_wave19_yes=fig1[c]['yes19'], pct_dk_truth_question_wave19=fig1[c]['dk19'], t_value_fig1_waves7_19_mean_yes=fig1[c]['yes_mean_w7_19']))
with open(OUT+'/pairs.csv','w',newline='') as f:
    w=csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)
hv=[r['h_value'] for r in rows]; tv=[r['t_value'] for r in rows]
print(f'VALIDATION: rows={len(rows)} units={len(set(r["unit_id"] for r in rows))} items=1')
print(f'  h_value range {min(hv)}-{max(hv)}; t_value range {min(tv)}-{max(tv)}; blank t: {sum(1 for r in rows if r["t_value"]=="")}; outside [0,100]: {sum(1 for x in hv+tv if x<0 or x>100)}')
print(f'  H above T (narrow): {[r["unit_id"] for r in rows if r["h_value"]>r["t_value"]]}')
print(f'  |FigureS3a v11 narrow - Fig1 waves7-19 mean Yes| max: {max(abs(r["t_value"]-r["t_value_fig1_waves7_19_mean_yes"]) for r in rows):.1f}; mean signed (v11 - period mean): {sum(r["t_value"]-r["t_value_fig1_waves7_19_mean_yes"] for r in rows)/len(rows):.1f}')
print(f'  Fig1 panel mapping: pass1 vs pass2 disagree on {sum(a!=b for a,b in zip(fig1_pass1,fig1_pass2))} panels; Fig2 y mapping disagree on {sum(a!=b for a,b in zip(fig2_pass1,fig2_pass2))}')
for c in ['Argentina','Malaysia','Colombia','Pakistan']:
    print(f'  check {c}: v11 narrow {shown[c]["Narrow"]}, Fig1 wave19 Yes (pass2 mapping) {fig1[c]["yes19"]}, waves7-19 mean {fig1[c]["yes_mean_w7_19"]}')
