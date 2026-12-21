"""Enumerate shared prefixes once. Use only certificates to select. No recovery."""
import run_tfim as t
import numpy as np, json, csv, sys, math
from pathlib import Path
root=Path(__file__).resolve().parent
out=root.parent/'results';out.mkdir(exist_ok=True)
c=t.CONFIG
rows=[]; raw=[]
def save(name,data):
 with (out/name).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=data[0]);w.writeheader();w.writerows(data)
def fid(x,y):
 return float(abs(np.vdot(x,y))**2/(np.vdot(x,x).real*np.vdot(y,y).real))
for f in sorted((root/'inputs').glob('*.npz'),key=lambda f:int(f.stem.split('_')[0][1:])):
 n,seed=map(int,f.stem[1:].split('_seed'))
 with np.load(f) as z:
  params=z['params']; h=z['history']
 assert params.shape==(4,n,3)
 span=float(np.ptp(h[-c['convergence_window']:]))
 item=dict(n=n,seed=seed,steps=len(h)-1,span=span)
 raw.append(item)
 if span>c['convergence_tol'] or len(h)-1<c['min_steps']: continue
 r=t.Ring(n,4); m=t.rotations(params)[0]; orig=r.output(m,())
 assert abs(r.energy(orig)-h[-1])<1e-8
 states={():orig}
 paths=[]; a={():dict(single=0.,pair=0.,F=1.,delta=0.,distances=[],blocks=[])}
 for i in range(1,c['grid_count']+1):
  d=round(i*c['grid_step'],8)
  ids,cost,k=r.q1_scan(m,d,4*n)
  assert k==4*n
  paths.append(dict(delta=d,ids=ids,cost=cost))
  for j in range(1,len(ids)+1):
   key=tuple(ids[:j])
   if key in a: continue
   y=states[key]=r.output(m,key)
   single=a[key[:-1]]['distances']+[t.trace_distance(states[key[:-1]],y)]
   assert abs(single[-1]-cost[j-1])<1e-7
   prev=key[:-2] if j%2==0 else key[:-1]
   blocks=a[prev]['blocks']+[t.trace_distance(states[prev],y)]
   b1=min(1.,sum(single))
   b2=math.sin(min(math.pi/2,sum(map(math.asin,blocks))))
   F=fid(orig,y)
   assert b2<=b1+1e-7 and F>=1-b2*b2-1e-12
   a[key]=dict(single=b1,pair=b2,F=F,delta=d,distances=single,blocks=blocks)
 item.update(paths=paths,audits=[dict(ids=k,**v) for k,v in a.items()])
 for target in c['targets']:
  budget=math.sqrt(1-target/100)
  for method in ['single','pair']:
   ids=min((k for k in a if a[k][method]<=budget-1e-10),key=lambda k:(-len(k),a[k][method],k))
   v=a[ids]; b=v[method]
   rec=t.audit(r,m,ids,orig)
   assert abs(rec[{'single':'gate_bound','pair':'pair_angle_bound'}[method]]-b)<1e-10
   assert v['F']>=target/100
   rows.append(dict(n=n,seed=seed,target=target,method=method,candidates=4*n,deleted=len(ids),percent=25*len(ids)/n,B=b,F_lower=1-b*b,F=v['F'],delta=v['delta'],ids=str(ids),energy_change_per_spin=abs(rec['energy_immediate']-h[-1])/n))
 print(n,seed,len(a),flush=True)
(out/'replayed.json').write_text(json.dumps(raw,indent=1))
save('replayed_seeds.csv',rows)
assert len(rows)==616

def indexed(records):
 return {(int(i['n']),int(i['seed']),float(i['target']),i['method']):i for i in records}
saved=indexed(csv.DictReader((root/'seeds.csv').open()))
fresh=indexed(rows)
assert saved.keys()==fresh.keys()
for k,r in saved.items():
 assert r['ids']==fresh[k]['ids']
 for field in ['B','F','delta','energy_change_per_spin']:
  assert abs(float(r[field])-fresh[k][field])<1e-7
for ref in json.loads((root/'raw.json').read_text()):
 item=next(i for i in raw if (i['n'],i['seed'])==(ref['n'],ref['seed']))
 assert ('paths' in item)==('paths' in ref)
 if 'paths' not in item: continue
 assert [t['ids'] for t in item['paths']]==[t['ids'] for t in ref['paths']]
 assert len(item['audits'])==len(ref['audits'])
 for u,v in zip(item['audits'],ref['audits']):
  assert tuple(u['ids'])==tuple(v['ids'])
  for key in ['distances','blocks','F','pair','single']:
   np.testing.assert_allclose(u[key],v[key],atol=1e-7,rtol=0)
print('All 616 original choices and all archived paths match.')

