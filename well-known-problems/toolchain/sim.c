// Fast 2-symbol TM simulator.  usage: sim table.txt max_steps [beep_state]
// table.txt: one line per state: w0 m0 n0 w1 m1 n1   (n=-1 => halt; m: 0=L 1=R)
// prints: halted steps beeps  then the nonzero tape span as a 0/1 string.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define TAPE (1<<27)
int main(int argc, char **argv) {
  FILE *f = fopen(argv[1], "r");
  long long maxs = atoll(argv[2]);
  int beep = argc > 3 ? atoi(argv[3]) : -1;
  int cap = 1 << 16, n = 0;
  int *W = malloc(sizeof(int) * cap * 2), *Mv = malloc(sizeof(int) * cap * 2), *N = malloc(sizeof(int) * cap * 2);
  while (fscanf(f, "%d %d %d %d %d %d", &W[2*n], &Mv[2*n], &N[2*n], &W[2*n+1], &Mv[2*n+1], &N[2*n+1]) == 6) n++;
  unsigned char *tape = calloc(TAPE, 1);
  long long pos = TAPE / 2, lo = pos, hi = pos, steps = 0, beeps = 0;
  int s = 0, halted = 0;
  while (steps < maxs) {
    int r = tape[pos], k = 2 * s + r;
    if (N[k] < 0) { halted = 1; break; }
    tape[pos] = W[k];
    pos += Mv[k] ? 1 : -1;
    s = N[k];
    steps++;
    if (s == beep) beeps++;
    if (pos < lo) lo = pos;
    if (pos > hi) hi = pos;
    if (pos <= 0 || pos >= TAPE - 1) { fprintf(stderr, "tape overflow\n"); return 2; }
  }
  printf("%d %lld %lld\n", halted, steps, beeps);
  long long a = lo, b = hi;
  while (a <= b && !tape[a]) a++;
  while (b >= a && !tape[b]) b--;
  for (long long i = a; i <= b; i++) putchar('0' + tape[i]);
  putchar('\n');
  return 0;
}
