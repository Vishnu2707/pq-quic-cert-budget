from cliff import *
w=None
for seed in range(990000,990000+int(sys.argv[1])):
 seed+=int(sys.argv[2]) if len(sys.argv)>2 else 0
 for path in paths:
  for cache in (0,1):
   for extra in (7,8):
    r=run('44-44',1,1452,cached=cache,rep=seed,seed=seed,driver=Compact,extra=extra,path=path)
    if not w:w=csv.DictWriter(sys.stdout,fieldnames=r);w.writeheader()
    w.writerow(r)
 sys.stdout.flush()
