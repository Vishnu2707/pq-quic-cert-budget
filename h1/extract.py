"""Run next to the prior gate directory. Only the frozen R0 rows enter Phase 0."""
from pathlib import Path
import json,hashlib,gzip
gate=Path('../gate')
expected=dict((f,h) for h,f in (s.split('  ') for s in (gate/'SHA256SUMS').read_text().splitlines()))
for f,h in expected.items():
 assert hashlib.sha256((gate/f).read_bytes()).hexdigest()==h,f
print(len(expected),'input digests verified')
out=[];blocks=set()
for i in range(2):
 name=f'evidence/arm{i}.jsonl'
 lines=(gate/name).read_bytes().splitlines(keepends=True)
 print(name,expected[name],len(lines))
 for line in lines:
  q=json.loads(line);b=q['block']
  assert q['worker']==i==b%2 and (b,q['arm']) not in blocks
  blocks.add((b,q['arm']))
  if q['arm']==0:out.append(line)
assert blocks=={(b,a) for b in range(4536) for a in range(4)}
raw=b''.join(out)
Path('evidence/default.jsonl.gz').write_bytes(gzip.compress(raw,mtime=0))
print('R0 records',len(out),'uncompressed hash',hashlib.sha256(raw).hexdigest())
