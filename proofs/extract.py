from pathlib import Path
import hashlib
s=Path('../research/adapter.c').read_text()
assert 'static unsigned char seen[1024],' in s
obs=s[s.index('void observe_range('):s.index('int defer_probe(')]
guard=s[s.index(' if(!rv && modified && pending)'):s.index(' return rv;',s.index(' if(!rv && modified && pending)'))]
assert 'for(;a<b;a++)' in obs and 'novel=pending=0;' in s
assert 'memset(seen,0,sizeof seen);overflow=0;' in s
print('adapter.c SHA256',hashlib.sha256(s.encode()).hexdigest())
Path('extracted.h').write_text(obs+'\nvoid decide(int rv){\n'+guard+'}\n')
start=s.index(" novel=pending=0;")
end=s.index(" int rv=ngtcp2_conn_read_pkt", start)
with open("extracted.h","a") as f:
 f.write('void start_read(void){\n'+s[start:end]+'}\n')
