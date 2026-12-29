from cryptography.hazmat.primitives.asymmetric import rsa,ec,mldsa
from cryptography.hazmat.primitives.serialization import Encoding
from cryptography.hazmat.primitives import hashes
from cryptography import x509 as X
from cryptography.x509 import ocsp
from datetime import datetime,timezone,timedelta
from functools import lru_cache
import os
S=['EC','RSA','44','65','87']
P=[a+'-'+a for a in S]+[p for a in S[2:] for p in ('EC-'+a,a+'-EC')]+['65-44']
DER=Encoding.DER
def key(a):
 if a=='EC':return ec.generate_private_key(ec.SECP256R1())
 if a=='RSA':return rsa.generate_private_key(65537,2048)
 return getattr(mldsa,'MLDSA'+a+'PrivateKey').generate()
def alg(v):
 return hashes.SHA256() if isinstance(v,(ec.EllipticCurvePrivateKey,rsa.RSAPrivateKey)) else None
def name(t):
 return X.Name([X.NameAttribute(X.NameOID.COUNTRY_NAME,'GB'),X.NameAttribute(X.NameOID.ORGANIZATION_NAME,'Transport Research Lab'),X.NameAttribute(X.NameOID.COMMON_NAME,t)])
def cert(t,k,issuer,sign,leaf):
 now=datetime.now(timezone.utc).replace(microsecond=0)
 b=X.CertificateBuilder().issuer_name(name(issuer)).subject_name(name(t)).serial_number(X.random_serial_number()).public_key(k.public_key()).not_valid_before(now-timedelta(days=1)).not_valid_after(now+timedelta(days=90 if leaf else 365))
 def add(x,c=False):
  nonlocal b
  b=b.add_extension(x,c)
 add(X.BasicConstraints(ca=not leaf,path_length=None),True)
 add(X.KeyUsage(leaf,False,False,False,False,not leaf,not leaf,False,False),True)
 add(X.SubjectKeyIdentifier.from_public_key(k.public_key()))
 add(X.AuthorityKeyIdentifier.from_issuer_public_key(sign.public_key()))
 if leaf:
  add(X.SubjectAlternativeName([X.DNSName('test.example'),X.DNSName('www.test.example')]))
  add(X.ExtendedKeyUsage([X.ExtendedKeyUsageOID.SERVER_AUTH]))
  add(X.AuthorityInformationAccess([X.AccessDescription(X.AuthorityInformationAccessOID.OCSP,X.UniformResourceIdentifier('http://ocsp.test.example')),X.AccessDescription(X.AuthorityInformationAccessOID.CA_ISSUERS,X.UniformResourceIdentifier('http://ca.test.example/issuing.crt'))]))
  add(X.CRLDistributionPoints([X.DistributionPoint([X.UniformResourceIdentifier('http://ca.test.example/issuing.crl')],None,None,None)]))
 return b.sign(sign,alg(sign))
@lru_cache(None)
def chain(profile,rep=0):
 a,b=profile.split('-')
 r,i,l=key(b),key(b),key(a)
 root=cert('Test Root',r,'Test Root',r,False)
 inter=cert('Test Issuing CA',i,'Test Root',r,False)
 leaf=cert('test.example',l,'Test Issuing CA',i,True)
 return root,inter,leaf,l,i
def staple(c):
 r,i,l,k,sign=c
 now=datetime.now(timezone.utc)
 return ocsp.OCSPResponseBuilder().add_response(l,i,hashes.SHA256(),ocsp.OCSPCertStatus.GOOD,now,now+timedelta(days=1),None,None).responder_id(ocsp.OCSPResponderEncoding.HASH,i).sign(sign,alg(sign)).public_bytes(DER)
@lru_cache(None)
def sizes(p,rep,cached,z):
 from aioquic import tls
 r,i,l,k,s=chain(p,rep)
 der=lambda c:c.public_bytes(DER)
 ret={}
 for name,c in [('root',r),('inter',i),('leaf',l)]:
  ret[name]=len(der(c))
  ret[name+'Sig']=len(c.signature)
  ret[name+'Key']=len(c.public_key().public_bytes(Encoding.DER,__import__('cryptography.hazmat.primitives.serialization',fromlist=['PublicFormat']).PublicFormat.SubjectPublicKeyInfo))
  for e in c.extensions:ret[name+e.oid.dotted_string]=len(e.value.public_bytes())
 ret['ocsp']=len(staple((r,i,l,k,s)))
 raw=tls.BufferWriter()
 tls.push_certificate(raw,tls.Certificate(request_context=b'',certificates=[(der(x),b'') for x in ([l] if cached else [l,i])]))
 ret['plain']=len(raw)
 ret['cert']=len(tls.pack(bytes(raw[4:]),z))+12 if z else len(raw)
 return ret
