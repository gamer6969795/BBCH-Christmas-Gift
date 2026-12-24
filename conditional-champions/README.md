# Conditional champions

New conditional champions that beat or extend the ones on the
[bbchallenge Champions page](https://wiki.bbchallenge.org/wiki/Champions#Conditional_Champions).
Each one halts only if an axiom beyond ZFC holds, so each is a cryptid in its own right. The wiki's
own machines are not copied here. The tables below link to the wiki for them.

## New: BB(41) > q^(q^(q(5))(5))(5) ([`nested-q/`](nested-q/))

This is a real improvement in the 2-symbol Laver row. It takes BB(37)'s machine and adds a second
nested counter, giving `for p = 4, 6, …: k₁ = 2·max(1,D(p)); k₂ = 2·max(1,D(k₁)); halt if D(k₂) ≥ 2`.
BB(37)'s first-success lemma, applied three times, shows that the first halting trial is
p = 2^e₂ − 2, where e₂ > q^(e₁)(5) and e₁ is BB(37)'s whole bound. Only BB(37)'s preparation and
trim windows change, and the machine has 41 states. The README there gives the arm accounting, the
injected checks and a blank replay of 15 trials over 2.2 billion steps.
