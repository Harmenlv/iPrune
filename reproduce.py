"""Recompute RC4 Tables 5(b), 12, 13 and 21. Python 3.12 and NumPy. Run without -O."""
from pathlib import Path
import csv, hashlib, json, math
import numpy as np
if not __debug__: raise RuntimeError("Assertions required")
root=Path(__file__).resolve().parent
out=root/'results'
out.mkdir(exist_ok=True)
def read(path):
    return json.loads(path.read_text(encoding='utf8'))
def save(name,head,rows):
    with (out/(name+'.csv')).open('w',newline='') as h:
        w=csv.writer(h); w.writerow(head.split()); w.writerows(rows)
def check5():
    base=root/'tfim'
    cfg=read(base/'protocol.json')['tfim']
    raw=read(base/'raw.json')
    with (base/'seeds.csv').open() as h:
        old={(int(i['n']),int(i['seed']),float(i['target']),i['method']):i for i in csv.DictReader(h)}
    assert len(old)==616 and len(raw)==49
    details=[]; totals=[]
    for t in cfg['targets']:
        lim=math.sqrt(1-t/100)-1e-10
        counts=[]; rates=[]
        for row in raw:
            n,seed=row['n'],row['seed']
            if 'audits' not in row: continue
            choices=[]
            assert {tuple(p['ids'][:k]) for p in row['paths'] for k in range(len(p['ids'])+1)}=={tuple(v['ids']) for v in row['audits']}
            for v in row['audits']:
                def angle(ds):
                    return math.sin(min(math.pi/2,sum(map(math.asin,ds))))
                g=min(1,sum(v['distances'])); a=angle(v['distances']); b=angle(v['blocks'])
                e=math.sqrt(max(0.,1-v['F']))
                assert abs(g-v['single'])<1e-12 and abs(b-v['pair'])<1e-12
                assert e<=b+1e-7 and b<=a+1e-7 and a<=g+1e-7
                choices.append((v['ids'],g,a,b,e))
            nums=[]
            for j,method in enumerate(['single','gate_angle','pair','endpoint'],1):
                pick=min((v for v in choices if v[j]<=lim),key=lambda v:(-len(v[0]),v[j],v[0]))
                if method in ('single','pair'):
                    prev=old[n,seed,t,method]
                    assert str(tuple(pick[0]))==prev['ids'] and abs(pick[j]-float(prev['B']))<1e-12
                nums.append(len(pick[0]))
            assert nums==sorted(nums)
            details.append([n,seed,t,*nums]);counts.append(nums);rates.append(np.array(nums)*25/n)
        assert len(counts)==44
        g,a,b,e=np.array(counts).T
        assert np.array_equal(g,a)
        totals.append([t,*np.sum(counts,axis=0),*np.mean(rates,axis=0),sum(b>g),sum(b>0),sum((b>g)&(b==2))])
    save('prefixes','N seed target gate angle pair endpoint',details)
    save('table5b','target gate angle pair endpoint gate_pct angle_pct pair_pct endpoint_pct gains positive_pair gains_to_two',totals)
def check12():
    allrows=[]
    for file in sorted((root/'tfim_records').glob('*.json')):
        obj=read(file)
        for r in obj['rows']:
            metrics=[]
            for field in ('blocks_single','blocks_pair'):
                assert [i for b in r[field] for i in b['deleted_positions']]==r['deleted_positions']
                ds=[b['input_trace_distance'] for b in r[field]]
                metrics.extend([math.fsum(ds)>=1-1e-10,math.fsum(map(math.asin,ds))>=math.pi/2-1e-10])
            allrows.append([r['delta'],len(r['deleted_positions']),*metrics])
    assert len(allrows)==255
    totals=[]
    for d in [.6,.8,1.,1.2,1.4,'nonempty']:
        sub=[i[2:] for i in allrows if (i[1]>0 if d=='nonempty' else i[0]==d)]
        totals.append([d,len(sub),*np.sum(sub,axis=0)[[0,2,1,3]]])
    save('table12','threshold paths gate_distance pair_distance gate_angle pair_angle',totals)
