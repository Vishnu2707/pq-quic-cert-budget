import requests,concurrent.futures as cf
from pathlib import Path
urls={
'msquic':'https://raw.githubusercontent.com/microsoft/msquic/v2.5.4/src/core/crypto.c',
'openssl':'https://raw.githubusercontent.com/openssl/openssl/openssl-3.5.7/ssl/quic/quic_rx_depack.c',
'lsquic':'https://raw.githubusercontent.com/litespeedtech/lsquic/v4.3.0/src/liblsquic/lsquic_mini_conn_ietf.c',
'rfc9846':'https://datatracker.ietf.org/doc/rfc9846/'}
def go(k):
 try:
  r=requests.get(urls[k],timeout=15);print(k,r.status_code,len(r.content));r.raise_for_status();Path('work/'+k).write_bytes(r.content)
 except Exception:pass
with cf.ThreadPoolExecutor(8) as w:list(w.map(go,[k for k in urls if k!='dblp']))
