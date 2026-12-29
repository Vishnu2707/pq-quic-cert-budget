from analyze import *
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
# Measurements are read directly from the archived tables. All graphics are vector paths.
mpl.rcParams.update({
 'font.family':'STIXGeneral','mathtext.fontset':'stix','font.size':10.6,
 'axes.linewidth':.63,'axes.edgecolor':'0.19','axes.axisbelow':True,
 'xtick.direction':'in','ytick.direction':'in','xtick.major.size':3,'ytick.major.size':3,
 'xtick.major.width':.58,'ytick.major.width':.58,'xtick.minor.width':.45,'ytick.minor.width':.45,
 'xtick.top':True,'ytick.right':True,'xtick.major.pad':3.5,'ytick.major.pad':4,
 'hatch.linewidth':.48,'pdf.fonttype':42,'ps.fonttype':42,'axes.labelpad':3,
 'legend.frameon':False,'legend.borderpad':.2,'legend.labelspacing':.2,'legend.fontsize':10,
 'legend.columnspacing':1.4,'legend.handlelength':1.55,'legend.handletextpad':.52,
 'axes.unicode_minus':True,'grid.linewidth':.42,'grid.color':'.8','grid.linestyle':(0,(1.4,2.4))})
ink='#161616';saffron='#f0f0f0';cobalt='#225b92'
def panel(h,left=.237,right=.972,bottom=.21,top=.83):
 f=plt.figure(figsize=(4.52,h))
 return f,f.add_axes([left,bottom,right-left,top-bottom])
def legend(f,series,ncol,**kw):
 f.legend(handles=series,loc='upper center',ncol=ncol,bbox_to_anchor=(.50,.999),**kw)
def finish(s):
 plt.savefig('figures/'+s+'.pdf',metadata={'CreationDate':None})
 plt.close()
def horizontal(ax,labels):
 ax.set_yticks(range(len(labels)),labels)
 ax.tick_params(axis='y',length=0,pad=6)
 ax.set_ylim(len(labels)-.48,-.52)
 ax.grid(axis='x')
def split(h,lo,hi,label):
 f,(l,r)=plt.subplots(1,2,figsize=(4.52,h),sharey=True,gridspec_kw={'width_ratios':[1.22,1]})
 f.subplots_adjust(left=.123,right=.967,bottom=.225,top=.815,wspace=.095)
 l.set_ylim(lo,hi);l.set_ylabel(label)
 for ax in (l,r):
  ax.grid(axis='y');ax.tick_params(labelsize=9.8)
 return f,l,r
