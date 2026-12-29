from lab import *
from aioquic.quic.packet import pull_quic_transport_parameters,push_quic_transport_parameters
from aioquic.buffer import Buffer,BufferWriter
class Compact(QuicConnection):
 def _serialize_transport_parameters(self):
  tp=pull_quic_transport_parameters(Buffer(data=super()._serialize_transport_parameters()))
  tp.version_information=tp.max_ack_delay=tp.ack_delay_exponent=None
  b=BufferWriter();push_quic_transport_parameters(b,tp)
  return bytes(b)
 def _initialize(self,*a,**kw):
  super()._initialize(*a,**kw)
  self.tls._signature_algorithms=[0x904]
def sample():
 base=run('44-44',1,1452,driver=Compact)['H']
 for rep in range(3):
  for cache in [0,1]:
   for h in [1403,1404,1405,1406]:
    for ng in [False,True]:
     for z in ([0] if ng else [0,2]):
      def trial(cal=False):return run('44-44',1,1452,z,cache,rep,ng=ng,driver=Compact,extra=h-base-1,cal=cal)
      r=trial();assert r['H']==h and r['ok'],r
      yield dict(**r,ng=int(ng),wire=0 if ng else trial(True))
def diag():
 for ng in [False,True]:
  for K in [1,2,4]:
   for swap in [0,1]:
    for arm in ([0] if ng else [0,1,2]):
     r=run('65-65',K,ng=ng,arm=arm,swap=swap)
     yield dict(**r,ng=int(ng),swap=swap)
if __name__=='__main__':
 for name,seq in [('cliff',sample()),('order',diag())]:
  with open('data/'+name+'.csv','w') as f:
   for j,r in enumerate(seq):
    if not j:w=csv.DictWriter(f,fieldnames=r);w.writeheader()
    w.writerow(r)
