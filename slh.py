import subprocess as sp,tempfile,csv,sys
from pathlib import Path
from cryptography import x509
def build(a):
 with tempfile.TemporaryDirectory(dir='work') as d:
  def call(*args):return sp.run(['openssl',*args],capture_output=True,cwd=d,check=True).stdout
  row={'alg':a}
  for name,issuer in [('root',None),('inter','root'),('leaf','inter')]:
   cn='test.example' if name=='leaf' else name
   call('genpkey','-algorithm',a,'-out',name+'.key')
   call('req','-new','-key',name+'.key','-subj','/C=GB/O=Transport Research Lab/CN='+cn,'-out','csr')
   ext='basicConstraints=critical,CA:TRUE\nkeyUsage=critical,keyCertSign,cRLSign' if name!='leaf' else 'basicConstraints=critical,CA:FALSE\nkeyUsage=critical,digitalSignature\nsubjectAltName=DNS:test.example,DNS:www.test.example\nextendedKeyUsage=serverAuth'
   Path(d,'ext').write_text(ext+'\nsubjectKeyIdentifier=hash\n')
   call('x509','-req','-in','csr','-days','90','-out',name,'-extfile','ext',*(['-CA',issuer,'-CAkey',issuer+'.key'] if issuer else ['-signkey','root.key']))
   der=call('x509','-in',name,'-outform','DER')
   row[name]=len(der);row[name+'Sig']=len(x509.load_der_x509_certificate(der).signature)
  call('verify','-CAfile','root','-untrusted','inter','leaf')
  return row
for j,a in enumerate(['SLH-DSA-SHA2-128s','SLH-DSA-SHA2-128f']):
 row=build(a)
 if not j:w=csv.DictWriter(sys.stdout,fieldnames=row);w.writeheader()
 w.writerow(row)
