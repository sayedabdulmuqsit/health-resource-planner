"""Run:  python test_dashboard.py [data_folder] [index.html]
Needs: pip install pandas numpy   and Node.js (for the page test)."""
import sys,re,json,subprocess,os
import pandas as pd,numpy as np
folder=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','data')
page=sys.argv[2] if len(sys.argv)>2 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','docs','index.html')
rd=lambda f:pd.read_csv(os.path.join(folder,f),encoding='utf-8-sig')
C,D,S,P,W=rd('country.csv'),rd('date.csv'),rd('health_system.csv'),rd('fact_health_performance.csv'),rd('workforce.csv')
html=open(page,encoding='utf-8').read()
fails=[]
def t(name,cond):
    print(('PASS  ' if cond else 'FAIL  ')+name)
    if not cond: fails.append(name)
# 1 data integrity
t('row counts 32/28/212/5936/1484',(len(C),len(D),len(S),len(P),len(W))==(32,28,212,5936,1484))
t('no missing values',sum(x.isna().sum().sum() for x in (C,D,S,P,W))==0)
t('no duplicate region-quarter rows',not P.duplicated(['system_id','date_id']).any())
cm=S.set_index('system_id').country_id
t('every fact row points to a real region and date',P.system_id.isin(S.system_id).all() and P.date_id.isin(D.date_id).all() and W.system_id.isin(S.system_id).all())
t('country on fact rows matches the region country',(P.system_id.map(cm)==P.country_id).all() and (W.system_id.map(cm)==W.country_id).all())
t('pandemic phases 9/6/5/8 quarters',D.pandemic_phase.value_counts().reindex(['Pre-Pandemic','Acute Pandemic','Recovery','Post-Pandemic']).tolist()==[9,6,5,8])
# 2 findings recomputed from the CSVs
P=P.merge(D[['date_id','year','year_quarter']],on='date_id')
q=P.groupby('year_quarter')[['icu_occupancy_pct','ed_4hr_pct','respiratory_illness_pct']].mean()
t('ICU peak 2021 Q1 = 84.4',q.icu_occupancy_pct.idxmax()=='2021 Q1' and round(q.icu_occupancy_pct.max(),1)==84.4)
t('ED lowest 2022 Q3 = 64.6',q.ed_4hr_pct.idxmin()=='2022 Q3' and round(q.ed_4hr_pct.min(),1)==64.6)
y=P.groupby('year').elective_wait_weeks.mean()
t('waits 9.0 -> 17.0 weeks (+88%)',round(y[2019],1)==9.0 and round(y[2021],1)==17.0 and round((y[2021]/y[2019]-1)*100)==88)
eu=C.country_id[C.is_eu_member]
uk=P[P.country_id==1];ue=P[P.country_id.isin(eu)]
t('UK vs EU spend 4,781 vs 5,537',round(uk.health_spend_per_capita_usd.mean())==4781 and round(ue.health_spend_per_capita_usd.mean())==5537)
t('UK wait 2024 15.5 vs 2019 7.8; EU 11.5 vs 8.9',[round(uk[uk.year==a].elective_wait_weeks.mean(),1) for a in(2024,2019)]==[15.5,7.8] and [round(ue[ue.year==a].elective_wait_weeks.mean(),1) for a in(2024,2019)]==[11.5,8.9])
wv=W.merge(C[['is_eu_member']],left_on='country_id',right_index=False,right_on=C.country_id) if False else W.assign(eu=W.country_id.isin(eu))
t('UK vacancy 12.9% vs EU 7.8%',round(wv[wv.country_id==1].vacancy_rate_pct.mean(),1)==12.9 and round(wv[wv.eu].vacancy_rate_pct.mean(),1)==7.8)
b=W.groupby('survey_year').burnout_index.mean()
t('burnout peaks 2022 at 72.3 (58.1 in 2018)',b.idxmax()==2022 and round(b.max(),1)==72.3 and round(b[2018],1)==58.1)
t('vacancy-burnout correlation 0.58',round(W.vacancy_rate_pct.corr(W.burnout_index),2)==0.58)
r=q.respiratory_illness_pct
t('respiratory peak 11.2 then 8.8 by 2023 Q1',round(r.max(),1)==11.2 and round(r['2023 Q1'],1)==8.8)
for n in ['84.4','64.6','4,781','5,537','72.3','0.58','7.8']:
    t('dashboard text contains '+n,n in html)
# 3 embedded dashboard data
R=json.loads(re.search(r'const R=(\[.*?\]);\nconst K',html,re.S).group(1))
t('dashboard holds 32 countries',len(R)==32)
t('scores in 0-100 and range brackets score',all(0<=a[5]<=100 and a[6]<=a[5]<=a[7] for a in R))
t('every twin has a hospital stay no longer than its country (rounded)',all(a[17]==-1 or R[a[17]][11]<=a[11] for a in R))
t('each series has 3 metrics x 28 quarters',all(len(a[20])==3 and all(len(s[2])==28 for s in a[20]) for a in R))
cp=C.set_index('country_name');post=P[P.year>=2023].groupby('country_id').mean(numeric_only=True)
bad=[]
for a in R:
    if a[17]<0: continue
    cid=cp.loc[a[0],'country_id'];los=post.avg_length_of_stay_days[cid];tw=cp.loc[R[a[17]][0],'country_id']
    exp=post.beds_per_1000[cid]*cp.loc[a[0],'population_millions']*1000*(1-post.avg_length_of_stay_days[tw]/los)
    if abs(exp-a[18])>0.03*max(exp,1): bad.append(a[1])
