static int D;
#include <assert.h>
#include <netinet/in.h>
#include <openssl/ssl.h>
#include <openssl/rand.h>
#include <ngtcp2/ngtcp2_crypto_ossl.h>
#include <ngtcp2/ngtcp2_crypto.h>
ngtcp2_conn *c;
static SSL_CTX *ctx;
static ngtcp2_crypto_ossl_ctx *tls;
static SSL *ssl;
static ngtcp2_conn *get(ngtcp2_crypto_conn_ref *r){return c;}
static ngtcp2_crypto_conn_ref ref={get,NULL};
static int alpn(SSL*s,const unsigned char **o,unsigned char *n,const unsigned char *in,unsigned l,void*a){
 if(l<3||memcmp(in,"\002pq",3))return SSL_TLSEXT_ERR_ALERT_FATAL;
 *o=in+1;*n=2;return SSL_TLSEXT_ERR_OK;
}
static void rnd(uint8_t*b,size_t n,const ngtcp2_rand_ctx*r){assert(RAND_bytes(b,n)==1);}
static int cid(ngtcp2_conn*x,ngtcp2_cid*d,ngtcp2_stateless_reset_token*t,size_t n,void*u){
 rnd(d->data,d->datalen=n,NULL);rnd(t->data,sizeof t->data,NULL);return 0;
}
void setup(char*cert,char*key){
 if(ctx)SSL_CTX_free(ctx);
 ctx=SSL_CTX_new(TLS_server_method());
 assert(SSL_CTX_use_certificate_chain_file(ctx,cert)==1);
 assert(SSL_CTX_use_PrivateKey_file(ctx,key,SSL_FILETYPE_PEM)==1);
 assert(SSL_CTX_set1_groups_list(ctx,"X25519MLKEM768:X25519")==1);
 SSL_CTX_set_options(ctx,SSL_OP_NO_TX_CERTIFICATE_COMPRESSION);
 SSL_CTX_set_alpn_select_cb(ctx,alpn,NULL);
}
void finish(void){
 ngtcp2_conn_del(c);c=NULL;SSL_free(ssl);ngtcp2_crypto_ossl_ctx_del(tls);
}
static unsigned char seen[1024],msg[32],token[32],retrybuf[1200];
static int novel,pending,modified,overflow,have,sent,waiting,retrylen;
int probes,skips,retries,drops;
static ngtcp2_cid original,rs;static uint64_t issued;static int saved;
void apply_probe(ngtcp2_conn*);
void observe_range(uint64_t a,uint64_t b){
 if(b>8192){overflow=1;return;}
 for(;a<b;a++){
  int m=1<<(a%8);
  novel|=!(seen[a/8]&m);seen[a/8]|=m;
 }
}
int defer_probe(void){if(!pending)probes++;pending=1;return modified;}
static int receive(ngtcp2_conn*x,uint32_t flags,int64_t id,uint64_t off,const uint8_t*d,size_t n,void*u,void*v){
 assert(id==0 && off==have && off+n<=32);
 memcpy(msg+off,d,n);have+=n;return 0;
}
void reset(int mode){
 if(c)finish();
 D=mode;modified=0;probes=skips=have=sent=waiting=retrylen=retries=drops=0;
}
uint64_t expiry(void){return c?ngtcp2_conn_get_expiry2(c):UINT64_MAX;}
int tick(uint64_t now){return ngtcp2_conn_handle_expiry(c,now);}
int feed(unsigned char*b,int n,uint64_t now){
 static struct sockaddr_in a={.sin_family=AF_INET,.sin_port=1234},z={.sin_family=AF_INET,.sin_port=2345};
 ngtcp2_path p={{(void*)&a,sizeof a},{(void*)&z,sizeof z},NULL};
 if(!c){
 ngtcp2_pkt_hd h;
 int r=ngtcp2_accept(&h,b,n);if(r)return r;
 if(waiting && (h.tokenlen!=32 || memcmp(h.token,token,32) || !ngtcp2_cid_eq(&h.dcid,&rs))){
  if(!h.tokenlen && ngtcp2_cid_eq(&h.dcid,&original) && now-issued>=100000000ULL){
   retrylen=saved;issued=now;retries++;
  }
  return 0;
 }
 memset(seen,0,sizeof seen);overflow=0;
 ngtcp2_callbacks cb={.recv_stream_data=receive,
 .recv_client_initial=ngtcp2_crypto_recv_client_initial_cb,
 .recv_crypto_data=ngtcp2_crypto_recv_crypto_data_cb,
 .encrypt=ngtcp2_crypto_encrypt_cb,.decrypt=ngtcp2_crypto_decrypt_cb,
 .hp_mask=ngtcp2_crypto_hp_mask_cb,.rand=rnd,.update_key=ngtcp2_crypto_update_key_cb,
 .delete_crypto_aead_ctx=ngtcp2_crypto_delete_crypto_aead_ctx_cb,
 .delete_crypto_cipher_ctx=ngtcp2_crypto_delete_crypto_cipher_ctx_cb,
 .version_negotiation=ngtcp2_crypto_version_negotiation_cb,
 .get_new_connection_id2=cid,.get_path_challenge_data2=ngtcp2_crypto_get_path_challenge_data2_cb};
 ngtcp2_settings s;ngtcp2_settings_default(&s);s.max_tx_udp_payload_size=D;s.no_tx_udp_payload_size_shaping=1;s.no_pmtud=1;
 ngtcp2_transport_params t;ngtcp2_transport_params_default(&t);
 t.original_dcid=h.dcid;t.original_dcid_present=1;
 t.initial_max_data=t.initial_max_stream_data_bidi_remote=65536;t.initial_max_streams_bidi=4;
 s.initial_ts=now;
 if(waiting){
  t.original_dcid=original;t.retry_scid=rs;t.retry_scid_present=1;
  s.token=token;s.tokenlen=32;s.token_type=NGTCP2_TOKEN_TYPE_RETRY;
 }
 ngtcp2_cid id;id.datalen=8;rnd(id.data,8,NULL);
 r=ngtcp2_conn_server_new(&c,&h.scid,&id,&p,h.version,&cb,&s,&t,NULL,NULL);if(r)return r;
 ssl=SSL_new(ctx);SSL_set_app_data(ssl,&ref);SSL_set_accept_state(ssl);
 assert(!ngtcp2_crypto_ossl_configure_server_session(ssl));
 assert(!ngtcp2_crypto_ossl_ctx_new(&tls,ssl));
 ngtcp2_conn_set_tls_native_handle(c,tls);
 }
 novel=pending=0;
 int rv=ngtcp2_conn_read_pkt(c,&p,NULL,b,n,now);
 if(rv==NGTCP2_ERR_DROP_CONN){drops++;finish();return 0;}
 if(rv==NGTCP2_ERR_RETRY){
  assert(!waiting);retries++;
  ngtcp2_pkt_hd hd;assert(!ngtcp2_accept(&hd,b,n));
  original=hd.dcid;rs.datalen=8;rnd(rs.data,8,NULL);rnd(token,32,NULL);
  retrylen=ngtcp2_crypto_write_retry(retrybuf,1200,hd.version,&hd.scid,&rs,&hd.dcid,token,32);
  assert(retrylen>0);issued=now;saved=retrylen;waiting=1;finish();return 0;
 }
 return rv;
}
int emit(unsigned char*b,uint64_t now){
 if(retrylen){int n=retrylen;retrylen=0;memcpy(b,retrybuf,n);return n;}
 if(!c)return 0;
 ngtcp2_ssize used=-1;
 int n;
 if(have==32 && sent<32){
  n=ngtcp2_conn_write_stream(c,NULL,NULL,b,D,&used,NGTCP2_WRITE_STREAM_FLAG_FIN,0,msg+sent,32-sent,now);
  if(used>0)sent+=used;
 }else n=ngtcp2_conn_write_pkt(c,NULL,NULL,b,D,now);
 if(n==0)ngtcp2_conn_update_pkt_tx_time(c,now);
 return n;
}


