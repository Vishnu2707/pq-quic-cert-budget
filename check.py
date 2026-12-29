"""Release verification. Use from the bundle root."""
from analyze import *
from display import fmt,lines
import hashlib,re,sys
v=pd.read_csv('h1/tables/variants.csv').set_index('variant')
def count(s):
 if not s:return ''
 a=v.loc[s];return '%d/%d'%(a.allnew,a.n)
def h1():
 r=[(k,*map(count,t)) for k,t in zip(['OpenSSL','ngtcp2/BoringSSL','aioquic','quic-go','picoquic','quiche'],[('ssl-classic','ssl-one','ssl-two'),('curl-classic','','curl-two'),('','','aio'),('','go-one','go-two'),('','pico',''),('','','quiche')])]
 h=v[v.delivery=='one'].loc['ng']
 r.append(('ngtcp2/GnuTLS',r'\multicolumn{3}{r}{Classical pair %d/%d}'%(h.allnew,h.n)))
 fmt('archive',lines(r))

def numeric_tokens(source):
 # Preserve signs, decimal points, thousands separators, order and adjacent units.
 tokens=re.findall(r'[+-]?(?:\d+(?:(?:\{,\}|,|\.)\d+)*|\.\d+)(?:\\%|%|[a-zA-Z]+)?',source)
 return tokens
def numeric_signature(source):
 tokens=numeric_tokens(source)
 return [len(tokens),hashlib.sha256('\n'.join(tokens).encode()).hexdigest()]
def compare_release():
 import json
 baseline=json.loads(Path('refs/values-before.json').read_text())
 current={k:v for k,v in locks().items() if k.endswith('.csv')}
 assert current==baseline['csv'], 'Original data or derived tables changed'
 for path in ['tex/'+name+'.tex' for name in ('archive','chains','chaintable','choice','deploytable','effect','paths','pathtable','recheck')]:
  expected=baseline['retained'][path]
  assert numeric_signature(Path(path).read_text())==expected,path
 from collections import Counter
 original=json.loads(Path('refs/retained-numbers.json').read_text())
 changed=' '.join(Path('tex/'+k+'.tex').read_text() for k in ['body','results'])
 changed+=re.search(r'\\abstract\{(.*)\}',Path('tex/main.tex').read_text()).group(1)
 tokens=Counter(numeric_tokens(changed))
 assert not (Counter(original)-tokens),'Missing numbers in report: '+str(Counter(original)-tokens)
 print(len(current),'unchanged CSV files. All original body, result and abstract numeric values retained. Table numbers and sensitivity paragraph match in order.')

