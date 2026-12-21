"""Independent replay of RC4 Table 5(b) from archived rotation angles. No experiment imports."""
import os
for k in ['MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','OMP_NUM_THREADS']:os.environ[k]='1'
import numpy as np,math,csv,json,pathlib
p=pathlib.Path(__file__).resolve().parent
f=p/'tfim'
def rz(x):return np.diag(np.exp(.5j*x*np.array([-1,1])))
def rot(a,b,c):
 u,v=np.cos(b/2),np.sin(b/2)
 return rz(c)@np.array([[u,-v],[v,u]])@rz(a)
def dist(a,b):
 u=np.vdot(a,b)
 return np.linalg.norm(b-u*a)
summary=[]
for r in json.loads((f/'raw.json').read_text()):
 n=r['n'];seed=r['seed']
 z=np.load(f/'inputs'/f'n{n}_seed{seed}.npz')
 assert (len(z['history'])>=201 and np.ptp(z['history'][-20:])<=5e-5)==('paths' in r)
 if 'paths' not in r: continue
 mat=[rot(*v) for v in z['params'].reshape(-1,3)]
 initial=np.zeros(2**n,complex);initial[0]=1
 ids=np.arange(2**n)
 for w in range(n):ids^=((ids>>(n-1-w))&1)<<(n-1-(w+1)%n)
 inv=np.argsort(ids)
 def run(drop):
  x=initial;low=0;high=2
  for j,m in enumerate(mat):
   layer,w=divmod(j,n); k=2*n*layer+w
   y=np.einsum('ab,ibj->iaj',m,x.reshape(2**w,2,-1)).ravel()
   cost=dist(x,y)
   if k in drop:low=max(low,cost)
   else:high=min(high,cost);x=y
   if w==n-1:x=x[inv]
  return x,low,high
 a={tuple(i['ids']):run(i['ids']) for i in r['audits']}
 assert len(r['paths'])==90
 for j,t in enumerate(r['paths'],1):
  _,lo,hi=a[tuple(t['ids'])]
  assert lo<=j/200+1e-10 and hi>j/200-1e-10
 best=0
 for i in r['audits']:
  key=tuple(i['ids']); states=[a[key[:k]][0] for k in range(len(key)+1)]
  g=min(1,sum(dist(x,y) for x,y in zip(states,states[1:])))
  b=math.sin(min(math.pi/2,sum(math.asin(min(1,dist(states[j],states[min(j+2,len(key))]))) for j in range(0,len(key),2))))
  d=dist(states[0],states[-1]);assert d<=b+1e-11 and b<=g+1e-11
  best=max(best,abs(d*d+i['F']-1),abs(g-i['single']),abs(b-i['pair']))
  for t in [99.9,99,98,95,90,85,80]:
   lim=math.sqrt(1-t/100)-1e-10
   assert (b<=lim)==(i['pair']<=lim) and (g<=lim)==(i['single']<=lim)
 assert best<1e-6
 summary.append([n,seed,len(a),best])
print(len(summary),sum(i[2] for i in summary),max(i[3] for i in summary))
with (p/'independent.csv').open('w',newline='') as out:
 w=csv.writer(out);w.writerow(['N','seed','prefixes','max_abs_error']);w.writerows(summary)