t('free-beds figures match a recalculation from the CSVs'+(' (off: '+','.join(bad)+')' if bad else ''),not bad)
# 3b analysis tab data, recomputed from the CSVs
A=json.loads(re.search(r'const A=(\{[^\n]*\});',html).group(1))
Pm=P.merge(C[['country_id','who_region','income_group','is_eu_member','country_name']],on='country_id')
Wm=W.merge(C[['country_id','income_group','is_eu_member']],on='country_id')
t('scatter holds all 1,484 region-years',len(A['sc'])==1484)
t('vacancy-burnout correlation and trend line match',round(W.vacancy_rate_pct.corr(W.burnout_index),2)==0.58 and abs(np.polyfit(W.vacancy_rate_pct,W.burnout_index,1)[0]-A['fit'][0])<0.001)
t('wait-change bands add up to 32 countries',sum(h[1] for h in A['hist'])==32)
pc=Pm[Pm.year.isin([2019,2021])].groupby(['country_name','year']).elective_wait_weeks.mean().unstack();ch=(pc[2021]/pc[2019]-1)*100
t('"similar countries" count recomputed',int(((ch>=ch.median()-10)&(ch<=ch.median()+10)).sum())==A['n']['sim'])
t('ICU rise: 32 countries, all positive',len(A['icuc'])==32 and all(v>0 for _,v in A['icuc']))
em=Pm.is_eu_member
t('UK and EU waits by year match',A['wy']['uk']==[round(float(Pm[(Pm.country_id==1)&(Pm.year==y)].elective_wait_weeks.mean()),1) for y in range(2018,2025)] and A['wy']['eu']==[round(float(Pm[em&(Pm.year==y)].elective_wait_weeks.mean()),1) for y in range(2018,2025)])
t('UK and EU spend by year match',A['sp']['uk']==[round(Pm[(Pm.country_id==1)&(Pm.year==y)].health_spend_per_capita_usd.mean()) for y in range(2018,2025)])
t('UK vacancies above EU every year',all(u>e for u,e in zip(A['vu']['uk'],A['vu']['eu'])))
t('cardiovascular by WHO region matches',all(A['cv'][r]==[round(float(Pm[(Pm.who_region==r)&(Pm.year==y)].cardiovascular_prevalence_pct.mean()),2) for y in range(2018,2025)] for r in A['reg']))
t('diabetes by WHO region matches',all(A['db'][r]==[round(float(Pm[(Pm.who_region==r)&(Pm.year==y)].diabetes_prevalence_pct.mean()),2) for y in range(2018,2025)] for r in A['reg']))
t('cancer high vs low income matches',A['ca']['lo']==[round(float(Pm[(Pm.income_group=='Low income')&(Pm.year==y)].cancer_incidence_per_100k.mean()),1) for y in range(2018,2025)] and A['ca']['hi']==[round(float(Pm[(Pm.income_group=='High income')&(Pm.year==y)].cancer_incidence_per_100k.mean()),1) for y in range(2018,2025)])
t('burnout after 2022: UK vs other high income',A['bu']['uk'][4]-A['bu']['uk'][6]>0 and round(A['bu']['uk'][4]-A['bu']['uk'][6],1)==4.2 and round(A['bu']['hi'][4]-A['bu']['hi'][6],1)==8.8)
t('per-country wait change list matches (32 countries)',len(A['wchg'])==32 and all(int(round(ch[n]))==v for n,v in A['wchg']))
t('each Nordic/German country series has 28 quarters',all(len(v)==28 for v in A['wn'].values()) and len(A['wn'])==6)
# 3c driver table, recomputed from the CSVs
last=P[P.year>=2023].groupby('country_id').mean(numeric_only=True);wl=W[W.survey_year>=2023].groupby('country_id').mean(numeric_only=True)
score=pd.DataFrame([[a[8],a[9]] for a in R],index=[cp.loc[a[0],'country_id'] for a in R],columns=['shock','rec']).reindex(last.index)
fac=[last.health_spend_per_capita_usd,wl.doctors_per_1000+wl.nurses_per_1000,wl.vacancy_rate_pct,wl.burnout_index,last.avg_length_of_stay_days,last.elective_wait_weeks]
out=[last.elective_wait_weeks,last.avg_length_of_stay_days,score.shock,score.rec]
t('driver table matches the CSVs',all(v is None or abs(np.corrcoef(x,o)[0,1]-v)<0.006 for x,row in zip(fac,A['drv']) for o,v in zip(out,row[1:])))
ph=Pm.merge(D[['date_id','pandemic_phase']]).groupby(['country_name','pandemic_phase']).icu_occupancy_pct.mean().unstack()
t('ICU before and during by country matches',len(A['icub'])==32 and all(abs(ph.loc[n,'Pre-Pandemic']-a)<0.06 and abs(ph.loc[n,'Acute Pandemic']-b)<0.06 for n,a,b,_ in A['icub']))
rp=P.merge(D[['date_id','pandemic_phase']]).groupby('pandemic_phase').respiratory_illness_pct.mean()
t('respiratory phase averages shown',all('%.1f%%'%v in A['cap']['resp'] for v in rp))
# 4 the page itself, in Node
try:
    res=subprocess.run(['node',os.path.join(os.path.dirname(os.path.abspath(__file__)),'test_ui.js'),page],capture_output=True,text=True)
    print(res.stdout.strip())
    t('page tests (slider, tiles, tabs) in Node',res.returncode==0)
except FileNotFoundError:
    t('Node.js installed (needed for the page test)',False)
print('\n%d check(s) failed'%len(fails) if fails else '\nALL TESTS PASSED')
sys.exit(1 if fails else 0)