def plots():
 a=get('cliff').query('rep==0 and z==0 and ng==0 and H in (1404,1405)')
 f,ax=panel(2.31,left=.285,right=.875,bottom=.232,top=.831)
 horizontal(ax,['P-256, K0','44 full, K1','44 cached, 1404','44 cached, 1405'])
 for j,(p,K,h) in enumerate([('EC-EC',0,0),('44-44',1,0),('44-44',1,1404),('44-44',1,1405)]):
  r=a[(a.H==h)&(a.cache==1)].iloc[0] if h else g.query('p==@p and K==@K and D==1452 and cache==0 and rep==0 and z==0').iloc[0]
  b=3*r.R-r.prior
  ax.barh(j,b/1000,height=.64,color='.87',edgecolor='.35',lw=.5)
  ax.barh(j,min(r.wire,b)/1000,height=.31,color='.21',edgecolor=ink,lw=.52)
  if r.wire>b:ax.barh(j,(r.wire-b)/1000,height=.31,left=b/1000,color=saffron,edgecolor=ink,hatch='////',lw=.52)
  ax.plot([b/1000]*2,[j-.34,j+.34],color='k',lw=.95)
  ax.text(1.18,j,f'{r.wire:,}',ha='right',va='center',transform=ax.get_yaxis_transform(),fontsize=10)
 ax.set_xlabel('Server UDP payload (decimal kB)');ax.set_xticks(np.arange(0,14,2));ax.set_xlim(0,13.55)
 legend(f,[Patch(fc='.87',ec='.35',lw=.5,label='Credit left'),Patch(fc='.21',ec=ink,lw=.5,label='Fits'),Patch(fc=saffron,ec=ink,lw=.5,hatch='////',label='Excess')],3)
 ax.text(1.18,1.025,'Bytes',transform=ax.transAxes,ha='right',va='bottom',fontsize=9,fontstyle='italic')
 finish('budget')
 f,ax=panel(2.06,left=.213,bottom=.252,top=.806)
 horizontal(ax,['ML-DSA-'+p[:2] for p in main])
 v=g.query('p in @main and K==1 and D==1200 and rep==0 and cache==0 and z==0').set_index('p').loc[main]
 start=np.zeros(3)
 for val,fill,hatch,name in [(v.leaf,'.87',None,'Leaf'),(v.inter,'white','////','Issuer'),(v.leafSig,'.22',None,'CV sig.'),(v.wire-v.leaf-v.inter-v.leafSig,saffron,'..','Other')]:
  ax.barh(range(3),val/1000,left=start/1000,height=.56,color=fill,hatch=hatch,edgecolor=ink,lw=.6,label=name)
  start+=np.asarray(val)
 ax.axvline(10.8,color='white',lw=2)
 ax.axvline(10.8,color='k',ls=(0,(4,2.2)),lw=.97)
 ax.set_xlabel('First flight (decimal kB)');ax.set_xticks([0,5,10.8,15,20],['0','5','10.8','15','20']);ax.set_xlim(0,23)
 legend(f,ax.get_legend_handles_labels()[0],4)
 finish('parts')
 v=get('boundary').query('K==1 and ng==0 and p=="44-EC" and D>=1484')
 f,l,r=split(2.40,3.85,9.55,'UDP payload (decimal kB)')
 for ax in (l,r):
  ax.plot(v.D,(3*v.R-v.prior)/1000,'o-',color=ink,ms=4.1,mew=.72,mfc='white',lw=1,label='Credit left')
  ax.plot(v.D,v.wire/1000,'s--',color=cobalt,ms=3.25,mew=.65,lw=1.1,label='Flight')
  ax.set_yticks([4,5,6,7,8,9]);ax.set_ylim(3.72,9.52)
 l.set_xticks([1485,1500,1524]);l.set_xlim(1481,1528)
 r.set_xticks([1484,1485,1486,1487]);r.set_xlim(1483.56,1487.44)
 l.text(.65,.82,'Full sweep',transform=l.transAxes,ha='center',fontsize=10)
 r.text(.71,.82,'Detail',transform=r.transAxes,ha='center',fontsize=10)
 f.text(.54,.023,'Maximum UDP payload (bytes)',ha='center')
 legend(f,l.get_legend_handles_labels()[0],2)
 finish('threshold')
 y=x[x.path!='clean'].groupby(['cache','H','path','seed']).ms.mean().unstack(['cache','H'])
 f,l,r=split(2.48,0,1,'Cumulative fraction')
 for ax in (l,r):
  for k,label,col,style in [(0,'Full chain',ink,'-'),(1,'Cached issuer',cobalt,(0,(3.4,1.45)))]:
   vals=np.sort((y[k,1404]-y[k,1405]).values)
   ax.step(vals,np.arange(1,len(vals)+1)/len(vals),where='post',label=label,color=col,ls=style,lw=1.08)
  ax.axvline(0,color='.37',lw=.59,ls=':',zorder=0)
  ax.set_yticks([0,.2,.4,.6,.8,1])
 l.set_xscale('symlog',linthresh=50)
 l.set_xticks([-500,-100,0,100,500],['−500','−100','0','100','500']);l.set_xlim(-1100,1100)
 l.tick_params(axis='x',labelsize=8.55)
 r.set_xticks([-20,-10,0,10,20]);r.set_xlim(-23,23)
 l.text(.066,.857,'Full range',transform=l.transAxes,fontsize=9.7)
 r.text(.06,.857,'Detail',transform=r.transAxes,fontsize=9.7)
 f.text(.54,.023,'Short minus long echo time (ms)',ha='center')
 legend(f,l.get_legend_handles_labels()[0],2)
 finish('paired')
 f,ax=panel(2.31,left=.25,bottom=.235,top=.83)
 horizontal(ax,['EC full','44 full, 1405','44 warm, 1404','44 warm, 1405'])
 tr=get('timeline')
 for j,(_,a) in enumerate(tr.groupby(['K','cache','H'],sort=False)):
  start=a[a.ready>0].ms.iloc[0];stop=a[a.ready==2].ms.iloc[0];echo=a.echo.iloc[0]
  ax.hlines(j,0,echo,color='.48',lw=.68)
  if start!=stop:
   ax.hlines(j,start,stop,color='white',lw=1.4)
   ax.hlines(j,start,stop,color=ink,lw=1.06,ls=(0,(4.5,2)))
  ax.plot(start,j,'o',mec=ink,mfc='white',ms=8.25,mew=.94,zorder=3,label='Assembled')
  ax.plot(stop,j,'s',color=ink,ms=3.6,zorder=4,label='Flight sent')
  ax.plot(echo,j,'D',mfc='white',mec=cobalt,ms=5,mew=1.15,zorder=4,label='Echo')
  ax.text(echo+2.0,j,f'{echo:.1f}',va='center',fontsize=10)
 ax.set_xlim(0,73);ax.set_xticks(np.arange(0,71,10))
 ax.set_xlabel('Virtual time from client start (ms)')
 legend(f,ax.get_legend_handles_labels()[0][:3],3,handletextpad=.12)
 finish('timeline')
 # Compare the median calibrated margin in the same homogeneous full-chain grid.
 f,ax=panel(2.06,left=.213,right=.968,bottom=.252,top=.806)
 horizontal(ax,['ML-DSA-'+p[:2] for p in main])
 u=g.query('p in @main and K==1 and cache==0 and z==0').copy()
 u['M']=(3*u.R-u.prior-u.wire)/1000
 assert u.groupby(['D','p']).size().nunique()==1
 for d,shift,fill,hatch in [(1200,-.161,'0.25',None),(1452,.161,'white','////')]:
  vals=u.loc[u.D==d].groupby('p').M.median().loc[main]
  ax.barh(np.arange(3)+shift,vals,height=.30,color=fill,hatch=hatch,edgecolor=ink,lw=.6,label=f'{d:,} bytes')
 ax.set_xlim(-16,0);ax.set_xticks([-15,-10,-5,0])
 ax.set_xlabel('Credit minus demand (decimal kB)')
 legend(f,ax.get_legend_handles_labels()[0],2)
 finish('margin')
 # New run directories have no replication series until the extra seeds are computed.
 if not Path('tables/replication.csv').exists():return
 a=pd.read_csv('tables/replication.csv',index_col=0).loc[['first8','primary','repeated','new']]
 f,ax=panel(2.48,left=.258,right=.974,bottom=.225,top=.815)
 horizontal(ax,['First 8','Primary','Repeat','Fresh'])
 ax.axvline(0,color='.3',ls=':',lw=.8)
 for j,(_,w) in enumerate(a.iterrows()):
  ax.errorbar(w.Q,j,xerr=[[w.Q-w.lower],[w.upper-w.Q]],fmt='s' if j in (1,3) else 'o',ms=5.3,lw=1.1,color=ink if j in (0,2) else cobalt,mfc='white' if j in (0,2) else cobalt,capsize=3)
 ax.set_xlabel('Cache interaction, Q (ms)')
 ax.set_xlim(-125,90);ax.set_xticks([-100,-50,0,50])
 f.text(.52,.91,'Mean and 95% bootstrap interval',ha='center',fontsize=10)
 finish('intervals')
