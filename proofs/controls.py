from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess as sp
source=Path("extracted.h").read_text()
for entry,old,new,target in [
 ("two_reads","novel=pending=0;","pending=0;","per read reset"),
 ("step","novel|=","novel=","exact novelty"),
 ("step","seen[a/8]|=m","seen[a/8]=m","pointwise set union"),
 ("boundary","b>8192","b>=8192","sticky fallback"),
 ("guard","novel&&!overflow","novel","eligible fallback or duplicate invokes probe")]:
 assert source.count(old)==1
 with TemporaryDirectory() as td:
  d=Path(td)
  (d/"harness.c").write_bytes(Path("harness.c").read_bytes())
  (d/"extracted.h").write_text(source.replace(old,new))
  r=sp.run(["cbmc","harness.c","--function",entry,"--unwind","2","--unwinding-assertions"],cwd=d,stdout=sp.PIPE,text=True)
  assert r.returncode==10 and target+": FAILURE" in r.stdout,(r.returncode,r.stdout[-900:])
  print(entry,old,"->",new,": detected by",target)
