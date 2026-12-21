"""Rebuild Fig. 9 from the paired pre-recovery TFIM audit, without fitting or resampling."""
from pathlib import Path
import csv
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import numpy as np

root=Path(__file__).resolve().parent
def rows(name):
 with (root/'input'/(name+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
raw=rows('condition_errors')
means=rows('seed_averages')
est=rows('paired_estimates')
assert (len(raw),len(means),len(est))==(216,72,8)
metrics=['mean_abs_z','mean_abs_zz_r2']
sets={}
for r in means:
 keys=['qubits','seed','method']
 data=[x for x in raw if all(x[k]==r[k] for k in keys)]
 assert len(data)==3 and sorted(float(x['threshold']) for x in data)==[.8,1,1.2]
 for m in metrics:
  value=np.mean([float(x[m]) for x in data])
  assert abs(value-float(r[m]))<1e-12
  sets[int(r['qubits']),m,r['method'],int(r['seed'])]=value
assert len(sets)==144
mpl.rcParams.update({'font.family':'serif','font.serif':['Times New Roman','DejaVu Serif'],'pdf.fonttype':42,'ps.fonttype':42,'svg.fonttype':'none','font.size':9.5,'axes.unicode_minus':True,'axes.linewidth':.6})
fig,axs=plt.subplots(1,2,figsize=(176/25.4,84/25.4),gridspec_kw={'width_ratios':[1.2,1]},sharey=True)
fig.subplots_adjust(left=.291,right=.984,bottom=.21,top=.855,wspace=.14)
dark='#172936'
colors=['#243E57','#243E57']
cmap=mpl.colors.LinearSegmentedColormap.from_list('differences',['#165288','#72A9CF','#F1F4F6','#EDA878','#AE411D'],N=257)
norm=mpl.colors.Normalize(-.23,.23)
groups=['Magnetization','Spin correlation']
for j,ax in enumerate(axs):
 ax.set_ylim(-.5,7.5)
 ax.set_yticks([])
 ax.spines[:].set_visible(False)
 ax.tick_params(length=0,pad=4,labelsize=8.6,colors=dark)
 if j==0:
  ax.set_xlim(-.5,11.5)
  ax.set_xticks(range(12),[str(i) for i in range(1,13)])
 else:
  ax.set_xlim(-.103,.103)
  ax.set_xticks([-.1,-.05,0,.05,.1],['−0.10','−0.05','0','0.05','0.10'])
  ax.grid(axis='x',color='#E3E8ED',lw=.6,zorder=0)
  ax.axvline(0,lw=1,color='#495E70',ls=(0,(3,2)),zorder=2)
 for y in [1.5,3.5,5.5]:
  ax.plot([-.69 if j==0 else -.08,1],[y,y],transform=ax.get_yaxis_transform(),clip_on=False,color='#B5C4D0',lw=.58,zorder=1)
 ax.set_title(['(a)  Individual seeds','(b)  Mean and adjusted interval'][j],fontsize=10.2,pad=9,weight='bold',color=dark)
ax=axs[0]
for xpos,txt in [(-.68,'Observable'),(-.225,'Probe')]:
 ax.text(xpos,1.05,txt,transform=ax.transAxes,weight='bold',color=dark,fontsize=9)
for i,(n,m) in enumerate([(n,m) for n in (4,6) for m in metrics]):
 y0=7-2*i
 ax.text(-.68,y0,groups[i%2],transform=ax.get_yaxis_transform(),va='center',color=dark,fontsize=9.3)
 ax.text(-.68,y0-1,str(n)+' qubits',transform=ax.get_yaxis_transform(),va='center',color='#44586A',fontsize=8.9)
 for j,method in enumerate(['static','dynamic']):
  y=y0-j;c=colors[j]
  ax.text(-.225,y,method.capitalize(),transform=ax.get_yaxis_transform(),va='center',color=c,fontsize=9.1)
  vals=np.array([sets[n,m,'iprune',seed]-sets[n,m,method,seed] for seed in range(3001,3013)])
  rec,=[x for x in est if int(x['qubits'])==n and x['metric']==m and x['probe']==method]
  lo,mu,hi=[float(rec[k]) for k in ['adjusted_lower','iPrune_minus_probe','adjusted_upper']]
  assert abs(mu-vals.mean())<1e-12 and lo<0<hi and max(abs(vals))<=.23
  ax.pcolormesh(np.arange(13)-.5,[y-.49,y+.49],vals[None,:],cmap=cmap,norm=norm,edgecolors='white',linewidth=.85,rasterized=False)
  axs[1].errorbar([mu],[y],xerr=[[mu-lo],[hi-mu]],fmt=['o','D'][j],ms=5.2,mec='white',mew=.65,color=c,elinewidth=1.3,capsize=2.7,zorder=5)
fig.canvas.draw()
pos=axs[0].get_position()
for i in range(120):
 fig.add_artist(mpl.patches.Rectangle((pos.x0+i*pos.width/120,.079),pos.width/120+.00016,.024,transform=fig.transFigure,facecolor=cmap((i+.5)/120),edgecolor='none'))
for i,txt in enumerate(['−0.23','0','+0.23']):
 fig.text(pos.x0+i*pos.width/2,.025,txt,ha=['left','center','right'][i],fontsize=8.5,color=dark)
pos=axs[1].get_position()
for i,(txt,color) in enumerate([('iPrune lower','#165288'),('Probe lower','#9D381C')]):
 fig.text(pos.x0+pos.width*(.23+.54*i),.072,txt,ha='center',color=color,fontsize=9.2,weight='bold')
fig.text(.051,.113,'Error difference',weight='bold',fontsize=9.2,color=dark)
fig.text(.051,.05,'iPrune − probe',fontsize=9.3,color=dark)
assert np.allclose(axs[0].get_position().intervaly,axs[1].get_position().intervaly)
for ext in ['pdf','svg','png','tiff']:
 fig.savefig(root/('figure9.'+ext),dpi=600 if ext=='tiff' else 160,**({'pil_kwargs':{'compression':'tiff_lzw'}} if ext=='tiff' else {}))
plt.close(fig)

