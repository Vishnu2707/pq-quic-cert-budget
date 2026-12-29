from pathlib import Path
import shutil,aioquic
assert aioquic.__version__=='1.10.0'
dst=Path('work/vendor/aioquic')
shutil.copytree(Path(aioquic.__file__).parent,dst,dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__'))
p=dst/'tls.py'
s=p.read_text()
def edit(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
edit('class SignatureAlgorithm(IntEnum):','from cryptography.hazmat.primitives.asymmetric import mldsa\nML=[44,65,87]\nclass SignatureAlgorithm(IntEnum):\n    ML44=0x0904\n    ML65=0x0905\n    ML87=0x0906')
edit('def signature_algorithm_key_type(signature_algorithm: int) -> type:', '''def signature_algorithm_key_type(signature_algorithm: int) -> type:
    if 0x904<=signature_algorithm<=0x906:
        return getattr(mldsa,f"MLDSA{ML[signature_algorithm-0x904]}PublicKey")''')
edit('def signature_algorithm_params(signature_algorithm: int) -> tuple:', '''def signature_algorithm_params(signature_algorithm: int) -> tuple:
    if 0x904<=signature_algorithm<=0x906:return ()''')
edit('self._signature_algorithms: list[int] = [','self._signature_algorithms: list[int] = [0x904,0x905,0x906,')
edit('def _signature_algorithms_for_private_key(self) -> list[SignatureAlgorithm]:','''def _signature_algorithms_for_private_key(self) -> list[SignatureAlgorithm]:
        for i,v in enumerate(ML):
            if isinstance(self.certificate_private_key,getattr(mldsa,f"MLDSA{v}PrivateKey")):
                return [SignatureAlgorithm(0x904+i)]''')
s+='''
import brotli,zstandard,zlib
ALG=0
K=2
CACHED=[]
OFFER=(27,bytes([6,0,1,0,2,0,3]))
def pack(body,alg):
    if alg==1:return zlib.compress(body,6)
    if alg==2:return brotli.compress(body,quality=5)
    if alg==3:return zstandard.ZstdCompressor(level=3).compress(body)
    raise AlertIllegalParameter
def put_cert(buf,cert):
    raw=BufferWriter()
    push_certificate(raw,cert)
    body=bytes(raw[4:])
    if not ALG: return buf.extend(raw)
    buf.push_uint8(25)
    with push_block(buf,3):
        buf.push_uint16(ALG)
        buf.extend(raw[1:4])
        push_opaque(buf,3,pack(body,ALG))
def read_cert(buf):
    if buf.pull_uint8()!=25:raise AlertDecodeError
    with pull_block(buf,3):
        alg=buf.pull_uint16()
        n=int.from_bytes(buf.pull_bytes(3),'big')
        enc=pull_opaque(buf,3)
    if n>65536 or alg not in (1,2,3):raise AlertIllegalParameter
    if alg==1:body=zlib.decompress(enc)
    if alg==2:body=brotli.decompress(enc)
    if alg==3:body=zstandard.ZstdDecompressor().decompress(enc,max_output_size=n)
    if len(body)!=n or not buf.eof():raise AlertDecodeError
    return pull_certificate(Buffer(data=bytes([11])+n.to_bytes(3,'big')+body))
'''
edit('self._supported_versions = [TLS_VERSION_1_3]','if self._is_client:self._supported_groups = {0:[Group.X25519],1:[Group.X25519MLKEM768],2:[Group.X25519MLKEM768,Group.X25519],4:[Group.X25519]}[K]\n        self._supported_versions = [TLS_VERSION_1_3]')
edit('            other_extensions=self.handshake_extensions,\n        )','            other_extensions=self.handshake_extensions+[OFFER],\n        )')
a='if message_type == HandshakeType.CERTIFICATE:\n                self._client_handle_certificate(input_buf)'
assert s.count(a)==2
s=s.replace(a,'if message_type in (HandshakeType.CERTIFICATE,25):\n                self._client_handle_certificate(input_buf)')
edit('        certificate = pull_certificate(input_buf)\n\n        # The server must send','        self.compressed=(input_buf.data_slice(0,1)==bytes([25]))\n        certificate = read_cert(input_buf) if self.compressed else pull_certificate(input_buf)\n\n        # The server must send')
edit('                push_certificate(\n                    handshake_buf,','                assert not ALG or OFFER in peer_hello.other_extensions\n                put_cert(\n                    handshake_buf,')
edit('chain=self._peer_certificate_chain,','chain=self._peer_certificate_chain+CACHED,')
p.write_text(s)
