from pathlib import Path
import sys,os,subprocess,csv,json,re
os.chdir(Path(__file__).resolve().parents[1])
import numpy as np
def rows(n):return list(csv.DictReader(Path('figures/figure9/input/'+n+'.csv').open(encoding='utf-8-sig')))
metrics=['mean_abs_z','mean_abs_zz_r2']
for x in rows('condition_errors'):
 p=Path(os.environ['IPRUNE_WORK']+'/outputs/physscr_158827_revision_20261208/r1_1_validation/paired_experiment/records')/('n'+x['qubits']+'_seed'+x['seed']+'.json')
 item=next(i for i in json.loads(p.read_text(encoding='utf8'))['pairs'] if i['delta']==float(x['threshold']))
 for key in metrics:assert abs(item[x['method']]['error'][key]-float(x[key]))<1e-12
rng=np.random.default_rng(20261209)
tex=Path('manuscript/clean/sections/appendix_observables_threshold_heldout.tex').read_text(encoding='utf8')
data=tex.split('\\midrule')[1].split('\\resultbottomrule')[0]
for n in ['4','6']:
 idx=rng.integers(0,12,(100000,12))
 for m,label in zip(metrics,['Magnetization','Spin correlation']):
  v={a:np.array([float(i[m]) for i in sorted(rows('seed_averages'),key=lambda x:x['seed']) if i['qubits']==n and i['method']==a]) for a in ['iprune','static','dynamic']}
  row=[n,label]+[f'{x.mean():.4f}' for x in v.values()]
  for a in ['static','dynamic']:
   delta=v['iprune']-v[a]
   lo,hi=np.quantile(delta[idx].mean(1),[.025/8,1-.025/8])
   x=next(i for i in rows('paired_estimates') if (i['qubits'],i['metric'],i['probe'])==(n,m,a))
   np.testing.assert_allclose([delta.mean(),lo,hi],[float(x[j]) for j in ['iPrune_minus_probe','adjusted_lower','adjusted_upper']],rtol=0,atol=1e-12)
   row.append(f'{delta.mean():+.4f} [{lo:+.4f},{hi:+.4f}]')
  assert ' & '.join(row) in data,row
print('Fig. 9 and Table 19: raw records and eight adjusted intervals match',flush=True)
subprocess.run([sys.executable,'figures/figure9/draw.py'],check=True)
