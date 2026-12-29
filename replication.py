from analyze import *
def compute(s):
 assert s.ok.min()==1 and not s.duplicated(['seed','path','cache','H']).any()
 y=s[s.path!='clean'].pivot(index=['seed','path'],columns=['cache','H'],values='ms')
 a=y[1,1404]-y[1,1405];b=y[0,1404]-y[0,1405]
 e=(a-b).groupby(level='seed').mean()
 ci=np.quantile(np.random.default_rng(62302).choice(e.values,(30000,len(e))).mean(axis=1),[.025,.975])
 return [len(e),a.mean(),b.mean(),e.mean(),*ci,(a<0).sum()]
if __name__=='__main__':
 r=get('recheck');f=get('fresh')
 assert set(r.seed)==set(x.seed) and set(f.seed)==set(range(990256,990512))
 rows=[compute(d) for d in (x[x.seed<990008],x,r,f)]
 u=pd.DataFrame(rows,index=['first8','primary','repeated','new'],columns='seeds warm full Q lower upper losses'.split())
 print(u.to_string())
 save(u,'replication')
 print('Repeat timing mismatches:',(x.ms!=r.ms).sum())