def models():
 rows=[]
 for _,r in g.query('p in @main and K==1 and z==0 and cache==0 and D==1200').iterrows():
  for label,d in [('issuer_ref',4-r.inter-5),('proof20',-r.inter-5-r.leafSig+32*20+128),('proof30',-r.inter-5-r.leafSig+32*30+128),('ocsp',8+r.ocsp),('sct',4+2+2*(2+47+71))]:
   rows.append([r.p,r.rep,label,d,r.F+d,r.F+d>3*r.R-r.prior])
 save(pd.DataFrame(rows,columns=['p','rep','scenario','delta','tls','certain_excess']).set_index(['p','rep','scenario']),'models')
def fmt(k,txt):Path('tex/'+k+'.tex').write_text(txt.rstrip()+'\n')
def lines(arr):return ''.join(' & '.join(map(str,row))+r' \\'+'\n' for row in arr)
def tables():
 b=g.query('K==1 and z==0 and cache==0 and D==1200')
 arr=[]
 for p,v in b.groupby('p',sort=False):
  m=v.median(numeric_only=True)
  arr.append([p,*[int(m[k]) for k in ['leaf','inter','wire']],f'{m.wire/(3*m.R):.2f}',int(m.blocks),int(m['rounds'])])
 fmt('chains',lines(arr))
 a=pd.read_csv('tables/paths.csv')
 arr=[]
 for (path,c),s in a.groupby(['path','cache']):
  m,l=s.iloc[0],s.iloc[1]
  arr.append([path,'warm' if c else 'full',f'{m.ms:.1f}',f'{l.ms:.1f}',f'{m.ms-l.ms:.1f}',int(round(l.up-m.up)),int(round(m.p95)),int(round(l.p95))])
 fmt('paths',lines(arr))
 a=pd.read_csv('tables/contrasts.csv').query('K==1 and arm==2')
 fmt('effect',lines([[k,*[f'{x:.3f}' for x in [r.interaction,r.low,r.high]]] for k,(_,r) in zip(['Requests','UDP bytes','Blocks','Depth','Mean (ms)','p95 (ms)'],a.iterrows())]))
 a=pd.read_csv('tables/rank.csv')
 fmt('choice',lines([[k,*[int(r[x]) for x in ['wire','pre','blocks','rounds']]] for k,j in zip(['Cache, 1452, Brotli','1452 only','Issuer cached','Issuer 44','Brotli','zlib','Zstandard'],[7,5,4,6,2,1,3]) for r in [a.iloc[j]]]))
if __name__=='__main__':models();tables();plots()
