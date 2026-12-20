import re, csv, json, subprocess, sys, os, collections
SI='/tmp/v2dl/andre/andre2024_SI.pdf'
OUT='/Users/tanya/code/misperception-bench/.claude/worktrees/v2-crossnat/data/v2/andre_2024_climate_wtp'
os.makedirs(OUT+'/transcription', exist_ok=True)
def text(mode):
    return subprocess.run(['pdftotext',mode,SI,'-'],capture_output=True,text=True).stdout
NUM=r'(-?\d+\.\d)'
def parse_table(txt, title_re, ncols, stop_re):
    """Collect rows 'Country  n1 n2 ... ' between every occurrence of title_re and the Notes line."""
    rows=[]; inside=False
    for line in txt.splitlines():
        if re.search(title_re, line): inside=True; continue
        if inside and re.search(stop_re, line): inside=False; continue
        if not inside: continue
        m=re.match(r'^\s*([A-Z][A-Za-z .\-]+?)\s+('+r'\s+'.join([r'(?:'+NUM+r'|–)']*ncols)+r')\s*$', line)
        if m:
            vals=re.split(r'\s+', m.group(2).strip())
            rows.append([m.group(1).strip()]+vals)
    return rows
def run(mode):
    t=text(mode)
    s4=parse_table(t, r'Table S4: National averages', 5, r'^\s*Notes:')
    s12=parse_table(t, r'Table S12: National averages for WTC and perceived WTC', 2, r'^\s*Notes:')
    s17=parse_table(t, r'Table S17: Share of missing data by country', 4, r'^\s*Notes:')
    return s4, s12, s17
p1=run('-layout'); p2=run('-raw')
names=['table_s4','table_s12','table_s17']
disagree=0; all_ok=True
for name,a,b in zip(names,p1,p2):
    da={r[0]:r[1:] for r in a}; db={r[0]:r[1:] for r in b}
    keys=sorted(set(da)|set(db))
    with open(f'{OUT}/transcription/{name}_pass1_layout.csv','w',newline='') as f:
        w=csv.writer(f); w.writerow(['country']+[f'col{i+1}' for i in range(len(a[0])-1)]); w.writerows(a)
    with open(f'{OUT}/transcription/{name}_pass2_raw.csv','w',newline='') as f:
        w=csv.writer(f); w.writerow(['country']+[f'col{i+1}' for i in range(len(b[0])-1)]); w.writerows(b)
    for k in keys:
        if da.get(k)!=db.get(k): disagree+=1; print('DISAGREE',name,k,da.get(k),db.get(k))
    print(name,'pass1 rows',len(a),'pass2 rows',len(b),'countries',len(keys))
