from certs import *
import csv,hashlib,math,sys,ctypes as ct
from heapq import heappush,heappop
from types import SimpleNamespace
from aioquic import tls
from aioquic.quic.connection import QuicConnection,QuicConfiguration
from aioquic.quic.events import StreamDataReceived,ConnectionTerminated
assert 'work/vendor' in tls.__file__
from random import Random
class Channel:
 def __init__(self,seed,p,B):
  self.r=Random(seed)
  self.bad=self.r.random()<p
  self.mean=(B*(1-p)/p/1000,B/1000)
  self.edge=self.hold()
 def hold(self):
  return self.r.expovariate(1/self.mean[self.bad])
 def lost(self,t):
  while self.edge<=t:
   self.bad=not self.bad
   self.edge+=self.hold()
  return self.bad
class Receiver(QuicConnection):
 def _initialize(self,*a,**k):
  super()._initialize(*a,**k)
 def _handle_crypto_frame(self,ctx,ft,b):
  if ctx.epoch==tls.Epoch.INITIAL:
   pos=b.tell();a=b.pull_uint_var();n=b.pull_uint_var();end=a+n
   self.strict=end<=self._crypto_streams[ctx.epoch].receiver.starting_offset()
   self.study.ranges.append((a,end))
   if end>8192:self.overflow=True
   else:
    self.hello[a:end]=b.pull_bytes(n)
    mask=((1<<n)-1)<<a
    self.fresh|=bool(mask&~self.seen)
    self.seen|=mask
   b.seek(pos)
  super()._handle_crypto_frame(ctx,ft,b)
  if self.reset:
   self._crypto_retransmitted=False;self.reset=False
 def _write_ping_frame(self,*a,**k):
  super()._write_ping_frame(*a,**k)
  if k.get('comment')=='probe':self.study.pings+=1
 def arm(self,study):
  self.study=study;self.seen=0;self.overflow=self.reset=False;self.hello=bytearray(8192)
  self.real=self._loss.reschedule_data
  def hook(**kw):
   if not kw.get('speed_up_handshake'):return self.real(**kw)
   st=self.study
   live=sum(pkt.is_crypto_packet for space in self._loss.spaces if not space.is_application_data for pkt in space.sent_packets.values())
   st.asks+=1;st.outstanding+=int(bool(live));st.candidate+=1
   if st.r==2:self.pending=kw
   elif st.r==3 or (st.r==1 and not self.strict):
    st.skip+=1
    if st.r==1:self.reset=True
   else:self.real(**kw)
  self._loss.reschedule_data=hook
 def receive_datagram(self,*a,**k):
  self.pending=None;self.fresh=False
  super().receive_datagram(*a,**k)
  if self.pending:
   if self.fresh and not self.overflow:
    self.study.skip+=1;self._crypto_retransmitted=False
   else:self.real(**self.pending)
def events(q,side,payload,echo):
 while (ev:=q.next_event()) is not None:
  if isinstance(ev,ConnectionTerminated):raise RuntimeError(ev)
  if isinstance(ev,StreamDataReceived):
   assert ev.stream_id==0
   echo[side]+=ev.data
   if ev.end_stream:
    assert echo[side]==payload
    if side:q.send_stream_data(0,payload,end_stream=True)
