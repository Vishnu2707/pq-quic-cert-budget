import tempfile,ctypes as c
from certs import *
from cryptography.hazmat.primitives.serialization import PrivateFormat,NoEncryption
lib=c.CDLL('./work/server.so')
lib.expiry.restype=c.c_uint64
def start(p,rep,cached,D):
 lib.reset(D)
 r,i,l,k,_=chain(p,rep)
 with tempfile.NamedTemporaryFile(dir='work') as cp,tempfile.NamedTemporaryFile(dir='work') as kp:
  cp.write(l.public_bytes(Encoding.PEM)+(b'' if cached else i.public_bytes(Encoding.PEM)))
  kp.write(k.private_bytes(Encoding.PEM,PrivateFormat.PKCS8,NoEncryption()))
  cp.flush();kp.flush()
  lib.setup(cp.name.encode(),kp.name.encode())
 return lib
