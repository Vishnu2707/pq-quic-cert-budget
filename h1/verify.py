"""Independent replay. Uses byte sets and the pre-frame contiguous frontier."""
import json, csv, gzip, collections
from pathlib import Path
t={int(x['block']):x for x in csv.DictReader(open('tables/connections.csv'))}
assert len(t)==4536
changes=[];stats=collections.Counter();sums=collections.Counter()
for ln in gzip.open('evidence/default.jsonl.gz'):
 r=json.loads(ln)
 b=r['block'];v=t.pop(b);h=r['H'];s=set();front=0;calls=0;contrib=0;through=0
 found=False;gap=0;post=0;new=0
 for i,(ranges,observed,o,f,pre) in enumerate(r['trace'],1):
  before=s.copy();un=set();pred=0;any_stall=False
  for a,z in ranges:
   frame=set(range(a,z))
   prev=front
   s.update(frame);un.update(frame)
   while front in s:front+=1
   if front==prev and not calls:
    pred=1;calls+=1
   if front==prev:any_stall=True
  if pred!=observed:changes.append((b,i,pred,observed))
  assert bool(un&before)==o and bool(un-before)==f
  if not found:
   through+=1
   contrib+=int(bool(un-before))
   found=front==h
  if observed and not un&before and un:
   new+=1
   post+=int(len(s)>front)
   gap+=int(len(s)==front and any_stall)
  if o and f:raise AssertionError('unexpected mixed read')
 assert (h==0 and not s) or s==set(range(h))
 for k,y in [('contributing',contrib),('reads_to_cover',through),('allnew',new),('postgap',post),('temporary',gap)]:
  assert int(v[k])==y,(b,k,v[k],y)
 if new:assert r['outstanding']==0
 stats[contrib,'requests']+=new;stats[contrib,'n']+=1
 if r['client']=='curl-classic':
  sums['curl-classic with exactly one CRYPTO read']+=int(len(r['trace'])==1)
  sums['curl-classic multi-frame first read']+=int(len(r['trace'][0][0])>1)
 if r['client'] in ('curl-classic','curl-two') and r['path']=='clean':
  sums[r['client']+' Clean attempts']+=1
  sums[r['client']+' Clean with a PING']+=int(r['pings']>0)
 if b==182:
  Path('evidence/example.json').write_text(json.dumps(r,indent=2)+'\n')
  print('block 182',r['trace'])
assert not t
print('Number of contributing UDP reads and request rates')
for n in sorted({k[0] for k in stats}):
 p=stats[n,'requests'];d=stats[n,'n']
 print(n,p,d,100*p/d)
for k,val in sums.items():print(k,val)
print('First nonadvancing frame replay, read discrepancies',len(changes),changes[:4])
print('Rows with one prior-trigger exception',[(x['block'],x['variant']) for x in csv.DictReader(open('tables/connections.csv')) if x['gap_seen']!=x['allnew']])
print('Verified the independent set reconstruction for every attempt.')
assert not changes
print('Descriptive Clean check on the ordinary BoringSSL variants')
for v in ('curl-classic','curl-two'):
 d=[r for r in map(json.loads,gzip.open('evidence/default.jsonl.gz')) if r['client']==v and r['path']=='clean']
 print(v,'H, number of first-read frames, callback, pre after read 1, PINGs through endpoint')
 print(collections.Counter((r['H'],len(r['trace'][0][0]),r['trace'][0][1],r['trace'][0][4],r['pings']) for r in d))
