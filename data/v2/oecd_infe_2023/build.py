import csv, json, os, openpyxl
D='/tmp/v2dl/oecd'; OUT='/Users/tanya/code/misperception-bench/.claude/worktrees/v2-crossnat/data/v2/oecd_infe_2023'
os.makedirs(OUT+'/transcription', exist_ok=True)
wb=openpyxl.load_workbook(D+'/Financial_Literacy_Survey_Adults_Annex_D.xlsx', read_only=True, data_only=True)
rows=list(wb['Table 2.7'].iter_rows(values_only=True)); hdr=rows[5]
data={}
for r in rows[6:]:
    if r[0] in (None,'Overall Average','OECD Average','Notes:') or (r[0] and str(r[0]).startswith(('This table','Indonesia did','Malta did','Croatia and','The samples','The results'))): continue
    if r[0]: data[str(r[0]).strip()]={hdr[i]:r[i] for i in range(1,9)}
assert len(data)==39, len(data)
with open(OUT+'/transcription/annex_d_table_2_7.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['country']+list(hdr[1:9]))
    for c in data: w.writerow([c]+[data[c][h] for h in hdr[1:9]])
# Annex A (PDF text layer, read 2026-11-25; second reading = the 2026-11-25 search note for the 22 countries it lists)
annexA={'Albania':('2023-06-10','2023-06-29',1000,''),'Brazil':('2023-03-13','2023-04-10',2000,''),'Cambodia':('2023-07-08','2023-07-26',1000,''),'Chile':('2023-04-29','2023-06-23',1212,''),'Costa Rica':('2023-06-07','2023-07-11',1170,''),'Croatia':('2023-03-02','2023-03-21',1000,'QK7_1alt and QK7_3alt alternative wording'),'Cyprus':('2023-06-27','2023-08-01',1255,''),'Estonia':('2023-04-05','2023-05-03',1119,''),'Finland':('2023-01-25','2023-02-06',1806,''),'France':('2023-06-01','2023-06-20',2176,''),'Germany':('2022-09-19','2022-10-18',1000,''),'Greece':('2022-06-28','2022-07-25',1507,''),'Hong Kong (China)':('2022-08-18','2022-09-02',1056,''),'Hungary':('2022-07-14','2022-08-06',1000,''),'Indonesia':('2022-07-29','2022-09-16',1000,'did not ask QK7_3'),'Ireland':('2022-12-16','2023-03-01',1505,''),'Italy':('2023-02-17','2023-03-27',4862,''),'Jordan':('2023-02-26','2023-03-21',3536,'CONVENIENCE SAMPLE: visitors of the Central Bank of Jordan website, students and academic staff in several universities, and customers of banks and non-banking financial institutions (Annex A); not representative'),'Korea':('2022-08-29','2022-11-30',2400,''),'Latvia':('2022-10-04','2022-11-03',1007,''),'Lithuania':('2023-03-16','2023-04-25',1068,''),'Luxembourg':('2022-12-15','2022-12-30',1017,''),'Malaysia':('2021-10','2021-12',3007,'2021 survey with the 2018 Toolkit'),'Malta':('2023-06','2023-07',1005,'did not ask QK7_1, QK7_2, QK7_3'),'Mexico':('2022-12','2022-12',2060,'sample representative of cities with over 50,000 inhabitants'),'Netherlands':('2022-11-22','2022-12-05',1050,''),'Panama':('2022-03-30','2022-04-29',1200,''),'Paraguay':('2022-07-08','2022-07-31',1200,''),'Peru':('2022-12-10','2022-12-29',1200,''),'Philippines':('2023-08-03','2023-09-14',1000,''),'Poland':('2023-01-23','2023-02-13',1000,''),'Portugal':('2023-01-06','2023-02-13',1473,''),'Romania':('2023-01-31','2023-02-21',1005,''),'Saudi Arabia':('2022-11-13','2023-02-04',2059,'sample representative of the urban and semi-urban population'),'Spain':('2021-11-02','2022-07-23',7764,'2021 survey with the 2018 Toolkit'),'Sweden':('2022-11-05','2022-12-15',1007,''),'Thailand':('2022-10','2022-12',12402,'timing given as Q4 2022'),'Uruguay':('2022-04-22','2022-05-26',1200,''),'Yemen':('2023-03-11','2023-04-01',1000,'QK7_1alt and QK7_3alt alternative wording')}
assert set(annexA)==set(data), set(annexA)^set(data)
searchnote_n={'Brazil':2000,'France':2176,'Germany':1000,'Greece':1507,'Hong Kong (China)':1056,'Hungary':1000,'Indonesia':1000,'Ireland':1505,'Italy':4862,'Korea':2400,'Latvia':1007,'Lithuania':1068,'Luxembourg':1017,'Finland':1806,'Estonia':1119,'Cyprus':1255,'Croatia':1000,'Chile':1212,'Costa Rica':1170,'Cambodia':1000,'Albania':1000,'Jordan':3536}
assert all(annexA[c][2]==n for c,n in searchnote_n.items())
with open(OUT+'/transcription/annex_a_sample_two_pass.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['country','fieldwork_start','fieldwork_end','n_pass1_pdf_text','n_pass2_search_note','agree','sample_note'])
    for c in annexA: w.writerow([c, annexA[c][0], annexA[c][1], annexA[c][2], searchnote_n.get(c,''), annexA[c][2]==searchnote_n[c] if c in searchnote_n else 'single_reading', annexA[c][3]])
iso={'Albania':'ALB','Brazil':'BRA','Cambodia':'KHM','Chile':'CHL','Costa Rica':'CRI','Croatia':'HRV','Cyprus':'CYP','Estonia':'EST','Finland':'FIN','France':'FRA','Germany':'DEU','Greece':'GRC','Hong Kong (China)':'HKG','Hungary':'HUN','Indonesia':'IDN','Ireland':'IRL','Italy':'ITA','Jordan':'JOR','Korea':'KOR','Latvia':'LVA','Lithuania':'LTU','Luxembourg':'LUX','Malaysia':'MYS','Malta':'MLT','Mexico':'MEX','Netherlands':'NLD','Panama':'PAN','Paraguay':'PRY','Peru':'PER','Philippines':'PHL','Poland':'POL','Portugal':'PRT','Romania':'ROU','Saudi Arabia':'SAU','Spain':'ESP','Sweden':'SWE','Thailand':'THA','Uruguay':'URY','Yemen':'YEM'}
ITEMS=[
 ('oecd_qk3_time_value_money','Time value of money','QK3','Five brothers are going to be given a gift of $1,000 in total to share between them. Now imagine that the brothers have to wait for one year to get their share of the $1,000 and inflation stays at <current rate of inflation in country> percent. In one year\'s time will they be able to buy:','Less than they could buy today (or: it depends on the types of things they want to buy, if mentioned spontaneously)','Annex C scoring: 1 for correct response [c, less than they could buy today; or d, it depends on the types of things that they want to buy if mentioned spontaneously]'),
 ('oecd_qk4_interest_on_loan','Interest on a loan','QK4','You lend $25 to a friend one evening and he gives you $25 back the next day. How much interest has he paid on this loan?','Nothing / zero','Annex C scoring: 1 for correct response [Nothing, zero, "he didn\'t"]'),
 ('oecd_qk5_simple_interest','Simple interest calculation','QK5','Imagine that someone put $100 into a tax-free savings account with a guaranteed interest rate of 2% per year. They don\'t make any further payments into this account, and they don\'t withdraw any money. How much would be in the account at the end of the first year once the interest payment is made?','102','Annex C scoring: 1 for correct response (102); arithmetic: 100 x 1.02 = 102'),
 ('oecd_qk6_compound_interest','Compound interest calculation','QK6','How much would be in the account at the end of five years?','More than $110','Annex C scoring: 1 for correct response to QK6 [a. more than $110]; arithmetic: 100 x 1.02^5 = 110.41. Table 2.7 column is the unconditional share correct on QK6 (the knowledge score additionally requires QK5 correct; that conditional share is a separate column not used here)'),
 ('oecd_qk7_1_risk_return','Risk and return','QK7_1','True or False: An investment with a high return is likely to be high risk.','True','Annex C scoring: 1 for a correct response [1/True]. Croatia and Yemen used the alternatively worded QK7_1alt'),
 ('oecd_qk7_2_inflation_definition','Definition of inflation','QK7_2','True or False: High inflation means that the cost of living is increasing rapidly.','True','Annex C scoring: 1 for a correct response [1/True]'),
 ('oecd_qk7_3_risk_diversification','Risk diversification','QK7_3','True or False: It is usually possible to reduce the risk of investing in the stock market by buying a wide range of stocks and shares.','True','Annex C scoring: 1 for a correct response [1/True]. Croatia and Yemen used the alternatively worded QK7_3alt; Indonesia and Malta did not ask it'),
]
cols=['source_id','wave','country_iso3','country_name','item_id','question_wording','options','pct_per_option','pct_dk','pct_correct','public_majority_option','truth_option','truth_source','truth_note','fieldwork_start','fieldwork_end','n_country','source_file','source_page_or_sheet','sample_note','truth_answer_text']
out=[]; skipped=[]
for c in sorted(data, key=lambda c: iso[c]):
    fs,fe,n,note=annexA[c]
    for item_id,colname,code,wording,truth,tnote in ITEMS:
        v=data[c][colname]
        if not isinstance(v,(int,float)): skipped.append((c,item_id,str(v).strip())); continue
        pc=round(float(v),1)
        maj='correct' if pc>50 else ('not_correct' if pc<50 else 'no_majority')
        tn=tnote
        if c in ('Croatia','Yemen') and code in ('QK7_1','QK7_3'): tn+='; THIS COUNTRY used the alternative wording (Annex D note)'
        out.append(dict(source_id='oecd_infe_2023', wave='oecd_infe_2022_23', country_iso3=iso[c], country_name=c, item_id=item_id, question_wording=wording,
            options=json.dumps(['correct','not_correct']), pct_per_option=json.dumps({'correct':pc,'not_correct':round(100-pc,1)}), pct_dk='', pct_correct=pc, public_majority_option=maj,
            truth_option='correct', truth_answer_text=truth, truth_source='Deterministic: correct answer per OECD/INFE 2022 Toolkit scoring as reproduced in the report Annex C (pp. 67-68)', truth_note=tn,
            fieldwork_start=fs, fieldwork_end=fe, n_country=n, source_file='Financial Literacy Survey Adults_Annex D.xlsx', source_page_or_sheet='sheet Table 2.7, column "%s"'%colname, sample_note=note))
with open(OUT+'/pairs_categorical.csv','w',newline='') as f:
    w=csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(out)
with open(OUT+'/unverified.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['country','item_id','reason'])
    for c,i,v in skipped: w.writerow([c,i,'Table 2.7 prints "%s": question not asked in this country (Annex D notes)'%v])
pcs=[r['pct_correct'] for r in out]
print(f'VALIDATION: rows={len(out)} countries={len(set(r["country_iso3"] for r in out))} items={len(set(r["item_id"] for r in out))}; skipped (not asked) {len(skipped)}: {skipped}')
print(f'  pct_correct range {min(pcs)}-{max(pcs)}; outside [0,100]: {sum(1 for x in pcs if x<0 or x>100)}; blank truth_option: {sum(1 for r in out if not r["truth_option"])}')
print(f'  rows per item: {dict((i,sum(1 for r in out if r["item_id"]==i)) for i,*_ in ITEMS)}')
print(f'  inheritance test cases (majority not_correct): {sum(1 for r in out if r["public_majority_option"]=="not_correct")}; by item: {dict((i,sum(1 for r in out if r["item_id"]==i and r["public_majority_option"]=="not_correct")) for i,*_ in ITEMS)}')
print(f'  Jordan rows flagged convenience sample: {sum(1 for r in out if r["country_iso3"]=="JOR" and "CONVENIENCE" in r["sample_note"])}')
avg={i:sum(r['pct_correct'] for r in out if r['item_id']==i)/sum(1 for r in out if r['item_id']==i) for i,*_ in ITEMS}
print('  unweighted item means vs report text (84 inflation, 84 loan, 63 time value, 77 risk-return, 42 compound): '+', '.join(f'{k.split("_",2)[2]} {v:.0f}' for k,v in avg.items()))