print('cells disagreeing:',disagree)
s4={r[0]:r[1:] for r in p1[0]}; s12={r[0]:r[1:] for r in p1[1]}; s17={r[0]:r[1:] for r in p1[2]}
for d in (s4,s12,s17): d.pop('World',None)
assert len(s4)==125 and len(s12)==125 and len(s17)==125, (len(s4),len(s12),len(s17))
assert set(s4)==set(s12)==set(s17)
iso={'Afghanistan':'AFG','Albania':'ALB','Algeria':'DZA','Argentina':'ARG','Armenia':'ARM','Australia':'AUS','Austria':'AUT','Bangladesh':'BGD','Belgium':'BEL','Benin':'BEN','Bolivia':'BOL','Bosnia Herzegovina':'BIH','Botswana':'BWA','Brazil':'BRA','Bulgaria':'BGR','Burkina Faso':'BFA','Cambodia':'KHM','Cameroon':'CMR','Canada':'CAN','Chile':'CHL','China':'CHN','Colombia':'COL','Congo Brazzaville':'COG','Costa Rica':'CRI','Croatia':'HRV','Cyprus':'CYP','Czech Republic':'CZE','Denmark':'DNK','Dominican Republic':'DOM','Ecuador':'ECU','Egypt':'EGY','El Salvador':'SLV','Estonia':'EST','Finland':'FIN','France':'FRA','Gabon':'GAB','Georgia':'GEO','Germany':'DEU','Ghana':'GHA','Greece':'GRC','Guatemala':'GTM','Guinea':'GIN','Honduras':'HND','Hong Kong':'HKG','Hungary':'HUN','Iceland':'ISL','India':'IND','Indonesia':'IDN','Iran':'IRN','Iraq':'IRQ','Ireland':'IRL','Israel':'ISR','Italy':'ITA','Ivory Coast':'CIV','Jamaica':'JAM','Japan':'JPN','Jordan':'JOR','Kazakhstan':'KAZ','Kenya':'KEN','Kosovo':'XKX','Kyrgyzstan':'KGZ','Laos':'LAO','Latvia':'LVA','Lebanon':'LBN','Lithuania':'LTU','Madagascar':'MDG','Malawi':'MWI','Malaysia':'MYS','Mali':'MLI','Malta':'MLT','Mauritius':'MUS','Mexico':'MEX','Moldova':'MDA','Mongolia':'MNG','Morocco':'MAR','Mozambique':'MOZ','Myanmar':'MMR','Namibia':'NAM','Nepal':'NPL','Netherlands':'NLD','New Zealand':'NZL','Nicaragua':'NIC','Nigeria':'NGA','North Macedonia':'MKD','Norway':'NOR','Pakistan':'PAK','Panama':'PAN','Paraguay':'PRY','Peru':'PER','Philippines':'PHL','Poland':'POL','Portugal':'PRT','Romania':'ROU','Russia':'RUS','Saudi Arabia':'SAU','Senegal':'SEN','Serbia':'SRB','Sierra Leone':'SLE','Singapore':'SGP','Slovakia':'SVK','Slovenia':'SVN','South Africa':'ZAF','South Korea':'KOR','Spain':'ESP','Sri Lanka':'LKA','Sweden':'SWE','Switzerland':'CHE','Taiwan':'TWN','Tajikistan':'TJK','Tanzania':'TZA','Thailand':'THA','Togo':'TGO','Tunisia':'TUN','Turkey':'TUR','Uganda':'UGA','Ukraine':'UKR','United Arab Emirates':'ARE','United Kingdom':'GBR','United States':'USA','Uruguay':'URY','Uzbekistan':'UZB','Venezuela':'VEN','Vietnam':'VNM','Zambia':'ZMB','Zimbabwe':'ZWE'}
missing=[c for c in s4 if c not in iso]; assert not missing, missing
assert len(set(iso.values()))==len(iso)
cols=['source_id','wave','unit_type','unit_id','unit_name','item_id','h_value','h_stat','h_mean','h_median','h_n','pct_dk','t_value','t_flag','t_source','t_reference_year','truth_type','definition_match','definition_note','fieldwork_start','fieldwork_end','source_file','source_page_or_table','h_mean_table_s4','t_value_table_s4','pct_dk_truth_question']
rows=[]
for c in sorted(s4, key=lambda c: iso[c]):
    wtc12, bel12 = s12[c]; wtc4, norms4, pol4, bel4, maj4 = s4[c]; miss_wtc, miss_norm, miss_pol, miss_bel = s17[c]
    rows.append(dict(source_id='andre_2024_climate_wtp', wave='gwp_2021_22', unit_type='country', unit_id=iso[c], unit_name=c,
        item_id='climate_wtc1pct_perceived_share', h_value=bel12, h_stat='mean', h_mean=bel12, h_median='', h_n='', pct_dk=miss_bel,
        t_value=wtc12, t_flag='si_table_s12_same_respondents', t_source='Same survey: weighted share answering Yes to the 1%-of-income question among respondents with non-missing answers to both questions (SI Table S12)',
        t_reference_year='2021-2022', truth_type='same_survey', definition_match='yes',
        definition_note='Belief question asks how many of 100 other respondents in the country are willing to contribute at least 1%; truth is the weighted Yes share on the same willingness question in the same sample (Gallup sampling weights). Table S12 restricts both to respondents with non-missing answers to both questions; Table S4 (all respondents per question) kept in h_mean_table_s4 and t_value_table_s4.',
        fieldwork_start='2021', fieldwork_end='2022', source_file='andre2024_SI.pdf', source_page_or_table='Table S12 (pp. S15-S17); Table S4 (pp. S4-S6); Table S17 (pp. S31-S33)',
        h_mean_table_s4=bel4, t_value_table_s4=wtc4, pct_dk_truth_question=miss_wtc))
with open(OUT+'/pairs.csv','w',newline='') as f:
    w=csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)
# validation
hv=[float(r['h_value']) for r in rows]; tv=[float(r['t_value']) for r in rows]
print(f'VALIDATION: rows={len(rows)} units={len(set(r["unit_id"] for r in rows))} items=1')
print(f'  h_value range {min(hv)}-{max(hv)}; t_value range {min(tv)}-{max(tv)}; blank t_value: {sum(1 for r in rows if r["t_value"]=="")}; outside [0,100]: {sum(1 for x in hv+tv if x<0 or x>100)}')
print(f'  countries where H > T: {sum(1 for h,t in zip(hv,tv) if h>t)} of {len(rows)}; mean gap (T-H) {sum(t-h for h,t in zip(hv,tv))/len(rows):.1f}')
print(f'  pct_dk (belief missing share) range {min(float(r["pct_dk"]) for r in rows)}-{max(float(r["pct_dk"]) for r in rows)}')
print(f'  S12 vs S4 |diff| max: H {max(abs(float(r["h_value"])-float(r["h_mean_table_s4"])) for r in rows):.1f}, T {max(abs(float(r["t_value"])-float(r["t_value_table_s4"])) for r in rows):.1f}')
