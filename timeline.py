from cliff import *
def timing():
 w=csv.writer(sys.stdout)
 w.writerow('p K cache H opening ms received tx left ready depth blocks echo'.split())
 for p,K,cache,extra in [('EC-EC',0,0,0),('44-44',1,0,8),('44-44',1,1,7),('44-44',1,1,8)]:
  tr=[]
  r=run(p,K,1452,cached=cache,extra=extra,driver=Compact if K else QuicConnection,trace=tr)
  assert r['ok']
  for a in tr:w.writerow([p,K,cache,r['H'],r['opening'],*a,r['ms']])
if __name__=='__main__':timing()