addr=('127.0.0.1',443)
I,J=tls.Epoch.INITIAL,tls.Epoch.HANDSHAKE
paths=['clean','radio','timed1','timed8']
def run(p='65-65',K=1,D=1200,z=0,cached=0,rep=0,arm=0,path='clean',seed=0,cal=False,ng=False,driver=QuicConnection,extra=0,swap=False,trace=None):
 root,inter,leaf,key,_=chain(p,rep)
 tls.CACHED=[inter] if cached else []
 tls.ALG=z
 tls.K=K
 c=driver(configuration=QuicConfiguration(is_client=True,cadata=root.public_bytes(Encoding.PEM),server_name='test.example',alpn_protocols=['pq']+(['b'*extra] if extra else [])+(['a'*199]*5+['a'*183] if K==4 else []),max_datagram_size=D))
 c.connect(addr,now=0.)
 H=c._crypto_streams[I].sender._buffer_stop
 st=SimpleNamespace(r=arm,ranges=[],candidate=0,pings=0,asks=0,skip=0,outstanding=0)
 if ng:
  import native
  lib=native.start(p,rep,cached,D)
  buf=ct.create_string_buffer(2048)
  s=None
 else:
  sc=QuicConfiguration(is_client=False,certificate=leaf,certificate_chain=[] if cached else [inter],private_key=key,max_datagram_size=D,alpn_protocols=['pq'])
  s=Receiver(configuration=sc,original_destination_connection_id=c.original_destination_connection_id);s.arm(st)
 q=[c,s];echo=[b'',b''];payload=hashlib.sha256(str(seed).encode()).digest()
 heap=[];t=0.;end=[0.,0.];traffic=[0,0];depth=[0,0];blocks=set()
 loss=[.05,.03];rng=[Random(100*seed+i) for i in range(2)]
 channels=[Channel(100*seed+10+i,loss[i],8 if path=='timed8' else 1) for i in range(2)]
 R=prior=F=pre=honor=new=0;rounds=-1;reads=[];received=0;initial=[]
 def tx(i):
  nonlocal pre,rounds
  if ng and i:
   batch=[]
   while True:
    n=lib.emit(buf,ct.c_uint64(round(t*1e9)));assert n>=0,n
    if not n:break
    batch.append((buf.raw[:n],None))
  else:batch=q[i].datagrams_to_send(now=t)
  for data,_ in batch:
   traffic[i]+=len(data)
   if not t:initial.append(len(data))
   speed=100 if path=='clean' else [5,20][i]
   end[i]=max(t,end[i])+8*len(data)/(speed*1e6)
   delay=(.01+(.001 if swap and not t and len(initial)==1 else 0)) if path=='clean' else .035+rng[i].uniform(-.003,.003)
   lost=(path=='radio' and Random(10000000*seed+10000*i+int(1000*end[i])).random()<loss[i]) or (path.startswith('timed') and channels[i].lost(end[i]))
   if not lost:heappush(heap,(end[i]+delay,sum(traffic),1-i,data,depth[i]+i))
  if not i:return
  if ng:
   left=lib.remaining();ready=lib.ready();room=lib.space()
  else:
   a=s._network_paths[0]
   left=-1 if a.is_validated else 3*a.bytes_received-a.bytes_sent
   assert a.is_validated or left>=0
   b=s._crypto_streams[J].sender
   ready=0 if not b._buffer_stop else (1 if b.highest_offset<b._buffer_stop else 2)
   room=s._loss.congestion_window-s._loss.bytes_in_flight
  if left>=0:pre=traffic[1]
  if rounds<0 and ready==2:rounds=depth[i]
  if rounds<0 and ready==1 and left==0 and room>=D:
   if not ng:assert not s.datagrams_to_send(now=t)
   blocks.add(received)
  if trace is not None:trace.append([round(t*1000,6),received,traffic[1],left,ready,rounds,len(blocks)])
 tx(0);ok=0;ms=5000;started=False
 for step in range(3000):
  prev=t
  t,i=min((lib.expiry()/1e9 if ng and j else (x.get_timer() if x._close_at is not None and x.get_timer()!=None else math.inf),j) for j,x in enumerate(q))
  t=max(t,prev+1e-6)
  recv=bool(heap and heap[0][0]<=t)
  if recv:t,_,i,data,d=heappop(heap);depth[i]=max(depth[i],d)
  if t>5:break
  if i and recv:received+=len(data)
  if ng and i:
   tm=ct.c_uint64(round(t*1e9))
   ret=lib.feed(data,len(data),tm) if recv else lib.tick(tm);assert ret==0,ret
   if not R and lib.ready():R,prior=received,traffic[1]
  else:
   if recv:
    st.ranges=[];st.candidate=0;oldskip=st.skip
    if i:old=s.seen
    q[i].receive_datagram(data,addr,now=t)
    if i and st.ranges:
     reads.append('/'.join(f'{a}-{b}' for a,b in st.ranges))
     if all(not ((old>>a)&((1<<(b-a))-1)) for a,b in st.ranges):
      new+=st.candidate;honor+=st.candidate-(st.skip-oldskip)
   else:q[i].handle_timer(now=t)
   if i and not R and s._crypto_streams[J].sender._buffer_stop:
    F=sum(s._crypto_streams[e].sender._buffer_stop for e in (I,J))
    R=s._network_paths[0].bytes_received;prior=traffic[1]
    if cal:
     s._network_paths[0].bytes_received=10**6
     s._loss._cc.congestion_window=10**6
   events(q[i],i,payload,echo)
   if c._handshake_complete and not started:
    assert c.tls.compressed==bool(z)
    started=True;c.send_stream_data(0,payload,end_stream=True)
   if echo[0]==payload:
    assert ng or s._handshake_complete
    ok=1;ms=1000*t;break
  tx(i)
  if cal and R:
   assert rounds==0
   return traffic[1]-prior
 else:raise RuntimeError
 return dict(p=p,K=K,D=D,z=z,cache=cached,rep=rep,arm=arm,path=path,seed=seed,H=H,opening='/'.join(map(str,initial)),ranges=';'.join(reads),R=R,prior=prior,F=F,pre=pre,asks=st.asks,new=new,honor=honor,live=st.outstanding,pings=st.pings,blocks=len(blocks),rounds=rounds,ok=ok,ms=round(ms,5),up=traffic[0],down=traffic[1])
def rows(task,count):
 if task=='timed':
  for seed in range(980000,980000+count):
   for path in paths:
    for K in range(3):
     for p in ['EC-EC','44-44','65-65','87-87']:
      for arm in range(3):yield run(p,K,seed=seed,path=path,arm=arm)
 else:
  for rep in range(count):
   for p in P:
    for D in [1200,1452]:
     for K in [0,1,2,4]:
      for cache in range(2):
       for z in range(1 if task=='ng' or K==4 else 4):
        args=(p,K,D,z,cache,rep)
        r=run(*args,ng=task=='ng')
        assert r['ok'],r
        r.update(sizes(p,rep,cache,z))
        if task!='ng':r['wire']=run(*args,cal=True)
        yield r
if __name__=='__main__':
 for j,row in enumerate(rows(sys.argv[1],int(sys.argv[2]))):
  if not j:w=csv.DictWriter(sys.stdout,fieldnames=row);w.writeheader()
  w.writerow(row)
  if j%48==0:sys.stdout.flush()
