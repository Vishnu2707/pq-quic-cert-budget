#include <stdint.h>
#include <limits.h>
static unsigned char seen[1024];
static int novel,overflow,modified,pending,skips,applied,c;
void apply_probe(int unused){applied++;}
#include "extracted.h"
uint64_t any64(void){uint64_t v; __CPROVER_havoc_object(&v);return v;}
int anyint(void){int v; __CPROVER_havoc_object(&v);return v;}
int flag(void){return anyint()!=0;}
void arbitrary_state(void){
 __CPROVER_havoc_object(&seen);
 novel=flag(); overflow=flag();
}
int bit(uint64_t i){return (seen[i>>3]>>(i&7))&1;}
void step(void){
 arbitrary_state();
 uint64_t a=any64(), q=any64();
 __CPROVER_assume(a<8192 && q<8192);
 int old=bit(q),prior=novel,was=bit(a),ov=overflow;
 observe_range(a,a+1);
 __CPROVER_assert(bit(q)==(old || q==a),"pointwise set union");
 __CPROVER_assert(novel==(prior || !was),"exact novelty");
 __CPROVER_assert(overflow==ov,"no change to fallback");
}
void boundary(void){
 arbitrary_state();
 uint64_t a=any64(),b=any64(),q=any64();
 __CPROVER_assume(a<=b && (b>8192 || a==b) && q<8192);
 int old=bit(q),prior=novel,ov=overflow;
 observe_range(a,b);
 __CPROVER_assert(bit(q)==old && novel==prior,"no write on empty or rejected range");
 __CPROVER_assert(overflow==(ov||b>8192),"sticky fallback");
}
void guard(void){
 novel=flag();overflow=flag();modified=flag();pending=flag();
 int rv=anyint();
 decide(rv);
 int eligible=(rv==0)&&pending&&modified;
 __CPROVER_assert(skips==(eligible && !overflow && novel),"only fresh tracked data suppresses");
 __CPROVER_assert(applied==(eligible && (overflow || !novel)),"eligible fallback or duplicate invokes probe");
}
void two_reads(void){
 arbitrary_state();
 pending=flag(); modified=1;
 int prior=overflow;
 uint64_t a=any64();
 __CPROVER_assume(a<8192);
 int was=bit(a);
 start_read();
 __CPROVER_assert(!pending && !novel && overflow==prior,"per read reset");
 observe_range(a,a+1);
 int reject=flag();
 if(reject)observe_range(8192,8193);
 pending=1;decide(0);
 int fresh=!prior && !reject && !was;
 __CPROVER_assert(skips==fresh && applied==!fresh,"first guard with possible fallback");
 start_read();
 __CPROVER_assert(!pending && !novel && overflow==(prior||reject),"sticky across reads");
 observe_range(a,a+1);
 pending=1;decide(0);
 __CPROVER_assert(!novel && skips==fresh && applied==2-fresh,"replay honors request");
}
