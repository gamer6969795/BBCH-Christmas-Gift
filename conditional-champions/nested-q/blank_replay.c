#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int W[47][2],D[47][2],N[47][2];
#define TL 4000000
unsigned char tape[TL];
int main(int argc,char**argv){
  FILE*f=fopen(argv[1],"r"); long maxsteps=atol(argv[2]); int ntr=atoi(argv[3]);
  for(int i=1;i<=46;i++){int s;char a[8],b[8];fscanf(f,"%d %s %s",&s,a,b);char*c[2]={a,b};
    for(int k=0;k<2;k++){ if(c[k][0]=='-'){N[s][k]=-1;continue;} W[s][k]=c[k][0]-'0';D[s][k]=c[k][1]=='R'?1:-1;N[s][k]=atoi(c[k]+2);}}
  long h=TL/2; int s=1; long trials=0;
  for(long n=0;n<maxsteps;n++){
    if(s==6 && tape[h+1]==0 && tape[h]==1){
      /* candidate trial start: check layout h+1..h+16 = 0000011000011 0000 then spare */
      const char*pat="00000110000110000"; int ok=1; for(int i=0;i<17;i++) if(tape[h+1+i]!=pat[i]-'0'){ok=0;break;}
      if(ok){ long a=0; while(tape[h-a]==1)a++; long sp=0; while(tape[h+18+sp]==1)sp++;
        long junkL=0,junkR=0; for(long i=0;i<h-a;i++) junkL+=tape[i]; for(long i=h+18+sp;i<TL;i++) junkR+=tape[i];
        printf("trial %ld at step %ld: active p=%ld (visible %ld) spare=%ld otherOnes=%ld\n",++trials,n,a+1,a,sp,junkL+junkR);
        if(trials>=ntr) return 0; }
    }
    int b=tape[h]; if(N[s][b]<0){printf("UNUSED ARM %d %d at step %ld\n",s,b,n);return 1;}
    tape[h]=W[s][b]; h+=D[s][b]; s=N[s][b]; if(s==0){printf("HALT at %ld\n",n);return 0;}
    if(h<1||h>=TL-1){printf("tape overflow\n");return 1;}
  }
  printf("ran %ld steps, %ld trials\n",maxsteps,trials); return 0;
}
