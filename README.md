# BBCH Christmas Gift

These are Turing machines ("cryptids") whose halting or beeping behaviour is equivalent to famous
open problems in mathematics.

[`well-known-problems/`](well-known-problems/) holds 2-symbol machines, mostly under 100 states, for
well-known open problems that are not Millennium Prize problems and are not already on the
[bbchallenge Cryptids page](https://wiki.bbchallenge.org/wiki/Cryptids):

* **Quasiperfect numbers:** BB(91)
* **Odd almost perfect numbers:** BB(97)
* **Is 10 / 14 / 15 / 20 solitary?:** BB(111) / BB(120) / BB(115) / BB(138)
* **Landau's 4th problem (n²+1 primes):** BBB(85)
* **Fibonacci primes:** BBB(92)
* **Factorial primes (n!+1):** BBB(99)
* **Artin's primitive root conjecture (base 2):** BBB(103)
* **5x+1 trajectories of 21, 25, 37, 41, 45 reach 1:** BB(30)–BB(54) (halting; seeded from the existing 5n+1 cryptid)

[`conditional-champions/`](conditional-champions/) collects the 18 conditional champions from the
[bbchallenge Champions page](https://wiki.bbchallenge.org/wiki/Champions#Conditional_Champions).
Each one halts only if an axiom beyond ZFC holds, so each is a cryptid in its own right:

* **Laver tables (existence of q(5), n-huge, I2):** BB(24), BB(26), BB(27), BB(29), BB(30), BB(34), BB(37), BB(88), BB(15,3), BB(35,3), BB(10,4), BB(27,4), BB(20,5)
* **1-consistency of ZF extensions (ZFC, Reinhardt, Berkeley, LCB, limit HLCB):** BB(358), BB(613), BB(840), BB(874), BB(919)
* **New BB(46) > q^(q^(q(5))(5))(5):** BB(37) Laver machine with a second nested counter (9 more states, one more tower of q-iterations)
* **New 3-state conditional champions (Shannon-style compilations of the above, lockstep-checked):** BB(3,75) > q(5), BB(3,94), BB(3,96), BB(3,102), BB(3,109), BB(3,114), BB(3,126), BB(3,138) > q^(q(5))(5), BB(3,189) (I2), BB(3,1275) (1-Con ZFC), BB(3,2232), BB(3,3056), BB(3,3164), BB(3,3321) (1-Con ZF+limit HLCB)

[`champion-improvements/`](champion-improvements/) holds improvements to rows of the
[bbchallenge Champions page](https://wiki.bbchallenge.org/wiki/Champions):

* **Strict improvements to listed lim(BMS) rows:** BB(79), BB(81), BB(83), BB(85), BB(87). The machines are unchanged and the proven inputs are larger,
  e.g. BB(87) > F_lim(BMS)(4^1032−1039), up from F_lim(BMS)(10^600)
* **Stale wiki rows already beaten in the source repositories:** BB(20), BB(208)
* **Rows improved through lower-symbol tables**, plus small +1-step bumps for the blank rows BB(9), BB(10), BB(22)
