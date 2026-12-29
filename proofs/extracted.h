void observe_range(uint64_t a,uint64_t b){
 if(b>8192){overflow=1;return;}
 for(;a<b;a++){
  int m=1<<(a%8);
  novel|=!(seen[a/8]&m);seen[a/8]|=m;
 }
}

void decide(int rv){
 if(!rv && modified && pending){
  if(novel&&!overflow)skips++;else apply_probe(c);
 }
}
void start_read(void){
 novel=pending=0;
}
