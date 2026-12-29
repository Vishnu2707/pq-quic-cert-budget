"""Primary analysis using integers as offset bitmaps. Uses Python 3.12 standard library."""
import gzip,itertools,json,hashlib,csv
from pathlib import Path
def read():
 raw=gzip.decompress(Path('evidence/default.jsonl.gz').read_bytes())
 assert hashlib.sha256(raw).hexdigest() in Path('evidence/extract.log').read_text()
 return [json.loads(s) for s in raw.splitlines()]
names={'ssl':'OpenSSL','aio':'aioquic','pico':'picoquic','go':'quic-go','curl':'ngtcp2/BoringSSL','ng':'ngtcp2/GnuTLS','quiche':'quiche'}
def analyze(q):
 assert q['arm']==0 and q['skip']==0
 H=q['H'];target=(1<<H)-1
 seen=0;upto=adds=0;done=False;new=repeat=mixed=gap=transient=post=0
 for pos,(rs,n,o,f,pre) in enumerate(q['trace'],1):
  prior=seen;u=0;within=False
  for a,b in rs:
   assert 0<=a<=b<=8192
   m=(1<<b)-(1<<a)
   u|=m;seen|=m
   within|=bool(seen&(seen+1))
  old=bool(u&prior);fresh=bool(u&~prior)
  assert (old,fresh)==(o,f) and u and H and not (u&~target)
  if not done:
   upto+=1;adds+=int(fresh)
   done=seen==target
  if n:
   assert n==1
   repeat+=int(not fresh);mixed+=int(old and fresh)
   if fresh and not old:
    new+=1
    post+=int(bool(seen&(seen+1)))
    transient+=int(within and not bool(seen&(seen+1)))
  gap|=int(within and fresh and not old)
 assert q['req']==new+mixed+repeat<=1
 assert new==post+transient
 key={(): 'unknown',(29,):'K0',(4588,):'K1',(4588,29):'K2',(29,23):'classical pair'}[tuple(q['shares'])]
 assert done==bool(q['shares'])
 band='missing' if not done else '<=1200' if H<=1200 else '1201-1452' if H<=1452 else '>1452'
 return dict(block=q['block'],seed=q['seed'],path=q['path'],build=names[q['client'].split('-')[0]],variant=q['client'],groups='+'.join(map(str,q['shares'])) or 'missing',key=key,H=H,band=band,reads_to_cover=upto,contributing=adds,delivery=('one' if adds==1 else 'split') if done else 'unknown',up_drops=q['drops'][0],down_drops=q['drops'][1],echo=int(q['status']=='ok'),reads=len(q['trace']),allnew=new,repeat=repeat,mixed=mixed,postgap=post,temporary=transient,gap_seen=gap,pending=q['outstanding'],probe_pings=q['pings'],pre=q['pre'])
def save(name,records):
 with open('tables/'+name+'.csv','w',newline='') as f:
  w=csv.DictWriter(f,list(records[0]),lineterminator='\n')
  w.writeheader();w.writerows(records)
def group(d,keys):
 keys=keys.split()
 key=lambda r:tuple(r[f] for f in keys)
 out=[]
 for idx,g in itertools.groupby(sorted(d,key=key),key):
  v=list(g);L=[r['H'] for r in v];x=dict(zip(keys,idx))
  x.update(n=len(v),Hmin=min(L),Hmax=max(L))
  for f in ['allnew','repeat','mixed','postgap','temporary','pending','probe_pings','echo']:
   x[f]=sum(r[f] for r in v)
  x['pct']=100*x['allnew']/len(v) if v[0]['H'] else ''
  out.append(x)
 return out
if __name__=='__main__':
 d=sorted(map(analyze,read()),key=lambda r:r['block'])
 assert [r['block'] for r in d]==list(range(4536))
 assert len({(r['path'],r['seed'],r['build']) for r in d})==4536
 assert [sum(r[k] for r in d) for k in ['allnew','repeat','mixed','reads','echo']]==[1691,162,0,9092,4535]
 save('connections',d)
 for name,keys in [('size_exact','build key groups variant H contributing reads_to_cover'),('variants','build key variant delivery'),('shares','build key groups delivery'),('bands','band delivery'),('delivery','delivery'),('contributions','contributing reads_to_cover'),('paths','build key variant path delivery'),('by_count','build key variant contributing reads_to_cover')]:
  save(name,group(d,keys))
 for kind,f in [('all',lambda r:True),('clean',lambda r:r['path']=='clean'),('no_up_loss',lambda r:r['up_drops']==0),('no_loss',lambda r:r['up_drops']==r['down_drops']==0)]:
  s=[r for r in d if f(r)]
  print(kind,len(s))
  p=group(s,'build key variant delivery')
  save('sensitivity_'+kind,p)
  for r in p:
   if kind=='all' or r['variant'] in ('curl-classic','curl-two','ssl-classic','ssl-one','ssl-two'):
    print(r['variant'],r['delivery'],r['allnew'],r['n'],r['Hmin'],r['Hmax'],r['postgap'],r['temporary'],r['probe_pings'])
 print(group(d,'delivery'))
 print('gap on new read vs callback',sum(r['gap_seen']!=r['allnew'] for r in d))
 print('request where CRYPTO pending',sum(r['pending']*r['allnew'] for r in d))
 print('R0 overall fraction of all-new requests on split',sum(r['allnew'] for r in d if r['contributing']>=2)/1691)
 print('curl-classic requests with probe PING',sum(bool(r['probe_pings']) and r['allnew'] for r in d if r['variant']=='curl-classic'))