def validation():
 compare_release()
 assert len(v)==16 and v.n.sum()==4536 and v.allnew.sum()==1691
 for val,ct,hit in [('one',1026,216),('split',3509,1475)]:
  rows=v[v.delivery==val];assert rows.n.sum()==ct and rows.allnew.sum()==hit
 assert len(g)==1872 and len(n)==576 and len(t)==9216 and len(x)==4096
 assert x.seed.nunique()==256 and t.seed.nunique()==64 and set(t.seed).isdisjoint(x.seed)
 assert (x.groupby('seed').size()==16).all() and (t.groupby('seed').size()==144).all()
 assert x.groupby(['seed','cache']).F.nunique().max()==1
 assert all(z.ok.min()==1 for z in [n,g,t,x,get('boundary'),get('cliff'),get('order')])
 assert not t.duplicated(['seed','K','path','p','arm']).any() and not x.duplicated(['seed','cache','path','H']).any()
 assert list(t.groupby(['arm','K']).honor.sum())==[0,140,140,0,0,0,0,0,0]
 assert g.groupby('K').H.first().tolist()==[254,1438,1476,1438]
 assert (g.honor==0).all() and not pd.read_csv('tables/contrasts.csv').tost.any()
 a=g[g.z==0].set_index(cols).sort_index()
 c=n.set_index(cols).sort_index()
 j=(a.blocks!=c.blocks)|(a['rounds']!=c['rounds'])
 assert j.sum()==3 and set(a[j].index.get_level_values('p'))=={'EC-44'}
 assert list(a[j].wire.sort_values())==[3671,3671,3672]
 u=g[g.K!=4]
 assert ((u.wire+u.prior>3*u.R)==(u.blocks>0)).all() and (u.blocks>0).sum()==1086
 for K in range(3):
  f=u.query('K==@K and z==0 and cache==0')
  for names,num in [(main,15),(['EC-EC','RSA-RSA'],0)]:
   w=f[f.p.isin(names)];assert (w.wire>9*w.D).sum()==num
 assert [round(z,2) for z in pd.read_csv('tables/demand.csv').query('cache==0 and p in @main').groupby('z').saving.median()]==[0,2.45,2.46,2.47]
 q=get('cliff')
 assert ((q['rounds']==0)==((q['cache']==1)&(q.H>=1405))).all()
 assert (q.query('ng==1 and cache==1 and H==1405').pre==8672).all()
 assert q.query('ng==0 and cache==1 and H==1405 and z==0 and rep==0').wire.item()==8447
 assert list(get('slh').eval('leaf+inter'))==[16535,34999]
 y=x[x.path!='clean'].groupby(['cache','H','path','seed']).ms.mean().unstack(['cache','H'])
 z=y[1,1404]-y[1,1405]
 assert (z<0).sum()==339
 e=(z-y[0,1404]+y[0,1405]).groupby(level=1).mean()
 assert np.allclose(e,pd.read_csv('tables/pairs.csv').impaired)
 b=np.random.default_rng(62302).choice(e.values,size=(30000,len(e))).mean(axis=1)
 vals=[e.mean(),*np.quantile(b,[.025,.975]),e.median(),z.mean(),z.median(),(e.sum()-e.max())/255,(e.sum()-e.min())/255]
 expected=['21.51','8.76','34.42','5.32','23.93','2.85','20.24','22.79']
 assert [f'{a:.2f}' for a in vals]==expected
 print('Paired mean, CI, median, warm mean and median, leave-one-out range:',vals)
 rr=pd.read_csv("tables/replication.csv",index_col=0)
 assert [round(v,2) for v in rr.Q]==[-13.27,21.51,21.51,22.44]
 assert [round(v,2) for v in rr.loc["new",["lower","upper","losses"]]]==[8,36.93,346]
 a=get("recheck");m=(x.ms!=a.ms)
 assert m.sum()==17 and (x.F[m]!=a.F[m]).all() and (x.ms-a.ms).abs().max()<.001
 assert get('fresh').ok.sum()==4096
 assert '925 distinct states found'  in Path('logs/tlc.txt').read_text()
 assert sum('Closed under the global context' in l for f in ['kernel','trace'] for l in Path('proofs/'+f+'.log').read_text().splitlines())==15
 for k in ['step','boundary','guard','two_reads']:assert 'VERIFICATION SUCCESSFUL' in Path('proofs/'+k+'.log').read_text()
 s=Path('tex/main.tex').read_text()
 assert all(v in s for v in expected[:3])
 assert all(('H'+str(i)+'.') in Path('tex/hypotheses.tex').read_text() for i in range(1,5))
 print('All sample, budget, timing, proof-log and source checks passed.')
def locks():
 out={}
 for pattern in ['tex/*.tex','data/*.csv','tables/*.csv','figures/*.pdf','h1/tables/*.csv']:
  for p in sorted(Path('.').glob(pattern)):
   if p.name=='localmaps.tex':continue
   out[str(p)]=hashlib.sha256(p.read_bytes()).hexdigest()
 return out
if __name__=='__main__':
 import json
 def verify():
  prior=json.loads(Path('release.json').read_text());cur=locks()
  if prior!=cur:raise SystemExit('Release mismatch: '+str([k for k in set(prior)|set(cur) if prior.get(k)!=cur.get(k)]))
 if sys.argv[1:]==['generate']:h1()
 else:verify();validation()