def mnist():
    stats={}
    def compute(name,seed,t,method,actual,raw,labels=None,draw=None):
        angle=method.startswith('angle')
        limit=np.pi/2 if angle else 1
        bound=np.sin(np.minimum(raw,limit)) if angle else np.minimum(raw,limit)
        assert np.all(actual<=bound+1e-8)
        def mean(x):
            if labels is None: return np.mean(x)
            return np.mean([x[labels==i].mean() for i in (4,9)])
        upper=np.nan
        if draw is not None:
            K=300 if name=='additional' else 96
            upper=min(1,bound[draw].mean()+math.sqrt(math.log(K/.05)/(2*len(draw))))
        stats.setdefault((name,t,method),[]).append([seed,mean(actual),mean(bound),100*mean(raw<limit-1e-10),upper])
        return bound
    base=root/'mnist';cfg=read(base/'protocol.json')
    rules=['trace_1','angle_1','trace_2','angle_2']
    for seed in cfg['training_seeds']:
        fn=f'seed{seed}.npz'
        info=read(base/'records'/fn.replace('.npz','.json'))
        assert hashlib.sha256((base/'checkpoints'/fn).read_bytes()).hexdigest()==info['checkpoint']['checkpoint_sha256']
        with np.load(base/'records'/fn) as z:
            y=z['labels'];idx=z['draw_population_indices']
            assert len(y)==1607 and len(idx)==1024 and len(z['calibration_image_ids'])==50
            assert not np.intersect1d(z['population_ids'],z['calibration_image_ids']).size
            assert np.array_equal(z['population_ids'][idx],z['draw_image_ids'])
            rng=np.random.default_rng(np.random.SeedSequence([cfg['draw_base_seed'],seed]))
            classes=rng.integers(0,2,size=len(idx))
            for k,digit in enumerate([4,9]):
                ix=idx[classes==k]
                assert np.array_equal(ix,rng.choice(np.flatnonzero(y==digit),size=len(ix),replace=True))
            for path in info['paths']:
                t=path['delta'];s=str(t).replace('.','p')+'_'
                for method in rules+['angle_4']:
                    width=int(method[-1]);ds=z[s+'block_distances_'+str(width)]
                    assert len(ds)==math.ceil(len(path['deleted_positions'])/width)
                    raw=(np.arcsin(np.clip(ds,0,1)) if method.startswith('angle') else ds).sum(axis=0)
                    b=compute('additional',seed,t,method,z[s+'actual'],raw,y,idx)
                    np.testing.assert_allclose(b,z[s+method],atol=1e-12,rtol=0)
    for f in sorted((root/'mnist_records').glob('*.npz')):
        with np.load(f) as z:
            for name in ('original','fresh'):
                for t in (.5,.8):
                    s=name+'_'+str(t).replace('.','p')+'_'
                    for method in rules:
                        draw=np.arange(512) if name=='fresh' else None
                        b=compute(name,int(f.stem[4:]),t,method,z[s+'actual'],z[s+method+'_raw'],None,draw)
                        np.testing.assert_allclose(b,z[s+method],atol=1e-12,rtol=0)
    summary=[]; detail=[]
    for key,values in stats.items():
        assert len(values)==12
        summary.append([*key,*np.mean(values,axis=0)[1:]])
        detail.extend([*key,*r] for r in values)
    save('tables13_21','pool delta method D bound pct_below_one mean_upper',summary)
    save('per_path','pool delta method seed D bound pct_below_one upper',detail)
if __name__=='__main__':
    check5();check12();mnist()
    print('Verified paths and generated tables in results/')


# Verify dynamic counts
counts=list(csv.DictReader((root/'mnist_counts.csv').open()))
assert len(counts)==24
for row in counts:
    L=int(row['L'])
    assert int(row['rotations'])==24 and int(row['inputs'])==50
    assert int(row['scoring_calls'])-1==int(row['candidates'])==L*(49-L)//2
