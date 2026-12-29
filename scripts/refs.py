import requests,bs4,json,re,concurrent.futures as cf
from pathlib import Path
rfc='9000 9001 9002 8879 10024 9881 9909 9846 8446'.split()
docs=['rfc'+i for i in rfc]+'draft-ietf-tls-cert-abridge draft-ietf-tls-mldsa draft-ietf-plants-merkle-tree-certs draft-davidben-tls-trust-expr draft-ietf-tls-trust-anchor-ids'.split()
urls={k:'https://datatracker.ietf.org/doc/'+k+'/' for k in docs}
urls.update({k:'https://arxiv.org/abs/'+k for k in ['2612.10400','2612.12600','2405.09264']})
urls.update({str(k):'https://csrc.nist.gov/pubs/fips/'+str(k)+'/final' for k in [203,204,205]})
urls.update({k:'https://api.crossref.org/works/'+k.replace("/","%2F") for k in ['10.1145/3555050.3569123','10.1145/3646547.3689022','10.17487/RFC10024','10.17487/RFC9846','10.14722/ndss.2020.24203','10.1007/978-3-030-44223-1_5']})
def get(k):
 u=urls[k]
 try:
  r=requests.get(u,timeout=25);r.raise_for_status()
  if 'crossref' in u:
   x=r.json()['message'];t=str([x['title'],[a['given']+' '+a['family'] for a in x['author']],x.get('container-title'),x['published'],x.get('page'),x['DOI']])
  else:
   soup=bs4.BeautifulSoup(r.content,'html.parser');t=' '.join(soup.get_text(' ',strip=True).split())
   if k in docs:t=t[:t.index(' Skip')]+ ' '+t.split('Document Type')[-1][:330]
   elif 'arxiv' in u:t=t[t.find('Submitted on'):][:1350]
   else:t=t[t.find('FIPS '+k):][:450]
  return f'### [{k}]({u})\n\n{t}\n'
 except Exception as e:return f'### {k} {e}\n'
with cf.ThreadPoolExecutor(8) as w:Path('refs/records.md').write_text('\n'.join(w.map(get,urls)))
