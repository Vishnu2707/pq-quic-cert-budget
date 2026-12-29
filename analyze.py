import pandas as pd,numpy as np
from pathlib import Path
def get(k):return pd.read_csv('data/'+k+'.csv')
def save(x,k):x.to_csv('tables/'+k+'.csv',float_format='%.7f')
g,n,t,x=map(get,['grid','ng','timed','paired'])
main=['44-44','65-65','87-87']
cols=['p','D','K','cache','rep']
def contrast():
 assert t.ok.min()==1 and t.rounds.min()>=0
 N=t.seed.nunique()
 rng=np.random.default_rng(62301)
 samples=rng.integers(0,N,(30000,N))
 weights=np.array([np.bincount(b,minlength=N) for b in samples])/N
 def stat(a,how):
  if how=='p95':
   return np.array([np.quantile(a,.95,method='higher')]+[u for s in np.array_split(samples,100) for u in np.quantile(a[s],.95,axis=(1,2),method='higher')])
  m=a.mean(axis=1)
  return np.r_[m.mean(),weights@m]
 rows=[]
 for outcome in ['honor','pre','blocks','rounds','ms','p95']:
  a=t.pivot(index='seed',columns=['K','arm','p','path'],values='ms' if outcome=='p95' else outcome).sort_index(axis=1)
  v={}
  for K in range(3):
   for arm in range(3):
    v[K,arm]=stat(a[K,arm][main].values,outcome)-stat(a[K,arm]['EC-EC'].values,outcome)
  for K in [1,2]:
   for arm in [1,2]:
    y=v[K,0]-v[K,arm]-v[0,0]+v[0,arm]
    m={'ms':5,'p95':15}.get(outcome)
    tail=.05/8 if m else .025/16
    l,h=np.quantile(y[1:],[tail,1-tail])
    rows.append([outcome,K,arm,y[0],l,h,bool(m and l>-m and h<m and np.ptp(y[1:])>1e-9)])
 save(pd.DataFrame(rows,columns='metric K arm interaction low high tost'.split()).set_index(['metric','K','arm']),'contrasts')
def report():
 for a in [g,n,t,x]:assert a.ok.min()==1
 idx=['path','cache','H']
 v=x.groupby(idx)
 y=v[['ms','pre','blocks','rounds','up','down']].mean()
 y['p95']=v.ms.quantile(.95);save(y,'paths')
 s=x.pivot(index='seed',columns=idx,values='ms')
 d=s.xs(1404,level=2,axis=1)-s.xs(1405,level=2,axis=1)
 e=d.xs(1,level=1,axis=1)-d.xs(0,level=1,axis=1)
 e['impaired']=e.drop(columns='clean').mean(axis=1)
 save(e,'pairs')
 b=np.random.default_rng(62302).choice(e.impaired.to_numpy(),size=(30000,len(e))).mean(axis=1)
 print('estimate',e.mean(),np.quantile(b,[.025,.975]))
 save(t.groupby(['K','arm','p','path'])[['asks','honor','pre','blocks','ms','rounds','up','down']].mean(),'policy')
 save(t.groupby(['K','arm','p','path']).ms.quantile(.95),'policy95')
 a=g[g.z==0].set_index(cols).sort_index()
 c=n.set_index(cols).sort_index()
 assert c.index.equals(a.index)
 print('discordance',(c[['blocks','rounds']]!=a[['blocks','rounds']]).sum())
 b=g[g.K!=4].copy();b['rho']=b.wire/(3*b.R);b['over']=b.wire>9*b.D;b['short']=b.wire+b.prior>3*b.R
 b['shortactual']=b.blocks>0
 b['saving']=100*(1-b.wire/b.merge(b[b.z==0][cols+['wire']],on=cols,suffixes=['','_base']).wire_base.values)
 save(b.set_index(cols+['z'])[['wire','F','cert','prior','R','rho','over','short','shortactual','saving']],'demand')
 print('prediction',pd.crosstab(b.short,b.shortactual))
 u=b[(b.cache==0)&(b.p.isin(main))]
 print('median savings',u.groupby('z').saving.median())
 print('over',u[u.z==0].groupby('K').over.sum())
 print('pressure',u[u.z==0].groupby(['p','D','K']).wire.median())
 base=b.query("p=='65-65' and K==1 and z==0 and cache==0 and D==1200").set_index('rep')
 res=[]
 for p,D,cache,z in [('65-65',1200,0,k) for k in range(4)]+[('65-65',1200,1,0),('65-65',1452,0,0),('65-44',1200,0,0),('65-65',1452,1,2)]:
  h=b[(b.p==p)&(b.K==1)&(b.D==D)&(b.cache==cache)&(b.z==z)].set_index('rep')
  m=['wire','pre','blocks','rounds']
  res.append([p,D,cache,z,*(base[m]-h[m]).median()])
 save(pd.DataFrame(res,columns=['p','D','cache','z']+m).set_index(['p','D','cache','z']),'rank')
 save(get('cliff').groupby(['cache','H','ng','z'])[['pre','wire','ms','blocks','rounds','up']].median(),'cliff')
 save(get('order').set_index(['K','swap','ng','arm'])[['prior','pre','blocks','rounds','ms','honor']],'order')
 if len(t)==9216:
  assert len(g)==1872 and len(n)==576 and len(x)==4096
if __name__=='__main__':report();contrast()
