from pathlib import Path
import csv
t=Path('../manuscript/clean');p=Path('certificate/results')
def rows(name):return list(csv.DictReader((p/(name+'.csv')).open()))
def table(name,key):
 s=(t/'sections'/name).read_text(encoding='utf8').split('\\label{'+key+'}',1)[1].split('\\end{table')[0]
 return [[j.strip() for j in x.split('\\\\')[0].split('&')] for x in s.splitlines() if '&' in x and '\\\\' in x]
s=table('06_experiments_v25.tex','tab:sm-tightness')[-6:]
for row,field in zip(s,['target','gate_pct','pair_pct','endpoint_pct','gains','positive_pair']):
 assert row[1:]==[format(float(x[field]),'.2f') if 'pct' in field else x[field] for x in rows('table5b')],row
m=rows('tables13_21')
for row,k in zip(table('appendix_block_audit.tex','tab:block-mnist-audit')[-5:],['trace_1','angle_1','trace_2','angle_2','angle_4']):
 expected=[]
 for i in m:
  if i['pool']=='additional' and i['method']==k and i['delta'] in ['0.5','0.8']:
   expected.extend(format(float(i[j]),fmt) for j,fmt in [('bound','.3f'),('pct_below_one','.2f'),('mean_upper','.3f')])
 assert row[1:]==expected,row
for row in table('appendix_observables_threshold_heldout.tex','tab:r1-certificates-original')[-8:]:
 i=next(x for x in m if x['delta']==row[2] and x['pool']==('fresh' if row[0]=='Independent draws' else 'original') and x['method']==('trace_1' if row[1]=='Gatewise' else 'angle_2'))
 assert row[3:]==[format(float(i[j]),fmt) if i[j]!='nan' else '---' for j,fmt in [('D','.4f'),('bound','.4f'),('pct_below_one','.2f'),('mean_upper','.4f')]],row
for row,i in zip(table('appendix_block_audit.tex','tab:block-tfim-ablation')[-6:],rows('table12')):
 assert row[1:]==list(i.values())[1:],row
print('Tables 5(b), 12, 13 and 21 pass')
