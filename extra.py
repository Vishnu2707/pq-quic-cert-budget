from lab import *
def sweep():
 for D in [1452,1484,1485,1486,1487,1500,1523,1524,1525]:
  for p in ['EC-EC','44-EC','65-65','44-44']:
   for K in [0,1,2,4]:
    for ng in [False,True]:
     r=run(p,K,D,ng=ng)
     assert r['ok']
     yield dict(**r,ng=int(ng),wire=0 if ng else run(p,K,D,cal=True))
for j,r in enumerate(sweep()):
 if not j:w=csv.DictWriter(sys.stdout,fieldnames=r);w.writeheader()
 w.writerow(r)
