#include "ngtcp2_conn.h"
#include <assert.h>
extern ngtcp2_conn *c;
int monitor_conn(ngtcp2_conn *c) {
 if(!c || (c->dcid.current.flags & NGTCP2_DCID_FLAG_PATH_VALIDATED)) return -1;
 assert(c->dcid.current.bytes_sent <= 3*c->dcid.current.bytes_recv);
 return (int)(3*c->dcid.current.bytes_recv - c->dcid.current.bytes_sent);
}
int remaining(void){return monitor_conn(c);}
int ready(void){
 if(!c || !c->hs_pktns || !c->hs_pktns->crypto.strm.tx.offset)return 0;
 return ngtcp2_strm_streamfrq_empty(&c->hs_pktns->crypto.strm)?2:1;
}
int space(void){return c?ngtcp2_conn_get_cwnd_left2(c):0;}
